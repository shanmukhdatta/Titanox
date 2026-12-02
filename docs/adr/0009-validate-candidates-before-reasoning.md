# Validate candidates before reasoning

AI extraction produces candidate facts and rule interpretations with source links. A separate grounding check determines whether the cited source region supports each candidate before symbolic reasoning may treat it as established. Unsupported candidates remain inspectable but cannot prove a decision. This adds processing cost and may leave more cases indeterminate, but prevents an extraction error from being laundered into a formal proof.
