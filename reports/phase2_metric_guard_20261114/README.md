# KEEP — require every requested metric before a numeric shortcut

Implementation f91c9f3. An independent synthetic request for both collection fee
and duration exposed a partial-answer hole in the coverage gate. Require all
requested metric facets as well as service/condition facets. Also recognize a
printed percent sign attached to a number/Arabic word. No answer values or test
IDs enter the rules.146 tests pass in9.77s; full31-question QA remains27/27
answers/citations,4/4 refusal, zero leaks/errors/contracts, p959.85s.
Extraction/agent code is unchanged from48b106c; latest full combined81/90,6/6.
