import pytest

from app.core.security import create_access_token, decode_token, hash_password, verify_password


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
