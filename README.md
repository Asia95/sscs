# Python Rekor Monitor Template

[![CI](https://github.com/Asia95/sscs/actions/workflows/ci.yml/badge.svg)](https://github.com/Asia95/sscs/actions/workflows/ci.yml)
[![OpenSSF Scorecard](https://api.securityscorecards.dev/projects/github.com/Asia95/sscs/badge)](https://securityscorecards.dev/viewer/?uri=github.com/Asia95/sscs)
[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/18034/badge)](https://www.bestpractices.dev/projects/18034)

This project is a command-line tool that verifies entries in the Sigstore Rekor public transparency log.

This tool lets you check that:

- an artifact's signature is valid and its log entry is included in the tree
- the log has only grown between an older checkpoint and the latest one

## Requirements

- Python 3.15
- Poetry for dependency management

## Installation

1. Install Poetry, if you don't have it:

   ```
   pipx install poetry
   ```

2. Clone the repository and enter the project folder

3. Install the dependencies:

   ```
   poetry install
   ```

## Usage

```
poetry run python main.py [options]
```

| Option | Description |
|---|---|
| `-d`, `--debug` | Debug mode |
| `-c`, `--checkpoint` | Obtain latest checkpoint from Rekor Server public instance |
| `--inclusion` | Verify inclusion of an entry in the Rekor Transparency Log using log index and artifact filename. Usage: --inclusion 126574567 |
| `--artifact` | Artifact filepath for verifying signature |
| `--consistency` | Verify consistency of a given checkpoint with the latest checkpoint. |
| `--tree-id` | Tree ID for consistency proof |
| `--tree-size` | Tree size for consistency proof |
| `--root-hash` | Root hash for consistency proof |

### Get the latest checkpoint

```
poetry run python main.py -c
```

This prints the current tree ID, tree size and root hash.

### Verify inclusion of an artifact

```
poetry run python main.py --inclusion 126574567 --artifact artifact.md
```

This fetches the log entry, extracts the signature and the signing certificate, verifies the signature over your artifact file, and then checks the Merkle inclusion proof. On success it prints:

```
Offline verification successful
```

### Verify consistency with a previous checkpoint

```
poetry run python main.py --consistency --tree-id <TREE_ID> --tree-size <TREE_SIZE> --root-hash <ROOT_HASH>
```

Use the values from an earlier `-c` run. The tool fetches the latest checkpoint, requests a consistency proof from Rekor and verifies it. On success it prints:

```
Consistency verification successful
```

## Project structure

| File | Purpose |
|---|---|
| `main.py` | Command-line interface, Rekor API requests, inclusion and consistency checks |
| `util.py` | Extracts the public key from a certificate and verifies artifact signatures |
| `merkle_proof.py` | Merkle tree hashing and inclusion/consistency proof verification |
| `pyproject.toml` | Project metadata, dependencies and tool configuration |
| `poetry.lock` | Exact pinned versions of all dependencies |

## Development

The development tools (ruff, mypy and bandit) are installed by `poetry install` and configured in the `[tool.*]` sections of `pyproject.toml`.

### Formatting

Ruff formats the code in a PEP 8 compliant style:

```
poetry run ruff format .
```

### Linting

```
poetry run ruff check
```

Use `poetry run ruff check --fix` to fix issues automatically where possible. The linter should report 0 errors.

### Type checking

Mypy checks the type annotations. Install the type stubs once, then run it:

```
poetry run mypy --install-types --non-interactive main.py merkle_proof.py util.py
poetry run mypy main.py merkle_proof.py util.py
```

### Security scanning (SAST)

Bandit scans the code for common security issues:

```
poetry run bandit -c pyproject.toml -r .
```
