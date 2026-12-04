import re
from dataclasses import dataclass

EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE_RE = re.compile(r"(?<!\w)(?:\+?\d[\d .()\-]{7,}\d)(?!\w)")
CARD_RE = re.compile(r"(?<!\d)(?:\d[ -]?){13,19}(?!\d)")


@dataclass(frozen=True)
class Redaction:
    text: str
    emails: int
    phones: int
    cards: int


def _luhn_valid(value: str) -> bool:
    digits = [int(ch) for ch in value if ch.isdigit()]
    if not 13 <= len(digits) <= 19:
        return False
    total = 0
    parity = len(digits) % 2
    for index, digit in enumerate(digits):
        if index % 2 == parity:
            digit *= 2
            if digit > 9:
                digit -= 9
        total += digit
    return total % 10 == 0


def redact_sensitive(text: str) -> Redaction:
    cards = 0
    phones = 0
    emails = 0

    def card_sub(match: re.Match) -> str:
        nonlocal cards
        candidate = match.group(0)
        if _luhn_valid(candidate):
            cards += 1
            return "[REDACTED_CARD]"
        return candidate

    redacted = CARD_RE.sub(card_sub, text)

    def email_sub(match: re.Match) -> str:
        nonlocal emails
        emails += 1
        return "[REDACTED_EMAIL]"

    redacted = EMAIL_RE.sub(email_sub, redacted)

    def phone_sub(match: re.Match) -> str:
        nonlocal phones
        candidate = match.group(0)
        digits = re.sub(r"\D", "", candidate)
        # Avoid redacting short IDs or ordinary quantities.
        if 10 <= len(digits) <= 15:
            phones += 1
            return "[REDACTED_PHONE]"
        return candidate

    redacted = PHONE_RE.sub(phone_sub, redacted)
    return Redaction(redacted, emails, phones, cards)
