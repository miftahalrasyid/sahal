import html
import nh3

GMAIL_DOMAINS = {"gmail.com", "googlemail.com","sahal.com"}

def sanitize_text(value: str) -> str:
    """Strip all HTML tags using nh3 and decode HTML entities to keep plain text clean."""
    if not isinstance(value, str):
        return value
    cleaned = nh3.clean(value, tags=set())
    return html.unescape(cleaned).strip()

def canonicalize_email(email: str) -> str:
    """Sanitize and normalize an email address, applying Gmail dot and +alias rules."""
    if not isinstance(email, str):
        return email

    cleaned = sanitize_text(email).lower()
    if "@" not in cleaned:
        return cleaned

    local_part, domain = cleaned.rsplit("@", 1)
    local_part = local_part.split("+", 1)[0]
    if domain in GMAIL_DOMAINS:
        local_part = local_part.split("+", 1)[0]
        local_part = local_part.replace(".", "")
        domain = "gmail.com"

    return f"{local_part}@{domain}"
