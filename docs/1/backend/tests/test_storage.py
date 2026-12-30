from __future__ import annotations

from uuid import uuid4

import pytest

from app.integrations.storage import (
    StorageError,
    generate_private_object_key,
    generate_signed_url,
    validate_upload,
    verify_signed_url,
)


def test_validate_upload_mime_and_size_checks():
    validate_upload("image/png", 1024)
    validate_upload("application/pdf", 2048)

    with pytest.raises(StorageError) as bad_mime:
        validate_upload("application/x-msdownload", 1024)
    assert bad_mime.value.code == "UNSUPPORTED_MIME_TYPE"

    with pytest.raises(StorageError) as zero_size:
        validate_upload("image/jpeg", 0)
    assert zero_size.value.code == "INVALID_FILE_SIZE"

    with pytest.raises(StorageError) as too_large:
        validate_upload("image/webp", 20 * 1024 * 1024)
    assert too_large.value.code == "FILE_TOO_LARGE"


def test_generate_private_object_key_is_non_public_and_safe():
    owner = uuid4()
    key = generate_private_object_key("pod", owner, "../../evil/signature.png")
    assert key.startswith(f"private/pod/{owner}/")
    assert ".." not in key
    assert key.endswith("signature.png")


def test_signed_url_verify_expiry_and_tamper_rejection():
    secret = "test-signing-secret"
    key = generate_private_object_key("pod", uuid4(), "proof.jpg")

    url = generate_signed_url(key, secret=secret, expires_in_seconds=60, now=1_000)
    assert verify_signed_url(url, secret=secret, now=1_050) == key

    with pytest.raises(StorageError) as expired:
        verify_signed_url(url, secret=secret, now=1_061)
    assert expired.value.code == "URL_EXPIRED"

    tampered = url.replace("sig=", "sig=deadbeef")
    with pytest.raises(StorageError) as bad_sig:
        verify_signed_url(tampered, secret=secret, now=1_050)
    assert bad_sig.value.code == "INVALID_SIGNATURE"
