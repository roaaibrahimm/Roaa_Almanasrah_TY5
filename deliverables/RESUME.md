# Final official assessment checkpoint — 14 November 2026

The actual TY5-17 Set B and Evidence-quotes request are now available and
completed in the permitted Git locations. Earlier unavailable-input statements
in historical deliverables are superseded by this checkpoint.

- Main Set B analysis: `baccce97691d1f093ef5db3e406e4b2092655d08`,
  `deliverables/FAILURE_ANALYSIS.md`;post-freeze main changes are Markdown only.
- Unchanged `freeze`: `8701c27f55b76cdc3dcee729c69f9f61aaac492c`;
  unchanged `a-submit`: `962afcebe3405ebb3e0e7543fbb3cff85d5681cf`.
- Frozen official Set B:11/16 answerable/citations/pages,13/20 overall,
  2/4 refusals,0 leaks,25/36 extraction fields,1/4 schema-valid;all3 incorrect
  uploads flagged for review. Raw evidence first published in273bfb9 on this
  real `change-request` branch. No tuning or edits to frozen application.
- Quote implementation: `3981c001b94e8e442a72e4fa9da13571ef413217`,exclusively
  on `change-request` based on freeze. No merge into main.
- Regression suite158/158 passes;Set A answers/citations27/27,official
  refusals4/4,0 leaks.31/31 quotes literal/authorized/bounded;27/30 answerable
  citations contain a fact(90%);all27 answers cover all expected facts across
  their quotes. Read CHANGE_REQUEST.md and reports/change_request_quotes_20261114.
- Existing eight API endpoints,R1–R8 implementation and six-slide PDF retained.
  Set B's lower accuracy is a documented limitation,not a missing endpoint.

Main deployment on8000 and Phase4 state were preserved. Test projects use
separate8010/8011 containers/volumes and are stopped after evidence capture;
volumes/reports remain. The process-only awake helper is released after tests.

Remaining human tasks:review AI_USE.md and personally understand/explain the
work;send/recheck invitations using the instructors' official emails because
the two previous username invitations were expired and identity mappings were
not confirmed;instructors must accept. Actual presentation/Q&A cannot be
performed by a commit. Five client questions are recorded in CLIENT_QUESTIONS.md.
No accessible external submission form/LMS requirement was verified;follow any
additional instructor-provided interface if supplied. GitHub publication alone
does not prove an external submission. No grades or personal attestations claimed.
