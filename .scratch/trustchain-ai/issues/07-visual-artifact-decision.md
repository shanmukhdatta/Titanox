# 07: Decide from visual evidence

**What to build:** A Decision uses a PNG or JPEG chart or diagram and opens its image region, or reports why interpretation failed.

**Blocked by:** 03: Decide from a DOCX policy

**Status:** ready-for-agent

**Partial implementation:** PNG/JPEG decode, whole-image inspection, and an explicit failed-interpretation gate are integrated. Chart or diagram interpretation still requires a working OCR/vision runtime.

**Provider update:** An optional Groq vision candidate path can show a provisional, whole-image-cited observation when `GROQ_API_KEY` is configured. It has fake-provider tests but has not been verified live or calibrated for visual correctness.

- [ ] Both formats have real extraction paths that can interpret chart or diagram content; low-quality interpretation is visible.
- [x] An end-to-end behavior test covers upload, inspection, and the failed-interpretation path.
