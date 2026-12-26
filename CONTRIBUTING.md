# Contributing to Dynamic Control

A useful first contribution is a Windows install report. You can also review the documentation, write a test with mocks or fix a UI issue without paying for a model subscription.

[First issues](https://github.com/rohith-2026/dynamic-control/issues?q=is%3Aopen+is%3Aissue+label%3A%22good+first+issue%22) · [Help wanted](https://github.com/rohith-2026/dynamic-control/issues?q=is%3Aopen+is%3Aissue+label%3A%22help+wanted%22) · [Windows setup](README.md#windows-setup)

## Pick one outcome

Check existing issues first. Leave a comment describing what you plan to test or change so two people do not duplicate the work. For a large change, discuss the approach and expected behavior before implementing it.

| Area | Where to start | Useful evidence |
| --- | --- | --- |
| Setup | `scripts/`, [backend guide](docs/BACKEND.md) | First failed command on a fresh checkout |
| Model selection | `extensions/engines/`, `tests/test_router.py` | A deterministic regression test with mock providers |
| Desktop actions | `bridge/`, `tests/test_backend.py` | Denied, cancelled and approved cases using fake actions |
| User interface | `frontend/src/`, [UI guide](docs/UI.md) | Before and after views with sample data, keyboard and viewport checks |

## Work on your fork

Fork the repository on GitHub. Substitute your own username and pick a descriptive branch name.

```powershell
git clone https://github.com/YOUR-USERNAME/dynamic-control.git
Set-Location dynamic-control
git remote add upstream https://github.com/rohith-2026/dynamic-control.git
git fetch upstream
git switch -c fix/windows-startup upstream/main
```

Follow the [setup guide](README.md#windows-setup) from the virtual environment step. Keep the separate OpenJarvis checkout out of your commit.

## Verify the smallest relevant change

Run the checks that match your change from the project root. Document any skips and the reason. A documentation-only change can be checked with GitHub's Markdown preview and a link review.

```powershell
# Focused model routing tests
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_router.py -v

# Backend suite
.\.venv\Scripts\python.exe -m unittest discover -s tests -v

# Type checking and production build
npm --prefix frontend run build

# Browser checks with the backend running and Chrome available
npm --prefix frontend test
```

Avoid live provider calls in automated tests. Use fixtures or mocks. Keep credentials out of logs and preserve the loopback binding, approval checks, emergency stop and private-mode routing. Report security problems privately to the maintainer. Never include working credentials or personal data in public reports.

## Send a pull request

Stage only your intended paths. For example, for a change to the router tests alone, run the following.

```powershell
git add -- tests/test_router.py
git diff --cached --check
git diff --cached
git commit -m "Cover local model selection when memory is low"
git push -u origin HEAD
```

Open a pull request from your fork to `rohith-2026/dynamic-control` on `main`. Link the issue and include expected behavior, results, and known limitations. Use a clean test account for screenshots. Remove keys, launch links, cookies, local filenames, recorded speech and model data before sharing anything.

Keep the existing license notices. If introducing a dependency, explain why it is needed and record its source and license in the [third-party register](THIRD_PARTY_REPOSITORIES.md). Avoid unrelated edits in `references/`.
