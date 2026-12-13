<div align="center">

# SoroushTechCraft Vault
**Local-first • Encrypted • Open source**

[فارسی](README.fa.md) · [English](README.md) · [Русский](README.ru.md)

A local-first password vault built around authenticated encryption and a transparent security model.

</div>

## Status
**Version 0.2.0** · Active development · CLI interface.

Implemented: encrypted vault files, Argon2id key derivation, AES-256-GCM, entry CRUD/search, password and passphrase generation, RFC 6238 TOTP, encrypted backup/restore, CLI, tests and CI.

## Features
- AES-256-GCM authenticated encryption with a fresh 96-bit nonce per save.
- Argon2id with a per-vault random salt.
- Local encrypted file storage; no plaintext export.
- Add, list, search, show and delete entries (record update is available through the Python API).
- Cryptographically secure password and passphrase generators.
- TOTP code generation for stored secrets.
- Encrypted-container backup and restore.
- Non-echoing master-password prompt.

## Quick start
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
python -m pip install -e ".[dev]"
pytest
stc-vault --help
```

```bash
stc-vault init
stc-vault add
stc-vault list
stc-vault search github
```

Use a long, unique master password. There is no recovery mechanism.

## Security
The master password is not stored. AES-GCM detects tampering. KDF parameters are bounded before derivation. This project does not protect against endpoint compromise, malware, keyloggers, memory inspection, or physical access to an unlocked device. Python cannot guarantee complete zeroization of secrets in memory. The project has not undergone an independent security audit; do not rely on it as the sole store for irreplaceable credentials.

See [Security policy](SECURITY.md) and [Security model](docs/SECURITY_MODEL.md).

## Documentation
- [Architecture](docs/ARCHITECTURE.md)
- [Security model](docs/SECURITY_MODEL.md)
- [Changelog](CHANGELOG.md)

## Development
```bash
python -m pip install -e ".[dev]"
ruff check .
pytest
```
MIT License. See [LICENSE](LICENSE).
