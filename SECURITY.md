# Security Policy

## Reporting
Do not publish exploitable vulnerabilities in public issues. Contact the repository owner privately through GitHub Security Advisories.

## Scope
The project is under active development and has not received an independent security audit. It is not recommended as the sole store for critical credentials.

The application protects vault contents at rest when the master password is strong and the host is trustworthy. It does not protect against endpoint compromise, malware, keyloggers, malicious dependencies, memory inspection, shoulder surfing, or access to an unlocked session.

## Cryptographic design
- AES-256-GCM authenticated encryption.
- Argon2id password-based key derivation.
- 16-byte random salt and 12-byte GCM nonce.
- Versioned envelope; header authenticated as associated data.
- No plaintext export feature.

Never commit vault files, passwords, TOTP seeds, or real credentials. Use synthetic data in tests.
