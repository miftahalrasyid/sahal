import pytest
from api.utils.sanitizers import sanitize_text, canonicalize_email

@pytest.mark.parametrize("dirty,expected", [
    ("<script>alert('xss')</script>Hello", "Hello"),
    ("<b>Bold</b> & <i>Italic</i>", "Bold & Italic"),
    ("  <img src=x onerror=alert(1)>Miftah  ", "Miftah"),
    ("Plain text", "Plain text"),
])
def test_sanitize_text(dirty, expected):
    assert sanitize_text(dirty) == expected

@pytest.mark.parametrize("raw_email,expected", [
    ("Miftah@Example.COM", "miftah@example.com"),
    ("  miftah@example.com  ", "miftah@example.com"),
    ("mi.ft.ah@gmail.com", "miftah@gmail.com"),
    ("miftah+sahal@gmail.com", "miftah@gmail.com"),
    ("M.I.F.T.A.H+test@GMAIL.COM", "miftah@gmail.com"),
    ("miftah+work@googlemail.com", "miftah@gmail.com"),
    ("first.last@company.com", "first.last@company.com"),
    ("<script>alert(1)</script>miftah+tag@gmail.com", "miftah@gmail.com"),
])
def test_canonicalize_email(raw_email, expected):
    assert canonicalize_email(raw_email) == expected