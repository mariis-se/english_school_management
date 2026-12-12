from datetime import datetime, timedelta, timezone
from uuid import uuid4

import jwt

from app.security.security import SECRET_KEY, ALGORITHM

from app.security.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token
)

# Проверка хеширования пароля
def test_hash_password():

    password = "TestPassword123"

    hashed = hash_password(password)

    assert hashed != password
    assert hashed.startswith("$argon2id$")

# Проверка правильного пароля
def test_correct_password():

    password = "TestPassword123"

    hashed = hash_password(password)

    assert verify_password(password, hashed) is True

# Проверка неправильного пароля
def test_incorrect_password():

    hashed = hash_password("TestPassword123")

    assert verify_password("WrongPassword", hashed) is False

# Проверка использования случайной соли
def test_password_hashes_are_different():

    password = "TestPassword123"

    hash1 = hash_password(password)
    hash2 = hash_password(password)

    assert hash1 != hash2

# Проверка старой неактивной учётной записи
def test_disabled_account():

    result = verify_password(
        "TestPassword123",
        "DISABLED_TEST_ACCOUNT"
    )

    assert result is False

# Проверка создания JWT
def test_create_access_token():

    token = create_access_token({
        "sub": "1"
    })

    assert isinstance(token, str)
    assert len(token.split(".")) == 3

# Проверка декодирования JWT
def test_decode_access_token():

    token = create_access_token({
        "sub": "1"
    })

    payload = decode_access_token(token)

    assert payload is not None
    assert payload["sub"] == "1"
    assert "iat" in payload
    assert "exp" in payload
    assert "jti" in payload

# Проверка недействительного JWT
def test_invalid_token():

    payload = decode_access_token("invalid_token")

    assert payload is None

# Проверка уникальности токенов
def test_unique_tokens():

    token1 = create_access_token({"sub": "1"})
    token2 = create_access_token({"sub": "1"})

    payload1 = decode_access_token(token1)
    payload2 = decode_access_token(token2)

    assert payload1 is not None
    assert payload2 is not None

    assert payload1["jti"] != payload2["jti"]

# Проверка срока действия токена
def test_token_expiration():

    token = create_access_token({
        "sub": "1"
    })

    payload = decode_access_token(token)

    assert payload is not None
    assert payload["exp"] > payload["iat"]

    # Проверка просроченного токена
def test_expired_token():

    now = datetime.now(timezone.utc)

    token = jwt.encode(
        {
            "sub": "1",
            "iat": now - timedelta(hours=2),
            "exp": now - timedelta(hours=1),
            "jti": str(uuid4())
        },
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    assert decode_access_token(token) is None


# Проверка токена с неправильной подписью
def test_wrong_token_signature():

    now = datetime.now(timezone.utc)

    token = jwt.encode(
        {
            "sub": "1",
            "iat": now,
            "exp": now + timedelta(hours=1),
            "jti": str(uuid4())
        },
        "incorrect_secret_key_for_testing_123456789",
        algorithm=ALGORITHM
    )

    assert decode_access_token(token) is None


# Проверка токена без идентификатора пользователя
def test_token_without_user_id():

    token = create_access_token({})

    assert decode_access_token(token) is None