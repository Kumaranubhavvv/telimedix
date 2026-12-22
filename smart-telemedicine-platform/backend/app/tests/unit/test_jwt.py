
from uuid import uuid4

import pytest

from app.security.jwt_handler import (
    create_access_token,
    create_refresh_token,
    decode_access_token,
    decode_refresh_token,
)


def test_create_and_decode_access_token():
    user_id = uuid4()

    token = create_access_token(user_id)
    payload = decode_access_token(token)

    assert payload["sub"] == str(user_id)
    assert payload["type"] == "access"


def test_create_and_decode_refresh_token():
    user_id = uuid4()

    token = create_refresh_token(user_id)
    payload = decode_refresh_token(token)

    assert payload["sub"] == str(user_id)
    assert payload["type"] == "refresh"


def test_access_token_cannot_be_used_as_refresh_token():
    token = create_access_token(uuid4())

    with pytest.raises(ValueError):
        decode_refresh_token(token)


def test_refresh_token_cannot_be_used_as_access_token():
    token = create_refresh_token(uuid4())

    with pytest.raises(ValueError):
        decode_access_token(token)


def test_invalid_token_is_rejected():
    with pytest.raises(ValueError):
        decode_access_token("invalid.token.value")
