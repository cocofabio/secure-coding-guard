# AI Integration Security

Use when code adds LLM prompts, tools, agents, RAG, vector search, web browsing,
automation, or actions taken from model output.

Required defaults:

- Treat model output as untrusted input.
- Separate instructions, user data, retrieved data, and tool arguments.
- Require allowlists for tool names, destinations, file paths, and side effects.
- Validate structured outputs against schemas.
- Keep secrets out of prompts, logs, retrieved context, and tool transcripts.
- Add human confirmation for external writes, payments, account changes, and
  privileged actions.

Red gate triggers:

- Model output directly executes shell, SQL, HTTP writes, or account actions.
- RAG content can override system/developer instructions.
- Tools can access secrets or broad filesystem/network scope without policy.
