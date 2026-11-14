# Official change request received — implementation is on its branch

The real TY5-17 request has now been located in the supplied official materials:
**Evidence quotes in citations**. It adds a string quote(max300) copied literally
from the matching stored chunk,retaining file/page and measuring SetA fact coverage.
This supersedes the earlier unavailable-request snapshot. No implementation is
made on main or freeze. Branch `change-request` is based on freeze8701c27;
its CHANGE_REQUEST.md will contain implementation/tests/actual measurements.

Main retains this received-request pointer under post-freeze Markdown rules.
Read the completed branch document at:
https://github.com/roaaibrahimm/Roaa_Almanasrah_TY5/blob/change-request/deliverables/CHANGE_REQUEST.md

## Exact official request as received

# Change request TY5-17: Evidence quotes in citations

Release: Day 4 (Wednesday 21 October) at 09:35. Due: pushed on branch `change-request` by 11:00 with `deliverables/CHANGE_REQUEST.md`.

Staff want to see the exact sentence behind an answer.

- Add `quote` (string, max 300 characters) to every citation of `/ask`: the passage from the cited page that supports the answer. Keep `file` and `page` as they are (the contract stays valid).
- The quote must be copied from the document text (or OCR text), not written by the model: verify it is a substring of the stored chunk and drop or fix it otherwise.
- Report on Set A how often the quote contains the expected fact.

Deliver: the change on branch `change-request`, tests for it, and `deliverables/CHANGE_REQUEST.md` (what you changed, how you tested it, measured impact, what you would do with more time).
