# Contributing

We welcome all contributions to improve this program.

## Reporting Issues

Before opening an issue, search the existing issues to check that it hasn't already been reported.

### Bug reports

Please include:

- A clear description in the title
- The command you ran, including all options
- What you expected to happen and what actually happened
- The full error message or traceback
- Your operating system, Python version (`python --version`) and the project version

### Feature requests

Please include:

- The problem you are trying to solve
- The change or new option you are proposing
- Any alternatives you considered

## Making Changes

1. Create a branch from `main` with a descriptive name:

   ```
   git checkout -b fix/consistency-proof-error
   ```

   Use a prefix such as `fix/`, `feature/`, `docs/` or `refactor/`.

2. Keep each pull request focused on one change. Unrelated fixes should go in separate pull requests.

3. If you add, remove or update a dependency, use Poetry and commit both `pyproject.toml` and `poetry.lock`.

## Coding Style

All code must follow PEP 8. The project's tools enforce this, and their settings are in `pyproject.toml`.

- Code is formatted with ruff. Run the formatter before committing:

  ```
  poetry run ruff format .
  ```

- The linter must report 0 errors:

  ```
  poetry run ruff check
  ```

- Mypy must report no errors:

  ```
  poetry run mypy main.py merkle_proof.py util.py
  ```

- Bandit must report no new issues:

  ```
  poetry run bandit -c pyproject.toml -r .
  ```

General guidelines:

- Validate all input, including data returned by the Rekor server, and raise a clear error when it is invalid.
- Do not commit secrets, private keys and debug output

## Testing Requirements

Tests are written with pytest and live in the `tests/` folder.

- Every bug fix must include a test that fails before the fix and passes after it.
- Every change must include tests for both the success case and the failure cases.
- All tests must pass before a pull request is merged:

  ```
  poetry run pytest
  ```

## Commit

- Sign your commits (`git commit -S`) so their authorship can be verified.

## Submitting a Pull Request

Before opening a pull request, make sure that:

- The code is formatted
- The linter reports 0 errors
- mypy reports no errors
- bandit reports no new issues
- All tests pass and new tests cover your change
- Documentation is updated if behavior or options changed

Then open a pull request against the `main` branch. In the description:

- Explain what the change does and why it is needed
- Link the related issue
- Describe how you tested it

At least one codeowner must approve the pull request before it is merged.
