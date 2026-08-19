For this repository, default to repo-only investigation and validation.

- Prefer reading files, searching the codebase, and running targeted local commands before using any external browsing tools.
- Do not use `web_search`, `web_fetch`, or Playwright unless the user explicitly asks for current external information or browser-based verification.
- Do not visit deployed/public app URLs for routine code tasks. If external access is blocked or unnecessary, continue with local analysis instead of retrying external tools.
