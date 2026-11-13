from concurrent.futures import ThreadPoolExecutor

import pytest

from app.agent.actions import ActionStore, Agent
from app.config import Settings
from app.core import ClientConfig, ServiceError

ARGS = {"claim_id": "CLM-123456", "waybill_number": "BSC123456789JO",
        "amount_jod": 125.5, "payout_method": "bank_transfer"}
MESSAGE = "Prepare compensation payout for CLM-123456 waybill BSC123456789JO amount 125.5 JOD by bank_transfer."


class FakeModel:
    def chat(self, *args, **kwargs):
        return {"tool_calls": [{"function": {"name": "create_compensation_payout", "arguments": dict(ARGS)}}]}


@pytest.fixture
def agent(tmp_path):
    return Agent(ClientConfig.load(Settings()), FakeModel(), ActionStore(tmp_path))


def test_no_payout_before_explicit_approval_and_persistence(agent, tmp_path):
    pending = agent.propose(MESSAGE, "claims_officer").pending_action
    assert pending and agent.store.list()[0].status == "pending"
    with agent.store.connect() as db:
        assert db.execute("SELECT COUNT(*) FROM payouts").fetchone()[0] == 0
    restored = Agent(agent.config, FakeModel(), ActionStore(tmp_path))
    assert restored.store.list()[0].action_id == pending.action_id
    result = restored.decide(pending.action_id, True)
    assert result.status == "executed" and result.result["status"] == "scheduled"
    with pytest.raises(ServiceError) as exc:
        restored.decide(pending.action_id, True)
    assert exc.value.status == 409


def test_reject_and_unknown_id(agent):
    aid = agent.propose(MESSAGE, "claims_officer").pending_action.action_id
    assert agent.decide(aid, False).result is None
    assert agent.store.list()[0].status == "rejected"
    with pytest.raises(ServiceError) as exc:
        agent.decide("unknown", True)
    assert exc.value.status == 404


def test_unauthorized_no_model_or_storage(agent):
    agent.ollama = None
    assert agent.propose(MESSAGE, "call_agent").pending_action is None
    assert agent.propose(MESSAGE, "admin").pending_action is None
    assert agent.store.list() == []


def test_amount_threshold_and_schema(agent):
    agent.validate({**ARGS, "amount_jod": 250}, "claims_officer")
    with pytest.raises(ServiceError):
        agent.validate({**ARGS, "amount_jod": 250.001}, "claims_officer")
    agent.validate({**ARGS, "amount_jod": 5000}, "claims_supervisor")
    agent.validate({**ARGS, "amount_jod": 5000}, "commercial_manager")
    for invalid in ({**ARGS, "amount_jod": -1}, {**ARGS, "amount_jod": 5001},
                    {**ARGS, "claim_id": "bad"}, {**ARGS, "extra": 1}):
        with pytest.raises(ServiceError):
            agent.validate(invalid, "claims_supervisor")


def test_concurrent_decisions_execute_once(agent):
    aid = agent.propose(MESSAGE, "claims_officer").pending_action.action_id
    def decide():
        try:
            return agent.decide(aid, True).status
        except ServiceError as exc:
            return exc.status
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: decide(), range(2)))
    assert sorted(str(r) for r in results) == ["409", "executed"]
    with agent.store.connect() as db:
        assert db.execute("SELECT COUNT(*) FROM payouts").fetchone()[0] == 1


def test_revalidate_revoked_role_and_duplicate_claim(agent):
    first = agent.propose(MESSAGE, "claims_officer").pending_action.action_id
    second = agent.propose(MESSAGE, "claims_officer").pending_action.action_id
    agent.decide(first, True)
    with pytest.raises(ServiceError) as exc:
        agent.decide(second, True)
    assert exc.value.status == 409
    agent.config.action["roles_allowed"].remove("claims_officer")
    with pytest.raises(ServiceError) as exc:
        agent.decide(second, True)
    assert exc.value.status == 403
