import re

import pytest
from django.apps import apps

from tests.helpers.cases import case
from tests.helpers.html import text
from tests.helpers.pages import update_page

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


# 근거: FEATURE_CHECKLIST 4.7 F-INQUIRY-001 [확인: Question] 선택지 전체
@pytest.mark.tid("T-INQUIRY-001-INT-003")
@pytest.mark.parametrize("purpose", [
    case("normal", "comment", "Comment"),
    case("normal", "question", "Question"),
    case("normal", "feedback", "Feedback"),
])
def test_every_purpose_choice_shows_thank_you_screen(client, purpose):
    # Given: 선택지 하나를 고른 유효한 문의
    data = dict(VALID, purpose=purpose)
    # When: 문의를 보낸다
    html = text(client.post("/contact-us/", data))
    # Then: 감사 화면이 뜬다
    assert THANKS in html


# 근거: F-INQUIRY-002 [확인] 형식 오류와 선택지 밖 값은 감사 화면 없음, 오류 문구는 제목에서만 보인다 (의심-11, D1: 현재 유지)
REQUIRED = "This field is required."
INVALID_CASES = [
    case("invalid", "bad-email", {"your_email": "bad"}, False),
    case("invalid", "choice-out-of-list", {"purpose": "Nope"}, False),
    case("invalid", "whitespace-body", {"body": " "}, False),
    case("missing", "subject-shows-error", {"subject": ""}, True),
    case("missing", "name-error-not-shown-suspect-11", {"your_name": ""}, False),
    case("missing", "body-error-not-shown-suspect-11", {"body": ""}, False),
]


@pytest.mark.tid("T-INQUIRY-002-INT-001")
@pytest.mark.parametrize("change,error_shown", INVALID_CASES)
def test_invalid_inquiry_is_rejected_and_errors_show_only_for_subject(client, change, error_shown):
    # Given: 한 항목을 잘못 채우거나 비운 문의
    data = dict(VALID, **change)
    # When: 문의를 보낸다
    html = text(client.post("/contact-us/", data))
    # Then: 감사 화면이 뜨지 않고, 필수 오류 문구는 제목 항목에서만 나온다
    assert THANKS not in html
    assert (REQUIRED in html) == error_shown


# 근거: F-INQUIRY-003 [확인] 유효 문의는 제출 1건과 메일 1통 (us@example.com), 나머지 행은 레거시 관측
MAIL_SUBJECT = "Contact message from Wagtail Demo site"
SUBMISSION_CASES = [
    case("normal", "valid", {}, {}, 1, 1),
    case("invalid", "invalid-input", {"your_email": "bad"}, {}, 0, 0),
    case("missing", "no-recipient", {}, {"to_address": ""}, 1, 0),
]


@pytest.mark.tid("T-INQUIRY-003-INT-001")
@pytest.mark.parametrize("change,form_fields,submissions,mails", SUBMISSION_CASES)
def test_inquiry_is_saved_and_mailed_to_staff(client, mailoutbox, change, form_fields, submissions, mails):
    # Given: 받는 주소가 설정된(또는 비운) 문의 양식과 입력
    update_page("contact-us", **form_fields)
    submission_model = apps.get_model("wagtailforms", "FormSubmission")
    before = submission_model.objects.count()
    # When: 문의를 보낸다
    client.post("/contact-us/", dict(VALID, **change))
    # Then: 제출 내역과 메일 건수가 기대와 같다
    assert submission_model.objects.count() - before == submissions
    assert len(mailoutbox) == mails
    if mails:
        assert mailoutbox[0].to == ["us@example.com"]
        assert mailoutbox[0].subject == MAIL_SUBJECT


# 근거: F-INQUIRY-004 [확인] 항목 5개, 선택지 3개, 슬래시 없는 주소는 301
@pytest.mark.tid("T-INQUIRY-004-FUNC-001")
def test_inquiry_screen_shows_form_fields_and_choices(client):
    # Given: 문의 양식 페이지
    # When: 화면을 GET으로 연다
    response = client.get("/contact-us/")
    # Then: 양식과 입력 항목 5개, 선택지 3개가 나온다
    html = text(response)
    assert response.status_code == 200
    assert 'action="/contact-us/"' in html
    assert set(re.findall(r'name="(subject|your_name|your_email|purpose|body)"', html)) == set(VALID)
    assert re.findall(r'<option value="([^"]+)"', html) == ["Comment", "Question", "Feedback"]
