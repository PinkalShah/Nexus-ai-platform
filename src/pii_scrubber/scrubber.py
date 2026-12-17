import functools
import json
import re
import time
import tracemalloc
from pathlib import Path

from pii_scrubber.validators import (
    CARD_CANDIDATE_PATTERN,
    EMAIL_PATTERN,
    PHONE_PATTERN,
    is_valid_credit_card,
)


def _mask_email(match: re.Match, counts:dict[str, int]) ->str:
    counts["emails"] += 1
    email = match.group(0)
    local, domain = email.split("@", 1)
    if len(local) <= 2:
        masked_local = f"{local[0]}***"
    else:
        masked_local = f"{local[0]}***{local[-1]}"
    return f"{masked_local}@{domain}"

def _mask_phone(match: re.Match, counts: dict[str, int]) -> str:
    counts["phones"] += 1
    phone = match.group(0)

    # Keep country code prefix (e.g. "+91-") if present, mask digits except last 4
    prefix = ""
    body = phone
    if phone.startswith("+"):
        for idx, ch in enumerate(phone):
            if ch in "-. ":
                prefix = phone[: idx + 1]
                body = phone[idx + 1 :]
                break

    masked_body = re.sub(r"\d", "*", body[:-4]) + body[-4:]
    return f"{prefix}{masked_body}"


def _mask_card_if_valid(match: re.Match, counts: dict[str, int]) -> str:
    candidate = match.group(0)
    if not is_valid_credit_card(candidate):
        return candidate  # Non-Luhn ID: leave untouched

    counts["credit_cards"] += 1
    digits_only = candidate.replace(" ", "").replace("-", "")
    return f"****-****-****-{digits_only[-4:]}"


def scrub_line(line: str, counts: dict[str, int]) -> str:
    """Mask credit cards, emails, and phone numbers in a single line."""
    line = CARD_CANDIDATE_PATTERN.sub(
        lambda m: _mask_card_if_valid(m, counts), line
    )
    line = EMAIL_PATTERN.sub(lambda m: _mask_email(m, counts), line)
    line = PHONE_PATTERN.sub(lambda m: _mask_phone(m, counts), line)
    return line



def profile_stage(func):
    """Measure execution time (ms) and peak traced memory (KB) of a pipeline stage."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        tracemalloc.start()
        start = time.perf_counter()
        try:
            result = func(*args, **kwargs)
        finally:
            elapsed_ms = round((time.perf_counter() - start) * 1000, 3)
            _, peak_bytes = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            peak_kb = round(peak_bytes / 1024, 3)

        print(f"[profile] {func.__name__}: {elapsed_ms} ms | peak={peak_kb} KB")
        if isinstance(result, dict):
            result["execution_time_ms"] = elapsed_ms
            result["peak_memory_kb"] = peak_kb
        return result

    return wrapper


def stream_scrubbed_lines(input_path: Path, counts: dict[str, int]):
    """Yield scrubbed lines one at a time to keep memory usage flat."""
    with input_path.open("r", encoding="utf-8") as infile:
        for line in infile:
            yield scrub_line(line, counts)


@profile_stage
def scrub_file(input_path: str | Path, output_path: str | Path) -> dict:
    """Stream-scrub an input log/jsonl file and return an audit summary."""
    in_path = Path(input_path)
    out_path = Path(output_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    counts = {"emails": 0, "phones": 0, "credit_cards": 0}
    total_lines = 0

    with out_path.open("w", encoding="utf-8") as outfile:
        for scrubbed_line in stream_scrubbed_lines(in_path, counts):
            outfile.write(scrubbed_line)
            total_lines += 1

    return {
        "total_lines_processed": total_lines,
        "entities_masked": {
            **counts,
            "total": sum(counts.values()),
        },
    }


def write_audit_report(audit_data: dict, audit_path: str | Path) -> Path:
    """Write the redaction audit summary as formatted JSON."""
    path = Path(audit_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(audit_data, indent=2), encoding="utf-8")
    return path