---
description: Create a Secure Coding Guard security contract for a high-risk feature.
---

# Security Contract

Create `.security/contracts/<feature>.yaml` from
`templates/sec-contract.yaml`. Fill every field that can be derived from the
current task and codebase:

- Trust boundaries
- Data classification
- Authentication and object/function-level authorization
- Feature-specific threats and controls
- Secure defaults preserved
- Residual risk
- Whether human security review is required

Use the user's language for the summary. Do not use the contract to weaken
secure defaults. If a risk is accepted, create a separate risk acceptance record
from `templates/risk-acceptance.yaml`.
