import re

import pytest

from tests.factories import make_bread_page
from tests.helpers.cases import case
from tests.helpers.html import text
from tests.helpers.pages import delete_row, set_live

BREADS = [
    ("anadama-bread", "Anadama", "United States (New England)", "Yeast bread"),
    ("anpan", "Anpan", "Japan", "Sweet bun"),
    ("arepa", "Arepa", "South America (Northern)", "Cornbread"),
    ("bagel", "Bagel", "Polish/Ashkenazi Jewish", "Yeast bread"),
    ("baguette-french-stick-french-bread", "Baguette", "France", "Yeast bread"),
    ("bammy", "Bammy", "Jamaica", "Flatbread"),
    ("bazin", "Bazin", "Libya", "Unleavened bread"),
    ("black-bread", "Black bread", "Scandinavia", "Rye bread"),
    ("bolani", "Bolani", "Afghanistan", "Flatbread"),
]


@pytest.mark.tid("T-BREAD-001-FUNC-001")
@pytest.mark.parametrize("slug,title,origin,bread_type", BREADS)
def test_bread_detail_shows_origin_and_type(client, slug, title, origin, bread_type):
    # Given: 원산지와 종류가 있는 빵
    # When: 빵 상세 화면을 연다
    html = text(client.get("/breads/" + slug + "/"))
    # Then: 원산지와 종류가 보인다
    assert "<h1>" + title + "</h1>" in html
    assert "<h4>Origin</h4>" in html and "<p>" + origin + "</p>" in html
    assert "<h4>Type</h4>" in html and "<p>" + bread_type + "</p>" in html


@pytest.mark.tid("T-BREAD-001-FUNC-002")
@pytest.mark.parametrize("slug,title,origin,bread_type", BREADS)
def test_bread_index_lists_origin_and_type(client, slug, title, origin, bread_type):
    # Given: 빵 목록 화면
    # When: 목록을 연다
    html = text(client.get("/breads/"))
    # Then: 빵마다 원산지와 종류 줄이 있다
    assert "<span>Origin</span> " + origin in html
    assert "<span>Type</span> " + bread_type in html


# 근거: FEATURE_CHECKLIST 4.4 F-BREAD-001 [코드] 연결이 없으면 해당 항목이 나오지 않는다, 분류 삭제는 연결만 해제(SET_NULL)
META_CASES = [
    case("missing", "no-origin", {"origin": None}, False, True),
    case("missing", "no-type", {"bread_type": None}, True, False),
    case("missing", "no-origin-no-type", {"origin": None, "bread_type": None}, False, False),
]


@pytest.mark.tid("T-BREAD-001-FUNC-003")
@pytest.mark.parametrize("overrides,origin_shown,type_shown", META_CASES)
def test_bread_shows_only_the_links_it_has(client, overrides, origin_shown, type_shown):
    # Given: 원산지나 종류가 연결되지 않은 빵
    page = make_bread_page(**overrides)
    # When: 상세와 목록을 연다
    detail = text(client.get(page.url))
    listing = text(client.get("/breads/"))
    # Then: 연결된 항목만 나온다
    assert ("<h4>Origin</h4>" in detail) == origin_shown
    assert ("<h4>Type</h4>" in detail) == type_shown
    assert "<h2>" + page.title + "</h2>" in listing


@pytest.mark.tid("T-BREAD-001-FUNC-004")
def test_deleted_origin_removes_only_the_origin_line(client):
    # Given: 원산지 분류가 삭제된 상태 (빵은 남는다)
    delete_row("breads.Country", title="Japan")
    # When: 그 원산지를 쓰던 빵 Anpan의 상세를 연다
    html = text(client.get("/breads/anpan/"))
    # Then: 빵은 열리고 Origin만 사라지며 Type은 남는다
    assert "<h1>Anpan</h1>" in html
    assert "<h4>Origin</h4>" not in html
    assert "<p>Sweet bun</p>" in html


# 근거: F-BREAD-002 [확인] 최초 게시일 내림차순 11개 1쪽, 12개 단위 쪽 나누기 (직전/직후는 [코드] 쪽 크기 12)
BREAD_ORDER = ["Bolani", "Black bread", "Bhakri", "Bazin", "Bammy", "Baguette", "Bagel", "Arepa", "Appam", "Anpan", "Anadama"]


def card_titles(html):
    return re.findall(r'<h2>(.*?)</h2>', html)


@pytest.mark.tid("T-BREAD-002-FUNC-001")
def test_bread_list_is_newest_first(client):
    # Given: 최초 게시일이 다른 빵 11개
    # When: 빵 목록을 연다
    titles = card_titles(text(client.get("/breads/")))
    # Then: 최초 게시일 내림차순이다
    assert titles == BREAD_ORDER


PAGING_CASES = [
    case("normal", "eleven", 0, None, "", 11),
    case("below", "twelve", 1, None, "", 12),
    case("above", "thirteen-page-1", 2, None, "", 12),
    case("above", "thirteen-page-2", 2, None, "?page=2", 1),
    case("invalid", "page-not-a-number", 2, None, "?page=abc", 12),
    case("edge", "page-zero-goes-to-last", 2, None, "?page=0", 1),
    case("above", "page-out-of-range-goes-to-last", 2, None, "?page=99", 1),
    case("state", "one-unpublished", 0, "bagel", "", 10),
]


@pytest.mark.tid("T-BREAD-002-FUNC-002")
@pytest.mark.parametrize("extra,unpublish,query,count", PAGING_CASES)
def test_bread_list_paginates_by_twelve(client, extra, unpublish, query, count):
    # Given: 게시된 빵이 11개에 extra개를 더했거나 하나를 비게시한 목록
    for _ in range(extra):
        make_bread_page()
    if unpublish:
        set_live(unpublish, False)
    # When: 쪽 번호를 붙여 빵 목록을 연다
    html = text(client.get("/breads/" + query))
    # Then: 한 쪽에 최대 12개가 나오고, 숫자가 아니면 1쪽, 범위를 벗어나면 마지막 쪽이 나온다
    assert len(card_titles(html)) == count


# 근거: F-BREAD-003 [확인] 기준 데이터에는 재료 연결이 없다, 재료 1개/3개와 소개 누락은 [코드]
def ingredient_items(html):
    block = re.search(r"<h4>Ingredients</h4>\s*<ul>(.*?)</ul>", html, re.S)
    return [" ".join(i.split()) for i in re.findall(r"<li>(.*?)</li>", block.group(1), re.S)] if block else None


DETAIL_CASES = [
    case("normal", "no-ingredients", [], None),
    case("edge", "one-ingredient", ["Flour"], ["Flour"]),
    case("normal", "three-ingredients", ["Salt", "Flour", "Yeast"], ["Flour", "Salt", "Yeast"]),
]


@pytest.mark.tid("T-BREAD-003-FUNC-001")
@pytest.mark.parametrize("ingredients,expected", DETAIL_CASES)
def test_bread_detail_shows_ingredients_only_when_linked(client, ingredients, expected):
    # Given: 재료가 0, 1, 3개 연결된 빵
    page = make_bread_page(ingredients=ingredients)
    # When: 빵 상세를 연다
    html = text(client.get(page.url))
    # Then: 재료가 있을 때만 재료 목록이 나온다 (순서는 정해져 있지 않으므로 이름 집합으로 비교한다)
    shown = ingredient_items(html)
    assert (sorted(shown) if shown else shown) == expected


@pytest.mark.tid("T-BREAD-003-FUNC-002")
@pytest.mark.parametrize("introduction,shown", [
    case("normal", "with-intro", "Tasty", True),
    case("missing", "no-intro", "", False),
])
def test_bread_detail_shows_introduction_only_when_present(client, introduction, shown):
    # Given: 소개가 있거나 없는 빵
    page = make_bread_page(introduction=introduction)
    # When: 빵 상세를 연다
    html = text(client.get(page.url))
    # Then: 소개가 있을 때만 소개 문단이 나온다
    assert ('class="introduction"' in html) == shown


# 근거: F-BREAD-002 [확인] 쪽 이동 영역은 항목 수가 2개 이상이면 쪽이 1개뿐이어도 나온다, 숫자 링크는 `?page=&page=N`
# (의심-2, 결정 D1: 현재 동작 유지)
def pagination(html):
    return re.search(r'<ul class="pagination">(.*?)</ul>', html, re.S)


@pytest.mark.tid("T-BREAD-002-FUNC-003")
def test_pagination_area_shows_even_with_a_single_page(client):
    # Given: 한 쪽에 다 들어가는 빵 11개 (의심-2, D1: 현재 유지)
    # When: 빵 목록을 연다
    block = pagination(text(client.get("/breads/")))
    # Then: 쪽 이동 영역이 나오고 이전과 다음은 비활성이다
    assert block is not None
    assert block.group(1).count("page-item disabled") == 2
    assert "(current)" in block.group(1)


@pytest.mark.tid("T-BREAD-002-FUNC-004")
@pytest.mark.parametrize("query,expected_links", [
    case("normal", "page-1", "", ['href="?page=&amp;page=2"', 'href="?page=2" class="page-link next arrows"']),
    case("normal", "page-2", "?page=2", ['href="?page=1" class="page-link previous arrows"', 'href="?page=&amp;page=1"']),
])
def test_pagination_links_use_current_format(client, query, expected_links):
    # Given: 13개라 두 쪽이 되는 빵 목록 (의심-2, D1: 숫자 링크의 `?page=&page=N` 형식을 유지)
    make_bread_page()
    make_bread_page()
    # When: 쪽을 열어 이동 링크를 본다
    block = pagination(text(client.get("/breads/" + query))).group(1)
    # Then: 현재 형식의 이동 링크가 나온다
    for fragment in expected_links:
        assert fragment in block
