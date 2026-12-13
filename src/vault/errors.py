"""Domain-specific exceptions."""
class VaultError(Exception):
    """Base exception for expected vault failures."""
class InvalidPasswordError(VaultError):
    """The supplied master password cannot authenticate the vault."""
class VaultFormatError(VaultError):
    """The vault envelope is malformed or unsupported."""
class EntryNotFoundError(VaultError):
    """A requested entry does not exist."""
