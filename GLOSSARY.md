# Titanox

Titanox supports questions and decisions across domains using sources supplied for the user's current context.

The earlier prototype is named TrustChain AI in some existing source files. Use **Titanox** for the product; preserve historical code names unless a reviewed migration authorizes renaming.

## Language

**Source**:
An original document, record, or artifact supplied as context for a user's question. Case-specific factual claims must be grounded in a **Source**.

**Source Version**:
A particular state of a **Source** that a **Decision Record** can identify even after the source is replaced.

**Source Role**:
The part a **Source** plays in a **Decision Context**, such as policy, application, supporting data, or outcome record.

**Evidence**:
A specific part of a **Source** that bears on a claim, rule, or **Decision**.

**Candidate Claim**:
A proposed fact or rule interpretation extracted from a **Source** whose support has not yet been established.

**Evidence Score**:
An assessment of how strongly a particular **Evidence** item supports or refutes a particular claim; it is distinct from the **Confidence Score** for a whole **Decision**.

**Used Evidence**:
**Evidence** assigned an explicit, inspectable role in the recorded **Decision**. Its recorded role does not establish the private causal influence of that evidence on an AI model.

**Evidence Graph**:
The linked representation of **Sources**, **Evidence**, claims, rules, conflicts, and **Decisions**.

**Fact Status**:
The standing of a claim in the **Evidence Graph**: supported, refuted, disputed by opposing evidence, or unknown because evidence is missing.

**Material Claim**:
A claim whose truth could change the **Decision** or a significant part of its justification.

**Proof Obligation**:
The **Evidence** or rule-derived support required to establish a **Material Claim** for a **Decision**.

**Decision**:
An advisory answer or recommendation to a user's question, including a request for more information or an abstention when warranted.

**Session**:
A conversation containing a user's questions, selected **Sources**, and the **Decisions** made in response.

**Decision Context**:
The question, selected **Sources**, and relevant prior conversation available when a **Decision** is made.

**Pending Decision**:
An unresolved request for a **Decision** awaiting information needed to answer the user's question reliably.

**Decision Record**:
An inspectable account of a **Decision**, the **Used Evidence**, applicable rules, unresolved questions, and subsequent outcome information.

**Confidence Score**:
A calibrated estimate of the chance that a **Decision** is correct for cases represented by the evaluation data.

**Answer Verification**:
A check of a proposed **Decision** against available **Evidence**, applicable rules, and opposing evidence before it is presented to the user.

**Rule Interpretation**:
A proposed meaning of a rule found in a **Source**, including its conditions, exceptions, and applicability to a **Decision**.

**Workspace**:
The private collection of a signed-in user's **Sources**, questions, **Decisions**, and **Decision Records**.

**Outcome**:
What happened after a **Decision** in a case where a later result can be observed.

**Outcome Feedback**:
A report about an **Outcome** that has not yet met the requirements for verification.

**Outcome Verification**:
A check of a reported **Outcome** against supporting material after the original **Decision** was recorded.

**Verified Outcome**:
An **Outcome** established within a **Workspace** by a supplied result record that has no unresolved **Outcome Conflict**. Verification is relative to the supplied records.

**Outcome Conflict**:
A disagreement between supplied records about an **Outcome** that prevents it from being treated as established until the disagreement is resolved.

**Correction**:
An evidence-backed change to a claim, rule interpretation, or **Decision** after an error is identified; the earlier **Decision Record** remains available.


**Source Region**:
A page passage, cell, range, or image area identified within a **Source Version** as the origin of a specific claim, rule, or observation.

**Source Snapshot**:
The identified set of **Source Versions** and selected context held fixed for a particular decision attempt.

**Validated Claim**:
A **Candidate Claim** whose status has been checked against the relevant **Source Region**; validation establishes its source-relative standing, not independent real-world authenticity.

**Rule Check**:
The result of applying an interpreted rule to the known case facts. It may be satisfied, violated, conflicting, or indeterminate.

**Decision Candidate**:
A proposed answer or recommendation that has not passed the final release obligations.

**Release Disposition**:
The recorded decision on what may be communicated as an advisory answer, conditional finding, supported rejection, deferral, escalation, or abstention.

**Prediction**:
A statement recorded before observing a later **Outcome**, specifying what is expected under declared conditions and limits.

**Prediction Contract**:
The recorded conditions, measure, time horizon, and other requirements needed to compare a **Prediction** with a later **Outcome**.

**Comparability**:
Whether a supplied **Outcome** can be validly compared with the frozen **Prediction**, given the same measure, conditions, and time horizon.

**Error Attribution**:
An assessment of which evidenced failure or limitation may have contributed to an incorrect or unsupported outcome; a discrepancy alone is not causal proof.

**Learning Candidate**:
A proposed versioned change based on eligible, verified feedback. It does not affect future **Decisions** until the relevant evaluation and activation requirements pass.

**Regression Gate**:
A required evaluation of a proposed change against prepared cases and critical invariants before its activation.

**Audit Gap**:
An explicit limit on reproducing or inspecting a historical **Decision Record**, for example because supporting private source content was deleted.
