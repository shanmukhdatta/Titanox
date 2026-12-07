# Titanox constraints

Authority: PROBLEM_STATEMENT.md official sources; IDEA.md current product baseline; docs/adr/ existing decisions; references/README.md provenance.

| Area | Known constraint | Unknown / design consequence |
|---|---|---|
| Phase | Design and approval preparation only; user requested a fresh implementation and the bounded earlier prototype/tickets are now stored on a separate archive branch; the product is advisory, not autonomous | No application feature implementation, new implementation tickets, spending, deployment or submission until relevant design gates and explicit user authorization |
| Schedule | Official submission date 6 December 2026 (S4); current preparation date 4 December | Exact cutoff/timezone, extension and user's delivery priority unconfirmed; do not silently reduce scope |
| Hardware | No project-specific allocation verified | Host CPU/RAM/GPU, cloud quota, storage and concurrency must be established before resource-fit approval |
| Budget | No project spending authorized | API/model/hosting ceiling and account access unknown; compare local/API alternatives without assuming paid access |
| Software | Brand/stack/solver/database choices deliberately open in current IDEA | Older FastAPI/Z3/SQLite/React proposals are candidates; review versions and licenses |
| Runtime | Finite correction retries; truthful progress, cancellation/retry, durable history | Latency, startup, upload/page size, throughput, offline/network and hosting targets unknown |
| Inputs | PDF, DOCX, CSV, XLSX, PNG, JPEG, including charts/diagrams (IDEA §9) | Language/OCR coverage and max sizes unknown; additional JSON/YAML graph imports require scope evidence |
| Data | Private supplied case facts; unfamiliar sources; two unrelated domains for product evaluation | No pinned evaluation corpus, labels, calibration set or licensed demo pack is present |
| Confidence | Numeric correctness probability only when calibrated for applicable evaluated cases | Choose metrics, dataset sizes, thresholds and uncertainty bounds through research; no fake percentages |
| Reasoning | Unknown is not false; conflicts and unsupported formalization remain explicit | Solver limitations/timeouts cannot be relabelled satisfied |
| Security/privacy | Source content is untrusted evidence; workspace-private sources/decisions/corrections; no external action authority | Choose authentication, retention/deletion, parser isolation and provider data-handling controls; permissions remain explicit |
| Learning | Verify outcomes within supplied records; local facts never become universal facts; version updates and regression gate | No real-world authenticity guarantee; define activation, rollback and acceptable-regression criteria |
| Audit | Preserve historical source/graph/rule/model/learner versions and actual recorded operations | Deletion may remove source content; retain record with explicit audit gap, never claim perfect reproducibility after deletion |
| License/IP | Required component/data/model permissions and third-party disclosure (S2) | Repository has no confirmed release license; workflow transfer is user-authorized; no general release license inferred |
| Evaluation | Official weights in PROBLEM_STATEMENT; product scenarios and unseen two-domain evaluation in IDEA | Detailed official test harness unspecified; benchmark claims require real measurements |
| Delivery | Viewable presentation/PDF, repository and ≤5-minute video (S3) | Presentation template verified (S5); participant-only updates and exact cutoff remain unverified |

Missing resource and delivery facts block dependent design approval, not all research. Capture assumptions as provisional, identify their owner, and avoid claiming resource feasibility until checked.
