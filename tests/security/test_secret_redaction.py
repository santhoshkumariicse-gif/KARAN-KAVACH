import pytest
from security.secrets import SecretRedactor

def test_aws_key_redaction():
    text = "Connecting to s3 with key AKIAIOSFODNN7EXAMPLE and secret."
    redacted = SecretRedactor.redact_string(text)
    assert "AKIAIOSFODNN7EXAMPLE" not in redacted
    assert "[REDACTED_SECRET]" in redacted

def test_openai_key_redaction():
    text = "sk-aBcDeFgHiJkLmNoPqRsTuVwXyZ0123456789aBcDeFgHiJk"
    redacted = SecretRedactor.redact_string(text)
    assert redacted == "[REDACTED_SECRET]"

def test_generic_password_redaction():
    text = "Here is the db_password: 'super_secret_password_123!'"
    redacted = SecretRedactor.redact_string(text)
    assert "super_secret_password_123!" not in redacted
    assert "[REDACTED_SECRET]" in redacted
    
def test_dict_recursive_redaction():
    payload = {
        "event_id": "123",
        "metadata": {
            "token": "sk-aBcDeFgHiJkLmNoPqRsTuVwXyZ0123456789aBcDeFgHiJk",
            "db_password": "super_secret_password_123!"
        },
        "tags": ["safe", "AKIAIOSFODNN7EXAMPLE"]
    }
    
    redacted = SecretRedactor.redact_dict(payload)
    
    assert redacted["event_id"] == "123"
    assert redacted["metadata"]["token"] == "[REDACTED_SECRET]"
    assert "super_secret_password_123!" not in redacted["metadata"]["db_password"]
    assert redacted["tags"][1] == "[REDACTED_SECRET]"
