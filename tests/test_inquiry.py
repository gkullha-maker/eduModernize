import pytest

from tests.helpers.html import text

VALID = {"subject": "Hello", "your_name": "Kim", "your_email": "kim@example.com",
         "purpose": "Comment", "body": "Nice bread"}
THANKS = "We've received your message and will get back to you shortly."


@pytest.mark.tid("T-INQUIRY-001-INT-001")
def test_valid_inquiry_shows_thank_you_screen(client):
    # Given: 모든 필수 항목을 채운 문의
    # When: 문의를 보낸다
    response = client.post("/contact-us/", VALID)
    # Then: 감사 화면이 뜬다
    assert response.status_code == 200
    html = text(response)
    assert "form-page-thanks" in html
    assert THANKS in html


@pytest.mark.tid("T-INQUIRY-001-INT-002")
@pytest.mark.parametrize("missing", ["subject", "your_name", "your_email", "purpose", "body"])
def test_incomplete_inquiry_does_not_show_thank_you_screen(client, missing):
    # Given: 필수 항목 하나가 빠진 문의
    data = {k: v for k, v in VALID.items() if k != missing}
    # When: 문의를 보낸다
    html = text(client.post("/contact-us/", data))
    # Then: 감사 화면이 뜨지 않는다
    assert "form-page-thanks" not in html
    assert THANKS not in html
