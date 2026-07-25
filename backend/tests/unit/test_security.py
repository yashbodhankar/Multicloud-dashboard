import pytest

from app.core.security import (
    create_access_token,
    decode_token,
    decrypt_secret,
    encrypt_secret,
    hash_password,
    validate_password_strength,
    verify_password,
)


@pytest.mark.asyncio
async def test_token_encode_decode_roundtrip():
    token = create_access_token(subject="alice", role="admin")
    payload = decode_token(token)
    assert payload["sub"] == "alice"
    assert payload["role"] == "admin"


def test_password_hash_verification():
    password_hash = hash_password("correct-horse")

    assert verify_password("correct-horse", password_hash) is True
    assert verify_password("wrong", password_hash) is False


def test_password_strength_rejects_weak_values():
    with pytest.raises(ValueError):
        validate_password_strength("short")
    with pytest.raises(ValueError):
        validate_password_strength("lowercase1")
    with pytest.raises(ValueError):
        validate_password_strength("NoNumbers")


def test_secret_encryption_roundtrip_does_not_store_plaintext():
    encrypted = encrypt_secret("secret-value")

    assert encrypted != "secret-value"
    assert decrypt_secret(encrypted) == "secret-value"
