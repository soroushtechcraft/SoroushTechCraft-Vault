# Architecture

## Data flow
1. The user supplies a master password through a non-echoing prompt.
2. The envelope header is parsed and bounded KDF parameters are validated.
3. Argon2id derives a 256-bit key using the password and per-vault salt.
4. AES-256-GCM authenticates and decrypts the payload using the canonical header as associated data.
5. The in-memory record model is modified.
6. On save, a fresh nonce is generated and the payload is encrypted before atomic file replacement.

## Modules
- `crypto.py`: KDF and authenticated encryption.
- `storage.py`: encrypted file lifecycle and atomic writes.
- `models.py`: record validation and serialization.
- `vault.py`: high-level CRUD and search.
- `generator.py`: password and passphrase generation.
- `totp.py`: RFC 6238 code generation.
- `backup.py`: encrypted-container copy and restore.
- `cli.py`: command-line interface.

The application uses maintained cryptographic libraries rather than custom cipher implementations. Records are JSON-encoded only inside authenticated ciphertext.
