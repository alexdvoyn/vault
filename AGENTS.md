<!-- BEGIN:nextjs-agent-rules -->
# This is NOT the Next.js you know

This version has breaking changes — APIs, conventions, and file structure may all differ from your training data. Read the relevant guide in `node_modules/next/dist/docs/` before writing any code. Heed deprecation notices.
<!-- END:nextjs-agent-rules -->

# Copilot efficiency rules

For repository tasks, stay inside the repository first: inspect code, run targeted local validation, and only use external browsing tools when the user explicitly asks for current web information or browser-based verification.

Do not use `web_search`, `web_fetch`, or Playwright to visit deployed/public URLs for routine code tasks in this repository. If external access is blocked or not clearly required, continue with repo-only analysis instead of spending more turns retrying external tools.
