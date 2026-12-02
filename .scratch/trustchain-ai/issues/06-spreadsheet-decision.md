# 06: Decide from spreadsheet evidence

**What to build:** A Decision uses CSV and XLSX values and opens the exact supporting cells.

**Blocked by:** 03: Decide from a DOCX policy

**Status:** ready-for-agent

**Completed:** f2e216c (CSV/XLSX cell decisions and integration verification)

- [x] Both formats have inspectable cell provenance; extraction failures cannot silently prove a rule.
- [x] An end-to-end behavior test covers this user flow.

## Integration follow-up

- [x] A DOCX policy can use a CSV or XLSX application fact from the same Decision Context; both source regions appear in the proof path. This closes the cross-format gap found during integration.

**Integrated:** 1f819214c411da63310b8321a0923aebf94f8ccd
