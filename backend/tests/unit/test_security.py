import pytest

from app.core.security import create_access_token, decode_token


@pytest.mark.asyncio
async def test_token_encode_decode_roundtrip():
    token = create_access_token(subject="alice", role="admin")
    payload = decode_token(token)
    assert payload["sub"] == "alice"
    assert payload["role"] == "admin"
