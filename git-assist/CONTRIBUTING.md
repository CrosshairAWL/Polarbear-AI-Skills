# Default Git Conventions

Fallback rules when a repository defines none of its own (Conventional Commits).

## Types

Shared by both commit headers and branch names:

| Type | Use for |
|---|---|
| `feat` | New feature |
| `fix` | Bug fix |
| `docs` | Documentation only |
| `style` | Formatting, whitespace, non-functional style |
| `refactor` | Code restructure without behavior change |
| `perf` | Performance improvement |
| `test` | Adding or updating tests |
| `build` | Build system or external dependencies |
| `ci` | CI/CD workflows and scripts |
| `chore` | Maintenance outside source/tests |

## Commit Messages

```text
<type>(<scope>): <subject>

<body>

<footer>
```

- **Header** (required): lowercase `<type>`, optional `(<scope>)`, imperative `<subject>`, no trailing period. Add `!` before `:` for breaking changes.
- **Body / Footer** (optional): separated by a blank line; use `BREAKING CHANGE: <summary>` in the footer when applicable.

```text
feat(auth): add token refresh endpoint
fix(parser): handle empty input without panicking
docs: clarify installation prerequisites
feat(api)!: remove legacy v1 routes

BREAKING CHANGE: drop `/v1/*` endpoints in favor of `/v2/*`
```

## Branch Names

```text
<type>/<scope>-<short-subject>
<type>/<short-subject>
```

- Reuse `<type>` (and optional `<scope>`) in lowercase kebab-case (`a-z`, `0-9`, `-`).
- Keep a single `/` after `<type>` to avoid Git ref-path collisions; omit `!` in branch names.

```text
feat/auth-token-refresh
fix/parser-empty-input
docs/install-prerequisites
feat/api-remove-v1-routes
```
