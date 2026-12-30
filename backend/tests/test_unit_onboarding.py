"""Pure unit tests (no database): identifier validators, signed upload links and content inspection."""
from __future__ import annotations

import uuid
from datetime import date

import pytest

from app.core.errors import DomainError
from app.services import shops, storage
from tests.shop_helpers import jpeg_bytes, new_gstin, pdf_bytes, png_bytes, sha

FID = uuid.uuid4()
KEY = b"k" * 32


def test_gstin_check_digit():
    assert shops.valid_gstin("27AAPFU0939F1ZV")  # published sample GSTIN
    assert shops.valid_gstin(new_gstin())
    bad = "27AAPFU0939F1ZW"
    assert not shops.valid_gstin(bad)
    assert not shops.valid_gstin("27AAPFU0939F1Z")  # too short
    assert not shops.valid_gstin("99AAPFU0939F1ZV".lower())
    assert not shops.valid_gstin("00AAPFU0939F1ZV")  # no state 00


@pytest.mark.parametrize("raw,ok", [("+919830012345", True), ("+91 98300-12345", True), ("919830012345", False), ("+0123456", False), ("12345", False), ("+91abc", False)])
def test_phone(raw, ok):
    if ok:
        assert shops.clean_phone(raw, "p", required=True).startswith("+")
    else:
        with pytest.raises(DomainError):
            shops.clean_phone(raw, "p", required=True)


def test_reason_minimum_is_measured_after_trimming():
    assert shops.reason_required("   long enough reason   ") == "long enough reason"
    with pytest.raises(DomainError):
        shops.reason_required("   short ")
    with pytest.raises(DomainError):
        shops.reason_required(None)


def test_licence_dates():
    ok = shops.clean_licence({"licenceType": "DRUG_LICENCE_RETAIL", "licenceNo": " X1 ", "issuedOn": date(2024, 1, 1), "validUntil": date(2030, 1, 1)}, "l", today=date(2026, 1, 1))
    assert ok["licence_no"] == "X1"
    with pytest.raises(DomainError):
        shops.clean_licence({"licenceType": "DRUG_LICENCE_RETAIL", "licenceNo": "X", "issuedOn": date(2024, 1, 1), "validUntil": date(2025, 12, 31)}, "l", today=date(2026, 1, 1))
    # valid_until == today is still valid
    shops.clean_licence({"licenceType": "DRUG_LICENCE_RETAIL", "licenceNo": "X", "issuedOn": date(2024, 1, 1), "validUntil": date(2026, 1, 1)}, "l", today=date(2026, 1, 1))


def test_signed_upload_links():
    args = dict(file_id=FID, sha256=sha(b"a"), size=1, content_type="application/pdf")
    exp, sig = storage.sign_upload(KEY, ttl_seconds=60, now=1000.0, **args)
    assert storage.verify_upload(KEY, exp=exp, sig=sig, now=1030.0, **args)
    assert not storage.verify_upload(KEY, exp=exp, sig=sig, now=1061.0, **args)  # expired
    assert not storage.verify_upload(KEY, exp=exp, sig=sig, now=1030.0, **{**args, "size": 2})  # any signed field changes the signature
    assert not storage.verify_upload(KEY, exp=exp, sig=sig, now=1030.0, **{**args, "content_type": "image/png"})
    assert not storage.verify_upload(KEY, exp=exp, sig=sig, now=1030.0, **{**args, "file_id": uuid.uuid4()})
    assert not storage.verify_upload(b"z" * 32, exp=exp, sig=sig, now=1030.0, **args)
    assert not storage.verify_upload(KEY, exp=exp + 1000, sig=sig, now=1030.0, **args)  # exp cannot be extended


def test_storage_key_has_no_personal_data():
    owner = uuid.uuid4()
    assert storage.storage_key("KYC_DOCUMENT", owner, FID) == f"kyc_document/{owner}/{FID}"


def test_content_sniffing_ignores_the_claimed_type():
    assert storage.sniff(pdf_bytes()) == "application/pdf"
    assert storage.sniff(jpeg_bytes()) == "image/jpeg"
    assert storage.sniff(png_bytes()) == "image/png"
    assert storage.sniff(b"MZ\x90\x00 an executable") is None
    assert storage.sniff(b"<html><script>") is None


def test_structural_scan():
    assert storage.scan_content("application/pdf", pdf_bytes("x")) == "CLEAN"
    assert storage.scan_content("application/pdf", pdf_bytes("x")[:-8]) == "REJECTED"  # no end-of-file marker
    for token in (b"/JavaScript", b"/JS", b"/Launch", b"/EmbeddedFile", b"/OpenAction"):
        assert storage.scan_content("application/pdf", pdf_bytes("x").replace(b"%%EOF", token + b" 1 0 R\n%%EOF")) == "REJECTED", token
    assert storage.scan_content("application/pdf", pdf_bytes("/JSON-looking text")) == "CLEAN"  # a longer name is not active content
    assert storage.scan_content("image/jpeg", jpeg_bytes()) == "CLEAN"
    assert storage.scan_content("image/jpeg", jpeg_bytes()[:-2]) == "REJECTED"
    assert storage.scan_content("image/png", png_bytes()) == "CLEAN"
    assert storage.scan_content("image/png", png_bytes()[:-6]) == "REJECTED"
    assert storage.scan_content("text/html", b"<html>") == "REJECTED"
