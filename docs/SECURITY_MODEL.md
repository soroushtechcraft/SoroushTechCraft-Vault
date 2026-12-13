# Security Model

## Assets
Stored usernames, passwords, URLs, notes, TOTP seeds, and record metadata.

## Primary threat
Offline access to a copied vault file. Argon2id increases the cost of password guessing; AES-GCM provides confidentiality and integrity when the master password and endpoint remain uncompromised.

## Out of scope
Compromised endpoints, malicious runtime/dependencies, keyloggers, screen capture, memory forensics, physical coercion, weak/reused master passwords, and secrets exposed while unlocked.

## Controls
- Argon2id with bounded parameters and a random salt.
- AES-256-GCM with a fresh random nonce for every encryption.
- Authenticated metadata and strict envelope validation.
- Atomic writes to reduce corruption during ordinary saves.
- No plaintext export or plaintext persistence by the application.
- Tests for wrong passwords, tampering, malformed KDF parameters, and CRUD behavior.

## Limitations
Python does not guarantee secure zeroization of immutable objects. File permissions depend on OS and umask. The project has not received an independent cryptographic or application security audit.
