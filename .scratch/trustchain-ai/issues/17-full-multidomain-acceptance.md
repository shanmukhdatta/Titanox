# 17: Demonstrate the whole product

**What to build:** Unseen cases from two unrelated domains exercise all six formats and the full Decision, audit, Outcome, and learning flow.

**Blocked by:** 06: Decide from spreadsheet evidence; 07: Decide from visual evidence; 08: Continue a Pending Decision; 09: Re-decide after source replacement; 10: Inspect and export a Decision; 11: Control a live run; 12: Show evaluated confidence; 14: Learn from a confirmed mistake; 15: Review Decision analytics; 16: Control and delete private data

**Status:** ready-for-agent

**Partial implementation:** Public-HTTP held-out cases and a [demo guide](../../../docs/multidomain-acceptance.md) cover two domains and all six file formats, including explicit image-interpretation failure. Full visual semantic reasoning and general natural-language coverage remain unverified.

**Provider update:** Groq text and image candidates remain provisional; live provider behavior and broad evaluation remain outstanding.

- [x] The demo covers support, violation, conflict, missing facts, correction or abstention, and later Outcome using real operations.
- [x] An end-to-end behavior test covers this user flow.
- [ ] Unfamiliar visual content and policy wording produce grounded semantic decisions across both domains.
