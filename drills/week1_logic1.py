def is_valid_credit_card(number:str) -> bool:
    number = number.replace(" ","").replace("-","")
    if not number.isdigit():
        return False
    
    if not 13 <= len(number) <=19:
        return False

    digits = [int(digit) for digit in number]

    for i in range(len(digits) -2, -1, -2):
        digits[i] = digits[i]*2

        if digits[i] > 9:
            digits[i] -= 9

    total = sum(digits)

    return total % 10 == 0


if __name__ == "__main__":
    test_cases = [
        ("4532 0151 1283 0366", True),   # Valid Visa
        ("4532-0151-1283-0367", False),  # Invalid check digit
        ("1234567812345670", True),      # Valid Luhn test number
        ("1234567812345678", False),     # Invalid Luhn
        ("12345", False),                # Too short
        ("4532 0151 1283 036a", False),  # Non-digit character
        ("", False),                     # Empty string
    ]

    for card, expected in test_cases:
        result = is_valid_credit_card(card)
        status = "PASS" if result == expected else "FAIL"
        print(f"[{status}] {repr(card)} -> got {result}, expected {expected}")