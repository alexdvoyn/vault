# Contributing to Vault

## Development Guidelines

### Branch Naming

Use descriptive, scoped branch names:

```
feat/vendor-import-csv
fix/auth-redirect-loop
chore/update-stripe-config
```

### Pull Requests

- Keep PRs scoped to a single feature or fix.
- For large UI features, break work into incremental, reviewable chunks.
- Include a short description of _what_ and _why_ in the PR body.

### UI Components

Reusable components live in `src/components/ui/`. Import them via the barrel export:

```ts
import { Button, Input, FormField } from "@/components/ui";
```

When adding or modifying a UI component:

1. Place it in `src/components/ui/`.
2. Export it from `src/components/ui/index.ts`.
3. Use `cn()` from `@/lib/utils` for conditional class merging.

### Environment Variables

When adding a new env var:

1. Add it to `.env.example` with a placeholder value and comment.
2. Reference it in code via `process.env.VAR_NAME`.
3. Document whether it is required or optional.

### Testing

- Add tests alongside new features, especially for critical paths (auth, billing, evidence).
- Place test files next to the source file with a `.test.ts` or `.test.tsx` suffix.
- Run tests with `npm test` (once a test runner is configured).

### Linting

```bash
npm run lint
```

### Building

```bash
npm run build
```
