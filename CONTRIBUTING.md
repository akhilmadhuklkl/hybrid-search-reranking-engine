# Contributing

## Local setup

On Windows, run the setup script from the repository root:

```powershell
.\scripts\setup-local.ps1
```

Use `-Semantic` only when you need the optional CPU embedding and reranking profile. The default BM25 profile is faster and uses less disk space.

## Verification

Run the consolidated checks before opening a pull request:

```powershell
.\scripts\verify-local.ps1
```

After starting the local services, include `-RunSmokeTest` to exercise the live API and UI. Use `-RequireSemantic` only with the semantic profile running.

## Pull requests

- Keep changes focused and explain the user-visible or operational impact.
- Add or update tests for behavior changes.
- Update the README when commands, ports, or environment variables change.
- Use a descriptive commit message and include validation results in the pull request.
