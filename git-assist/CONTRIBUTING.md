# Default Commit Message Rules

Fallback convention when a repository defines no commit rules of its own (Conventional Commits).

## Format

```text
<type>(<scope>): <subject>

<body>

<footer>
```

- **Header** (required): lowercase `<type>`, optional `(<scope>)`, imperative `<subject>` with no trailing period. Add `!` before `:` for breaking changes.
- **Body / Footer** (optional): separated by a blank line; use `BREAKING CHANGE: <summary>` in the footer when applicable.

## Types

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

## Examples

```text
feat(auth): add token refresh endpoint
fix(parser): handle empty input without panicking
docs: clarify installation prerequisites
feat(api)!: remove legacy v1 routes

BREAKING CHANGE: drop `/v1/*` endpoints in favor of `/v2/*`
```
