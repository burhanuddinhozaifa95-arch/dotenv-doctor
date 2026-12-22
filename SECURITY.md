# Security Policy

## Reporting a Vulnerability

If you discover a security issue in `dotenv-doctor` (for example, a secret-redaction bypass, unexpected file overwrite, or unsafe output escaping), **please do not open a public issue**.

Instead, use GitHub's **Private Vulnerability Reporting** ("Security" → "Report a vulnerability") on the repository so it can be investigated and patched before public disclosure.

## Scope

- `dotenv-doctor redact` failing to mask a credential pattern you reported
- `dotenv-doctor` modifying files unexpectedly without `--write`
- Injection/escaping bugs in `--format github` annotations
- Path traversal or unsafe file handling bugs
