# Existing TrustChain AI prototype tickets — documentary inventory

Source: 17 legacy Markdown tickets under `.scratch/trustchain-ai/issues/`, reviewed from Titanox `main` commit `48cef6efcee3b0f31a58bef9ecf6911c6b97cd5c` on 2026-12-08. **Classification is based on documented checklist fields and scope notes, not newly executed tests or proof of general implementation.**

| Ticket | Legacy feature | Historical checklist state | Qualification |
| --- | --- | --- | --- |
| 01 | Private workspace session | documented-complete | Historical acceptance checkboxes checked; not reverified |
| 02 | PDF grounded answer | documented-complete | Historical acceptance checkboxes checked; not reverified |
| 03 | DOCX policy decision | documented-complete | Historical acceptance checkboxes checked; not reverified |
| 04 | Policy exception priority | documented-complete | Historical acceptance checkboxes checked; not reverified |
| 05 | Conflict and missing-answer gate | documented-complete | Historical acceptance checkboxes checked; not reverified |
| 06 | Spreadsheet decision | documented-complete | Historical acceptance checkboxes checked; not reverified |
| 07 | Visual artifact decision | documented-partial | Recorded unchecked acceptance item |
| 08 | Continue pending decision | documented-complete | Historical acceptance checkboxes checked; not reverified |
| 09 | Source replacement/redecision | documented-complete | Historical acceptance checkboxes checked; not reverified |
| 10 | Inspect/export decision | documented-complete | Historical acceptance checkboxes checked; not reverified |
| 11 | Live run controls | documented-complete | Historical acceptance checkboxes checked; not reverified |
| 12 | Evaluated confidence | documented-complete | Historical acceptance checkboxes checked; not reverified |
| 13 | Outcome comparison | documented-complete | Historical acceptance checkboxes checked; not reverified |
| 14 | Feedback learning | documented-complete | Bounded PDF learning checks complete; broader modalities remain out of scope |
| 15 | Decision analytics | documented-complete | Historical acceptance checkboxes checked; not reverified |
| 16 | Private data control | documented-complete | Historical acceptance checkboxes checked; not reverified |
| 17 | Full multidomain acceptance | documented-partial | Recorded unchecked acceptance item |

**14** legacy tickets contain only checked acceptance boxes and **2** contain unchecked boxes (07, 17). Ticket **14** also documents remaining DOCX, spreadsheet and visual feedback-learning scope despite checked acceptance boxes for its narrower PDF behavior. Therefore these numbers do **not** establish that 15 full features are generally complete.

All 17 still have `**Status:** ready-for-agent`, which is a **triage** state, not the code-completion state. Preserve legacy `**Blocked by:**`, completed commits, checkboxes and partially implemented notes. Do **not** select all 17 as new work or mark any of them independently verified. Before further implementation, inspect and test each actual capability against the proposed DG designs and 18 canonical OBJ requirements. An approved new specification and its fresh dependency-aware tickets should supersede, not overwrite, the historical prototype tracker.

The primary known gaps include visual semantic interpretation (07), broader feedback-learning modalities (14), and general unseen multi-domain semantic interpretation (17). The old `README.md` is preserved under `docs/prototype-status.md` for precise documented prototype limits. `docs/agents/issue-tracker.md` describes the proposed optional separation of historical work state from the five Matt Pocock triage statuses; it is not a new triage label.
