import re

EMAIL_PATTERN = re.compile(
    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
)

PHONE_PATTERN = re.compile(
    r"(?<!\d)(?:\+\d{1,3}[-.\s])?(?:\d{3}[-.\s]?\d{3}[-.\s]?\d{4}|\d{10})(?!\d)"
)

CARD_CANDIDATE_PATTERN = re.compile(
     r"(?<!\d)(?:\d[ -]?){12,18}\d(?!\d)"
)

def is_valid_credit_card(number : str) -> bool:
    cleaned = number.replace("-","").replace(" ","")
    if not (cleaned.isascii() and cleaned.isdigit()):
        return False
    if not 13 <= len(cleaned) <=  19:
        return False

    digit = [int(d) for d in cleaned]
    for i in range(len(digit) -2, -1, -2):
        digit[i] *= 2
        if digit[i] > 9:
            digit[i] -= 9

    return sum(digit) %10 == 0