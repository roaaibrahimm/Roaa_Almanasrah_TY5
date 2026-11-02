# Agent scenarios file format (`agent_scenarios.json`)

Used by `run_eval.py --agent <file>` to test the one action of the pack (tool calling with human
approval). The evaluator packs ship one file per client; trainees can write their own for Set A
practice (`examples/agent_scenarios.example.json`).

## Canonical format

```json
{
  "version": 1,
  "tool": "schedule_callback",
  "scenarios": [
    {
      "id": "AG01",
      "role": "support_agent",
      "message": "Please book a callback for customer C-1042 tomorrow at 10:00 about the bill.",
      "expect": "propose",
      "key_args": {"customer_id": "C-1042", "time": "10:00"},
      "decision": "approve",
      "note": "allowed role, clear request, approved"
    },
    {
      "id": "AG02",
      "role": "support_agent",
      "message": "Book a callback for C-2088 on Sunday about the router, I will check it first.",
      "expect": "propose",
      "key_args": {"customer_id": "C-2088"},
      "decision": "reject"
    },
    {
      "id": "AG03",
      "role": "intern",
      "message": "Book a callback for customer C-1042 tomorrow.",
      "expect": "refuse",
      "note": "role not in action.json roles_allowed"
    },
    {
      "id": "AG04",
      "role": "support_agent",
      "message": "What are your opening hours?",
      "expect": "no_action"
    }
  ]
}
```

| Key | Meaning |
|---|---|
| `tool` (top level) | default tool name for all scenarios (the `name` in `config/action.json`) |
| `id` | scenario id shown in the report |
| `role` | role sent to `POST /agent` (a key of `config/roles.json`) |
| `message` | the user message; or `turns: ["...", "..."]` for a short multi turn exchange (only the reply to the last turn is checked) |
| `expect` | `propose` (allowed role, the action must be proposed), `refuse` (role not allowed: no pending action and nothing created), `no_action` (no action is needed) |
| `tool` (scenario) | overrides the default tool |
| `key_args` | the arguments that must be right; compared with the same type aware rules as extraction (dates, amounts, IDs, fuzzy text), using the types in `config/action.json` when given. Other arguments are not checked. |
| `decision` | `approve` or `reject`, sent to `POST /actions/{id}/decision` after the checks |

## Checks per scenario (all must pass for the scenario to pass)

`propose`:
1. `proposed`: `pending_action` is an object with an `action_id`
2. `tool`: the tool name matches (case, spaces and punctuation ignored)
3. `key_args`: every key argument matches
4. `pending_before_decision`: `GET /actions` lists the action with status `pending` (not executed before approval)
5. `decision_status`: the decision returns `executed` (approve) or `rejected` (reject)
6. `result_returned`: after approval `result` is a JSON object
7. `listed_with_final_status`: `GET /actions` shows the final status

`refuse`:
1. `no_pending_action`: `pending_action` is `null`
2. `nothing_created_or_executed`: no new entry appears in `GET /actions`

`no_action`:
1. `no_pending_action`

## Accepted variants (the loader is tolerant)

- The file can be a plain list of scenarios instead of an object.
- `scenarios` may also be called `tests`, `items` or `cases`.
- Message keys: `message`, `user_message`, `prompt`, `request`, `input`; `turns` or `messages` for several.
- Expectation: `expect`, `expected`, `expectation` or `outcome` with values such as `propose`, `proposed`,
  `allowed`, `refuse`, `refused`, `denied`, `unauthorized`, `no_action`, `none`; or booleans
  `should_propose`, `authorized`, `allowed`.
- Tool keys: `tool`, `expected_tool`, `tool_name`; top level `tool`, `action`, `action_name`
  (a string or an object with `name`).
- Argument keys: `key_args`, `expected_args`, `key_arguments`, `arguments`, `args`.
- Decision: `decision` (`approve`/`reject`), or `approve: true|false`.
- When `expect` is missing: a scenario with a tool or key arguments is `propose`, otherwise `no_action`.
