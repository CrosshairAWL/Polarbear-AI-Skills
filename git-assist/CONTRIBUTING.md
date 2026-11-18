# Contributing Guide

To keep our history clean, we follow the following commit message convention.

## Commit Message Guidelines

We follow the **Conventional Commits** specification:

### Format

Each commit message consists of a **header**, a **body** and a **footer**. The header has a special format that includes a **type**, a **scope** and a **subject**:

```
<type>(<scope>): <subject>
<BLANK LINE>
<body>
<BLANK LINE>
<footer>
```

The **header** is mandatory and the **scope** of the header is optional.

### Types

Must be one of the following:

- **feat**: A new feature
- **fix**: A bug fix
- **docs**: Documentation only changes
- **style**: Changes that do not affect the meaning of the code (white-space, formatting, missing semi-colons, etc)
- **refactor**: A code change that neither fixes a bug nor adds a feature
- **perf**: A code change that improves performance
- **test**: Adding missing tests or correcting existing tests
- **build**: Changes that affect the build system or external dependencies (example scopes: gulp, broccoli, npm)
- **ci**: Changes to our CI configuration files and scripts (example scopes: Travis, Circle, BrowserStack, SauceLabs)
- **chore**: Other changes that don't modify src or test files

### Examples

**Feature**
```
feat(mod): add del user's modules
```

**Bug Fix**
```
fix(unload): resolve ml purge problems
```

**Documentation**
```
docs: update README for newer changelogs
```

**Breaking Change**
```
feat(pycl)!: use OMP as cpu limit

BREAKING CHANGE: replaced OMP with systemd-run
```