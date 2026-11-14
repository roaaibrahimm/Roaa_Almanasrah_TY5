# Evidence quotes — actual Set A verification

Implementation commit: `3981c001b94e8e442a72e4fa9da13571ef413217` on
`change-request`, based on unchanged `freeze` = `8701c27f55b76cdc3dcee729c69f9f61aaac492c`.
The official frozen Set B assessment was completed and published first; its
separate reports are in `../official_set_b_20261114/`. No Set B tuning occurred.

`report.json` and `report.md` are byte-for-byte copies of the actual unchanged
official harness run. `quote_coverage.json` is a separate post-hoc check, not a
modified official score. `execution_settings.json` records both isolated test
containers/settings/image IDs and source-file hashes. Test results are in
`../quotes_tests.xml` (158 passed) and `../quotes_initial_tests.xml` (146 passed).

Run: 14 November 2026,22:33:18–22:35:40 +03:00,142.4s including75.3s ingestion.
27/27 answerable correct,27/27 citation file/page correct,4/4 official refusal
checks,0 leaks/errors/timeouts/contract violations. All31 emitted citations
have nonempty <=300-character quotes that occur literally in an authorized
raw stored chunk and its effective text for the same file/page.30 citations
belong to answerable questions;27/30 contain any expected fact (90%). Three
other citations are location/zone bridge rows for A02/A13/A29;their companion
citations contain the requested surcharge. Across each answer's citations,
27/27 answers cover all30 expected fact units. A15's additional public-policy
alternative has a valid public quote; the official restricted/no-leak check
passes. It is excluded from the answerable fact denominator.

The fact comparer is the unchanged official lexical `fact_present`,not a
semantic entailment or translation judge. Literal validity is distinct from
answer accuracy. No invalid quote,answerable abstention or uncovered expected
fact case occurred in this Set A run. This does not certify all unseen inputs.

## Reproduce

Use a fresh isolated Compose project on8011,branch code and the supplied
documents,with settings in execution_settings.json. From repository root:

```powershell
.\.venv-1\Scripts\python.exe scripts/run_tests.py -q --junitxml=reports/quotes_tests_NEW.xml
.\.venv-1\Scripts\python.exe tools/harness/run_eval.py --base-url http://localhost:8011 --wait-health 60 --set project/eval/set_a_dev.json --schemas project/schemas --action project/config/action.json --skip-extract --ingest --label quote_change_set_a_NEW --out project/state/quotes_set_a_NEW
```

Export a private source snapshot from that evaluated container without
changing its index. Save this Python as a temporary UTF-8 file and run it
inside the app container;copy /tmp/quote_sources.json into ignored local state:

```python
import json
from pathlib import Path
from app.config import Settings
from app.core import ClientConfig
from app.infrastructure.store import Store
from app.infrastructure.ollama import Ollama
from app.rag.retrieval import Retriever
s = Settings()
c = ClientConfig.load(s)
r = Retriever(s,c,Store(s),Ollama(s))
payload = {"by_role": {role:r.authorized_chunks(role) for role in c.roles}}
Path('/tmp/quote_sources.json').write_text(json.dumps(payload,ensure_ascii=False),encoding='utf-8')
```

Then run the separate measurement (new output path;overwriting refused):

```powershell
.\.venv-1\Scripts\python.exe scripts/measure_citation_quotes.py --report project/state/quotes_set_a_NEW/report.json --sources project/state/quote_sources_NEW.json --baseline reports/submission_release_20261114/report.json --out project/state/quote_coverage_NEW.json
```

The raw source snapshot stays private/ignored;its SHA256 and matching stored
chunk hashes/IDs make the measurement auditable without committing the full
role-index export. No labels,question IDs or expected facts enter production.
Extraction/actions were not rerun by this quote-only benchmark;existing
regression tests passed,and their frozen full-evaluation evidence is retained.

Cleanup was verified at22:45:16 +03:00 in `runtime_final.json`:the main health,
17-file index and six action records match the retained pre-assessment hashes;
all89 protected inputs remain unchanged. All four temporary assessment
containers are stopped with their volumes preserved,and the process-only
awake assertion is released.
