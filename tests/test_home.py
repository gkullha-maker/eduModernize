import re

import pytest

from tests.helpers.cases import case
from tests.helpers.html import links, text
from tests.helpers.pages import keep_live_children, set_live, update_page

HERO_TEXT = "A sample site designed to demonstrate the capabilities of the Wagtail Content Management System."


# 근거: FEATURE_CHECKLIST 4.2 F-HOME-001 [확인] 기준선, 링크 대상 없음은 [코드] 분기
HERO_CASES = [
    case("normal", "cta-link", {}, True),
    case("missing", "cta-link-target", {"hero_cta_link": None}, False),
]


@pytest.mark.tid("T-HOME-001-FUNC-001")
@pytest.mark.parametrize("fields,linked", HERO_CASES)
def test_home_hero_shows_title_text_and_call_to_action(client, fields, linked):
    # Given: 행동 유도 링크가 있거나 비어 있는 홈
    update_page("home", **fields)
    # When: 홈을 연다
    html = text(client.get("/"))
    # Then: 제목, 소개 문구, 행동 유도 문구가 나오고 링크는 대상이 있을 때만 걸린다
    assert "<h1>Welcome to the Wagtail Bakery!</h1>" in html
    assert '<p class="lead">' + HERO_TEXT + "</p>" in html
    assert "Learn more about Wagtail" in html
    assert ("/about/", "Learn more about Wagtail") in links(client.get("/")) if linked else "hero-cta-link" not in html


# 근거: F-HOME-002 [확인] 기준선, 세 값을 모두 비우면 영역이 없다 [코드]
PROMO_CASES = [
    case("normal", "baseline", {}, True),
    case("missing", "all-empty", {"promo_image": None, "promo_title": "", "promo_text": ""}, False),
]


@pytest.mark.tid("T-HOME-002-FUNC-001")
@pytest.mark.parametrize("fields,shown", PROMO_CASES)
def test_home_promo_area_shows_only_with_values(client, fields, shown):
    # Given: 홍보 값이 있거나 모두 빈 홈
    update_page("home", **fields)
    # When: 홈을 연다
    html = text(client.get("/"))
    # Then: 값이 하나라도 있을 때만 홍보 영역이 나온다
    assert ('class="promo-text"' in html) == shown


# 근거: F-HOME-003 [확인] 4/3개 (섹션 1은 최대 4개), 직전/경계/직후는 [코드] 제한 4
SECTION_1 = ["Anadama", "Anpan", "Appam", "Arepa"]
FEATURED_CASES = [
    case("normal", "baseline", 11, SECTION_1),
    case("below", "three-children", 3, SECTION_1[:3]),
    case("edge", "four-children", 4, SECTION_1),
    case("above", "five-children", 5, SECTION_1),
]


def section_titles(html, start, end):
    part = html[html.index(start):html.index(end)]
    return re.findall(r'<h3><a href="[^"]*">(.*?)</a></h3>', part)


@pytest.mark.tid("T-HOME-003-FUNC-001")
@pytest.mark.parametrize("children,expected", FEATURED_CASES)
def test_home_featured_section_1_shows_at_most_four_published_children(client, children, expected):
    # Given: 게시된 자식 수를 맞춘 빵 목록
    keep_live_children("breads", children)
    # When: 홈을 연다
    html = text(client.get("/"))
    # Then: 앞에서부터 최대 4개만 나온다
    assert section_titles(html, "feature-1", "streamfield") == expected


@pytest.mark.tid("T-HOME-003-FUNC-002")
def test_home_featured_sections_show_titles_and_children(client):
    # Given: 추천 섹션 1~3이 빵, 매장, 블로그 목록을 가리키는 기준 데이터
    # When: 홈을 연다
    html = text(client.get("/"))
    # Then: 섹션 제목과 섹션 2의 항목(최대 3개)이 나온다
    for title in ("Breads", "Locations", "Blog"):
        assert "<h2>" + title + "</h2>" in html
    assert section_titles(html, "feature-2-row", "feature-3") == ["Hof", "Reykjavik", "Vik"]


# 근거: F-HOME-003 [코드] 섹션 미지정은 영역 없음, 자식 비게시는 제외
SECTION_STATE_CASES = [
    case("missing", "section-2-unset", {"featured_section_2": None}, None),
    case("state", "child-unpublished", {}, "anadama-bread"),
]


@pytest.mark.tid("T-HOME-003-FUNC-003")
@pytest.mark.parametrize("fields,unpublished", SECTION_STATE_CASES)
def test_home_featured_sections_handle_missing_section_and_unpublished_child(client, fields, unpublished):
    # Given: 섹션 2가 비었거나 섹션 1의 자식 하나가 비게시인 홈
    update_page("home", **fields)
    if unpublished:
        set_live(unpublished, False)
    # When: 홈을 연다
    html = text(client.get("/"))
    # Then: 섹션 2 영역이 없거나, 비게시 항목이 빠진 채 4개가 채워진다
    if not unpublished:
        assert "feature-2-row" not in html
    else:
        titles = section_titles(html, "feature-1", "streamfield")
        assert "Anadama" not in titles and len(titles) == 4


# 근거: F-HOME-004 [코드] 본문이 있을 때만 영역, [확인] 기준 데이터에 본문 있음
BODY_CASES = [
    case("normal", "baseline", {}, True),
    case("missing", "empty-body", {"body": "[]"}, False),
]


@pytest.mark.tid("T-HOME-004-FUNC-001")
@pytest.mark.parametrize("fields,shown", BODY_CASES)
def test_home_body_area_shows_only_with_content(client, fields, shown):
    # Given: 본문이 있거나 빈 홈
    update_page("home", **fields)
    # When: 홈을 연다
    html = text(client.get("/"))
    # Then: 본문이 있을 때만 본문 영역이 나온다
    assert ('class="container-fluid streamfield"' in html) == shown
