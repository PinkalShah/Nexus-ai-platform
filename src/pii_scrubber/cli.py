import argparse
from pathlib import Path

from pii_scrubber.scrubber import scrub_file, write_audit_report


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Scrub PII (emails, phones, credit cards) from log files."
    )
    parser.add_argument("--input", required=True, help="Path to input .log or .jsonl file")
    parser.add_argument("--output", required=True, help="Path to write scrubbed output file")
    parser.add_argument(
        "--audit",
        default="redaction_audit.json",
        help="Path to write audit JSON (default: redaction_audit.json)",
    )

    args = parser.parse_args()

    audit_data = scrub_file(Path(args.input), Path(args.output))
    write_audit_report(audit_data, Path(args.audit))
    print(f"Done! Scrubbed file written to {args.output} and audit to {args.audit}")


if __name__ == "__main__":
    main()
