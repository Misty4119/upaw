# Security Policy

## Supported versions

Security fixes target the latest release on the `main` branch. Older releases
may not receive fixes.

## Reporting a vulnerability

Please use GitHub's **Report a vulnerability** action on the repository's
Security Advisories page:
<https://github.com/Misty4119/upaw/security/advisories/new>.
Do not disclose an unpatched vulnerability in a public issue. If private
vulnerability reporting is temporarily unavailable, contact the maintainer
through the GitHub profile and include only the details needed to establish
private contact.

Include the affected version, impact, reproduction steps, and any suggested
mitigation. Do not include secrets or unrelated user data.

## Security scope

UPAW supplies instructions and optional local workflow utilities. It does not
authenticate host identity, create an operating-system sandbox, authorize
external effects, or provide a remote service. Review the host's permissions
and the [security and authority model](docs/05-security-authority.md) before
enabling local command execution or integrating an external executor.

## Automated code analysis

GitHub CodeQL default setup analyzes the repository's Python and GitHub Actions
code. Review current findings in
[GitHub code scanning](https://github.com/Misty4119/upaw/security/code-scanning).
CodeQL does not evaluate skill instructions, model behavior, licensing,
package provenance, or the host's permissions; those require separate review
and verification.
