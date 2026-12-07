import pytest
from app.security import create_access_token, decode_access_token, hash_password, verify_password

def test_password_hash_and_verify():
    encoded = hash_password("CorrectHorseBattery9")
    assert encoded != "CorrectHorseBattery9"
    assert verify_password("CorrectHorseBattery9", encoded)
    assert not verify_password("wrong-password", encoded)

def test_short_password_rejected():
    with pytest.raises(ValueError): hash_password("short")

def test_token_has_tenant_and_role_claims():
    claims = decode_access_token(create_access_token("user-123", "org-456", "admin"))
    assert claims["sub"] == "user-123"
    assert claims["org"] == "org-456"
    assert claims["role"] == "admin"
