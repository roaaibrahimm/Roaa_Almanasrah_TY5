# Client questions and explicit assumptions

These questions are recorded locally. No GitHub issues/messages were posted, no instructor/client answers were received, and no links or responses are invented. The user reports an extended deadline and permitted AI-assisted final-project development; historical schedule constraints are superseded.

| # | Unresolved question | Current interpretation / implementation | Risk |
|---|---|---|---|
| 1 | Brief says all amounts in JOD; schemas and labelled inputs explicitly permit USD. Which governs extraction? | Preserve printed currency/amount per fixed schema; USD requires human review. No exchange rate/conversion is invented. | Client may ultimately require a separate verified conversion field/API change. |
| 2 | Are commercial managers authorized above the officer ceiling? | action.json permits them; officers <=250, supervisors/managers <=5000. Schema validation and tests enforce this. | Delegation policy may need tighter manager limits. |
| 3 | Do circulars replace entire policies? | supersedes removes an accessible old document; amends preserves its other provisions and adds effective amendments. | Generation must correctly resolve clause-level conflicts; tests do not certify all unseen policy questions. |
| 4 | Who is allowed to approve when the fixed decision request contains only approve:boolean? | The local caller supplies the human decision. No authenticated approver identity is invented; this is a training boundary. | Production needs authentication, approver authorization and separation of duties. |
| 5 | What proves a claim has already been accepted? No claim registry is provided. | Validate explicit identifiers, JOD amount/method, configured role and ceilings; approval creates only a local scheduled payout record. No external payment or claim-status lookup. | A real accepted-claim registry is needed before production use. |

Additional assumptions: queries target current effective policy, not historical tariffs; unknown/unregistered document categories deny access; documents effective in the future are hidden; source schemas stay unchanged even when required values are unknown (return null and review); no action history is erased to improve evaluation; config changes require restart/reingest. Currency/code OCR normalization may repair schema-fixed glyphs (e.g. terminal J0 -> JO), but low source support still requires review.

Evidence: project/app/core.py, rag/retrieval.py, extraction/validation.py and labelled.py, agent/actions.py; reports and tests linked from EVALUATION.md/PROGRESS.md.

Classification conflict: the Arabic branch-services guide prints an internal classification,
but its authoritative documents.json category is public. The fixed metadata governs access,
as required by the user's source-of-truth instruction. A production owner must reconcile the
printed classification with the configuration; the source document is not altered.
