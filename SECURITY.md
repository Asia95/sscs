# Security Policy

## Supported Versions

Only the latest release receives security updates. Please upgrade to the latest version before reporting an issue.

## Reporting a Vulnerability

If you find something suspicious report it privately, using one of these channels:

- GitHub private vulnerability reporting: go to this repository's 'Security' tab and click 'Report a vulnerability'.
- Email: security@sscs.com

### What is in scope

- Signature verification that accepts an invalid or forged signature
- Inclusion or consistency proof verification that accepts an invalid proof
- Mishandling of data returned by the Rekor server (for example, crashes or unsafe behavior on malformed responses)
- Vulnerabilities in this project's dependencies that affect how this tool behaves

You will be kept informed of progress. If the report is not accepted as a vulnerability, you will receive an explanation.
Security fixes are given priority and might be enough to cause a new version to be released.

### Dependency updates

Dependencies are pinned in `poetry.lock`. When a vulnerability is published for a dependency (for example, `requests` or `cryptography`), the dependency is updated with `poetry update <package>` and a new version is released.
