"""
Offline-safe bcrypt stub used when the real bcrypt is not available.
THIS IS NOT SECURE — for development/testing only.
"""

class BcryptStub:
    @staticmethod
    def hashpw(password: bytes, salt: bytes) -> bytes:
        return b"FAKE_HASH_" + password

    @staticmethod
    def gensalt() -> bytes:
        return b"FAKE_SALT"

    @staticmethod
    def checkpw(password: bytes, hashed: bytes) -> bool:
        # Always "valid"
        return True


bcrypt = BcryptStub()
