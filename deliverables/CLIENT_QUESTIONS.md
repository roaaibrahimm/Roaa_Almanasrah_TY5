# Client questions and explicit assumptions

Five actual GitHub issues were posted on 14 November 2026 during the explicitly authorized final submission closure. Their server-recorded times are listed below. They were not posted in October; no historical Day 1 deadline compliance or grading credit is claimed. No client/instructor answer was present at creation. The implementation choices remain assumptions until an authoritative response is received.


## Posted GitHub issues ? actual final-closure submission

| # | Actual issue | Created, Amman (UTC+03) | Status at creation |
|---|---|---|---|
| 1 | [#1 ? Should extraction preserve printed USD or convert every amount to JOD?](https://github.com/roaaibrahimm/Roaa_Almanasrah_TY5/issues/1) | 2026-11-14 21:42:03+03:00 | Open; no answer |
| 2 | [#2 ? What compensation ceiling applies to commercial managers?](https://github.com/roaaibrahimm/Roaa_Almanasrah_TY5/issues/2) | 2026-11-14 21:42:04+03:00 | Open; no answer |
| 3 | [#3 ? How should the scope of a partial policy amendment be resolved?](https://github.com/roaaibrahimm/Roaa_Almanasrah_TY5/issues/3) | 2026-11-14 21:42:05+03:00 | Open; no answer |
| 4 | [#4 ? Who may approve an action through the fixed boolean-only decision API?](https://github.com/roaaibrahimm/Roaa_Almanasrah_TY5/issues/4) | 2026-11-14 21:42:06+03:00 | Open; no answer |
| 5 | [#5 ? What authoritative source proves that a claim is already accepted?](https://github.com/roaaibrahimm/Roaa_Almanasrah_TY5/issues/5) | 2026-11-14 21:42:07+03:00 | Open; no answer |

Every issue uses the required `Client question:` prefix and `client-question` label. Each includes the decision affected, the current assumption and source links. Five questions total; no duplicate issues or invented client responses. The partial-amendment question explicitly recognizes the supplied amends/supersedes distinction and asks only about ambiguous clause scope.

| # | Unresolved question | Current interpretation / implementation | Risk |
|---|---|---|---|
| 1 | Brief says all amounts in JOD; schemas and labelled inputs explicitly permit USD. Which governs extraction? | Preserve printed currency/amount per fixed schema; USD requires human review. No exchange rate/conversion is invented. | Client may ultimately require a separate verified conversion field/API change. |
| 2 | Are commercial managers authorized above the officer ceiling? | action.json permits them; officers <=250, supervisors/managers <=5000. Schema validation and tests enforce this. | Delegation policy may need tighter manager limits. |
| 3 | How should the exact scope or conflict of a partial policy amendment be resolved? | supersedes removes an accessible old document; amends preserves its other provisions and adds effective amendments. | Generation must correctly resolve clause-level conflicts; tests do not certify all unseen policy questions. |
| 4 | Who is allowed to approve when the fixed decision request contains only approve:boolean? | The local caller supplies the human decision. No authenticated approver identity is invented; this is a training boundary. | Production needs authentication, approver authorization and separation of duties. |
| 5 | What proves a claim has already been accepted? No claim registry is provided. | Validate explicit identifiers, JOD amount/method, configured role and ceilings; approval creates only a local scheduled payout record. No external payment or claim-status lookup. | A real accepted-claim registry is needed before production use. |

Additional assumptions: queries target current effective policy, not historical tariffs; unknown/unregistered document categories deny access; documents effective in the future are hidden; source schemas stay unchanged even when required values are unknown (return null and review); no action history is erased to improve evaluation; config changes require restart/reingest. Currency/code OCR normalization may repair schema-fixed glyphs (e.g. terminal J0 -> JO), but low source support still requires review.

Evidence: project/app/core.py, rag/retrieval.py, extraction/validation.py and labelled.py, agent/actions.py; reports and tests linked from EVALUATION.md/PROGRESS.md.

Classification conflict: the Arabic branch-services guide prints an internal classification,
but its authoritative documents.json category is public. The fixed metadata governs access,
as required by the user's source-of-truth instruction. A production owner must reconcile the
printed classification with the configuration; the source document is not altered.
