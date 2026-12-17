import json

from pii_scrubber.scrubber import scrub_file, scrub_line, write_audit_report
from pii_scrubber.validators import (
    CARD_CANDIDATE_PATTERN,
    EMAIL_PATTERN,
    PHONE_PATTERN,
    is_valid_credit_card,
)


def test_valid_luhn_credit_card():
    assert is_valid_credit_card("4532 0151 1283 0366") is True
    assert is_valid_credit_card("1234567812345670") is True


def test_invalid_luhn_non_pii_16_digit_id():
    # Same 16-digit shape, fails Luhn -> must NOT be treated as a card
    assert is_valid_credit_card("1234567812345678") is False


def test_email_and_phone_patterns():
    assert EMAIL_PATTERN.search("user: rahul.sharma@company.com logged in") is not None
    assert PHONE_PATTERN.search("call +91-9876543210 now") is not None


def test_phone_pattern_ignores_16_digit_id():
    # Thanks to (?<!\d) and (?!\d), a 16-digit ID should NOT match as a 10-digit phone
    assert PHONE_PATTERN.search("order_id=4532015112830366") is None
    assert CARD_CANDIDATE_PATTERN.search("order_id=4532015112830366") is not None


def test_email_and_phone_masking():
    counts = {"emails": 0, "phones": 0, "credit_cards": 0}
    line = "email=rahul.sharma@company.com phone=+91-9876543210\n"
    scrubbed = scrub_line(line, counts)

    assert scrubbed == "email=r***a@company.com phone=+91-******3210\n"
    assert counts == {"emails": 1, "phones": 1, "credit_cards": 0}


def test_credit_card_masking_and_non_pii_id_untouched():
    counts = {"emails": 0, "phones": 0, "credit_cards": 0}
    line = "card=4532 0151 1283 0366 order_id=1234567812345678\n"
    scrubbed = scrub_line(line, counts)

    assert scrubbed == "card=****-****-****-0366 order_id=1234567812345678\n"
    assert counts == {"emails": 0, "phones": 0, "credit_cards": 1}


def test_scrub_file_and_audit_report(tmp_path):
    in_file = tmp_path / "app.log"
    out_file = tmp_path / "scrubbed.log"
    audit_file = tmp_path / "redaction_audit.json"

    in_file.write_text(
        "INFO user=rahul.sharma@company.com card=4532-0151-1283-0366\n"
        "INFO phone=+91-9876543210 order=9999888877776661\n",
        encoding="utf-8",
    )

    audit = scrub_file(in_file, out_file)
    write_audit_report(audit, audit_file)

    assert out_file.read_text(encoding="utf-8") == (
        "INFO user=r***a@company.com card=****-****-****-0366\n"
        "INFO phone=+91-******3210 order=9999888877776661\n"
    )

    saved = json.loads(audit_file.read_text(encoding="utf-8"))
    assert saved["total_lines_processed"] == 2
    assert saved["entities_masked"] == {
        "emails": 1,
        "phones": 1,
        "credit_cards": 1,
        "total": 3,
    }
    assert "execution_time_ms" in saved
    assert "peak_memory_kb" in saved


def test_empty_file(tmp_path):
    in_file = tmp_path / "empty.log"
    out_file = tmp_path / "empty_out.log"
    in_file.write_text("", encoding="utf-8")

    audit = scrub_file(in_file, out_file)

    assert out_file.read_text(encoding="utf-8") == ""
    assert audit["total_lines_processed"] == 0
    assert audit["entities_masked"]["total"] == 0
