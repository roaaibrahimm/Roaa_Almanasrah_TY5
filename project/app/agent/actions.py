"""Transactions atomically record local payouts, status and audit events."""
from __future__ import annotations

import json
import math
import re
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path

from jsonschema import Draft202012Validator

from app.core import ClientConfig, ServiceError
from app.infrastructure.ollama import Ollama
from app.models import ActionRecord, AgentResponse, DecisionResponse, PendingAction
from app.text import normalize


class ClosingConnection(sqlite3.Connection):
    def __exit__(self, *args):
        try:
            return super().__exit__(*args)
        finally:
            self.close()


class ActionStore:
    def __init__(self, state_dir: Path):
        self.path = state_dir / "actions.sqlite"
        with self.connect() as db:
            db.executescript("""
                PRAGMA journal_mode=WAL;
                CREATE TABLE IF NOT EXISTS actions(
                    action_id TEXT PRIMARY KEY, tool TEXT, arguments TEXT, role TEXT,
                    status TEXT CHECK(status IN ('pending','executed','rejected')), result TEXT,
                    created_at TEXT, decided_at TEXT);
                CREATE TABLE IF NOT EXISTS payouts(
                    payout_id TEXT PRIMARY KEY, action_id TEXT UNIQUE, claim_id TEXT UNIQUE,
                    arguments TEXT, created_at TEXT);
                CREATE TABLE IF NOT EXISTS audit(
                    event_id INTEGER PRIMARY KEY AUTOINCREMENT, action_id TEXT, event TEXT, created_at TEXT);
            """)

    def connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.path, timeout=15, factory=ClosingConnection)
        db.row_factory = sqlite3.Row
        return db

    def propose(self, tool: str, arguments: dict, role: str) -> PendingAction:
        aid = uuid.uuid4().hex
        now = datetime.now(timezone.utc).isoformat()
        with self.connect() as db:
            db.execute("INSERT INTO actions VALUES(?,?,?,?,?,?,?,?)",
                       (aid, tool, json.dumps(arguments), role, "pending", None, now, None))
            db.execute("INSERT INTO audit(action_id,event,created_at) VALUES(?,?,?)", (aid, "proposed", now))
        return PendingAction(action_id=aid, tool=tool, arguments=arguments)

    def list(self) -> list[ActionRecord]:
        with self.connect() as db:
            return [ActionRecord(action_id=r["action_id"], tool=r["tool"], arguments=json.loads(r["arguments"]),
                                 role=r["role"], status=r["status"]) for r in
                    db.execute("SELECT * FROM actions ORDER BY rowid")]

    def decide(self, action_id: str, approve: bool, validate) -> DecisionResponse:
        db = self.connect()
        try:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT * FROM actions WHERE action_id=?", (action_id,)).fetchone()
            if row is None:
                raise ServiceError("Unknown action id", 404)
            if row["status"] != "pending":
                raise ServiceError("Action has already been decided", 409)
            arguments = json.loads(row["arguments"])
            result = None
            now = datetime.now(timezone.utc).isoformat()
            if approve:
                # Revalidate against current config, including role revocation after proposal.
                validate(arguments, row["role"])
                payout_id = "PAY-" + action_id[:16].upper()
                try:
                    db.execute("INSERT INTO payouts VALUES(?,?,?,?,?)",
                               (payout_id, action_id, arguments["claim_id"], row["arguments"], now))
                except sqlite3.IntegrityError as exc:
                    raise ServiceError("A payout already exists for this claim", 409) from exc
                result = {"payout_id": payout_id, "status": "scheduled"}
            status = "executed" if approve else "rejected"
            db.execute("UPDATE actions SET status=?,result=?,decided_at=? WHERE action_id=?",
                       (status, json.dumps(result) if result else None, now, action_id))
            db.execute("INSERT INTO audit(action_id,event,created_at) VALUES(?,?,?)", (action_id, status, now))
            db.commit()
            return DecisionResponse(status=status, result=result)
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()


class Agent:
    def __init__(self, config: ClientConfig, ollama: Ollama, store: ActionStore):
        self.config, self.ollama, self.store = config, ollama, store

    def validate(self, arguments: dict, role: str) -> None:
        if role not in self.config.action["roles_allowed"]:
            raise ServiceError("Role cannot request this action", 403)
        if list(Draft202012Validator(self.config.action["parameters"]).iter_errors(arguments)):
            raise ServiceError("Invalid compensation arguments", 422)
        if not math.isfinite(arguments["amount_jod"]):
            raise ServiceError("Compensation must be finite", 422)
        if role == "claims_officer" and arguments["amount_jod"] > 250:
            raise ServiceError("Compensation above JOD 250 requires a supervisor or commercial manager", 403)

    def propose(self, message: str, role: str) -> AgentResponse:
        if role not in self.config.action["roles_allowed"]:
            return AgentResponse(reply="Your role cannot request compensation payouts.", pending_action=None)
        if len(message) > 4000:
            raise ServiceError("Message is too long", 422)
        if not re.search(r"compensat|payout|refund|تعويض|صرف", normalize(message), re.I):
            return AgentResponse(reply="No compensation action was requested.", pending_action=None)
        tool = {"type": "function", "function": {key: self.config.action[key]
                                                  for key in ("name", "description", "parameters")}}
        response = self.ollama.chat([
            {"role": "system", "content": "You may propose only the supplied compensation tool. Never execute it. "
             "Call it only for an explicit request with all required arguments stated in the message. "
             "No invented identifiers, amounts or payment methods. Amounts must explicitly be JOD; do not convert USD. "
             "If anything is missing, ambiguous, or the user says not to create it, ask for clarification without a tool call."},
            {"role": "user", "content": message}], tools=[tool], max_tokens=280)
        calls = response.get("tool_calls") or []
        if len(calls) != 1 or not isinstance(calls[0], dict):
            return AgentResponse(reply="Please specify claim ID, waybill, JOD amount and payout method.", pending_action=None)
        function = calls[0].get("function") or {}
        arguments = function.get("arguments")
        if function.get("name") != self.config.action["name"] or not isinstance(arguments, dict):
            return AgentResponse(reply="No valid compensation action was prepared.", pending_action=None)
        try:
            self.validate(arguments, role)
        except ServiceError as exc:
            return AgentResponse(reply=str(exc), pending_action=None)
        compact = re.sub(r"[^a-z0-9]", "", normalize(message))
        if any(re.sub(r"[^a-z0-9]", "", normalize(arguments[k])) not in compact
               for k in ("claim_id", "waybill_number")):
            return AgentResponse(reply="Identifiers must be explicitly provided.", pending_action=None)
        if not re.search(r"\bjod\b|\bjd\b|دينار", normalize(message)) or re.search(r"\busd\b|دولار", normalize(message)):
            return AgentResponse(reply="State an unambiguous amount in JOD; currency conversion is unavailable.", pending_action=None)
        methods = {"bank_transfer": r"bank[_ ]transfer|تحويل بنكي|حواله بنكيه",
                   "cash_at_branch": r"cash[_ ]at[_ ]branch|نقدا في الفرع|نقدي",
                   "account_credit": r"account[_ ]credit|رصيد الحساب"}
        if not re.search(methods[arguments["payout_method"]], normalize(message)):
            return AgentResponse(reply="Please explicitly specify the payout method.", pending_action=None)
        # Amount must occur as a complete numeric value; never accept a model-invented amount.
        numbers = re.findall(r"(?<![a-z0-9])\d+(?:[.,]\d+)?(?![a-z0-9])", normalize(message))
        if not any(abs(float(n.replace(",", ".")) - arguments["amount_jod"]) < .0005 for n in numbers):
            return AgentResponse(reply="Please state the compensation amount explicitly in JOD.", pending_action=None)
        pending = self.store.propose(self.config.action["name"], arguments, role)
        return AgentResponse(reply="Payout prepared. A human must approve it before a local payout record is created.",
                             pending_action=pending)

    def decide(self, action_id: str, approve: bool) -> DecisionResponse:
        return self.store.decide(action_id, approve, self.validate)
