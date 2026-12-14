import pytest

from tests.factories import make_blog_page
from tests.helpers.cases import case
from tests.helpers.html import links, text
from tests.helpers.pages import set_live
from tests.helpers.search import query_model, result_rows


@pytest.mark.tid("T-SEARCH-001-FUNC-001")
@pytest.mark.parametrize("query,kind,url,title", [
    ("yeast", "blog", "/blog/wild-yeast/", "Tracking Wild Yeast"),
    ("sliced", "blog", "/blog/sliced-bread/", "The Greatest Thing Since Sliced Bread"),
    ("anadama", "bread", "/breads/anadama-bread/", "Anadama"),
    ("baguette", "bread", "/breads/baguette-french-stick-french-bread/", "Baguette"),
    ("reykjavik", "location", "/locations/reykjavik/", "Reykjavik"),
    ("selfoss", "location", "/locations/wellington/", "Selfoss"),
])
def test_search_finds_matching_page(client, query, kind, url, title):
    # Given: 글, 빵, 매장 페이지 (kind는 기대 종류)
    # When: 검색어로 검색한다
    response = client.get("/search/", {"q": query})
    # Then: 맞는 페이지로 가는 링크가 결과에 나온다
    assert response.status_code == 200
    assert (url, title) in links(response)


@pytest.mark.tid("T-SEARCH-001-FUNC-002")
def test_search_without_match_says_no_results(client):
    # Given: 어느 페이지에도 없는 검색어
    # When: 검색한다
    html = text(client.get("/search/", {"q": "zzzqqqxxx"}))
    # Then: 결과 없음 문구가 나온다
    assert "No results found" in html


# 근거: FEATURE_CHECKLIST 4.6 F-SEARCH-001 [확인] 대소문자 무시, 여러 유형 혼합, 한 글자, 두 단어는 0건 (의심-7, D1: 현재 유지)
COUNT_CASES = [
    case("normal", "yeast", "yeast", 1, 0, 0),
    case("normal", "uppercase", "YEAST", 1, 0, 0),
    case("normal", "mixed-types", "bread", 4, 2, 0),
    case("edge", "single-letter", "a", 5, 0, 0),
    case("invalid", "two-words-suspect-7", "yeast bread", 0, 0, 0),
]


@pytest.mark.tid("T-SEARCH-001-FUNC-003")
@pytest.mark.parametrize("query,blogs,breads,locations", COUNT_CASES)
def test_search_counts_results_by_page_type(client, query, blogs, breads, locations):
    # Given: 글, 빵, 매장 페이지
    # When: 검색한다
    rows = result_rows(text(client.get("/search/", {"q": query})))
    # Then: 유형별 결과 개수가 기대와 같다
    kinds = [k for k, _ in rows]
    assert (kinds.count("Blog post:"), kinds.count("Bread"), kinds.count("Location:")) == (blogs, breads, locations)


# 근거: F-SEARCH-002 [확인] 빈 검색 안내, 결과 없음, 특수문자 안전, 공백만 입력하면 500 (의심-8, D1: 현재 유지),
# `query` 파라미터는 검색어로 인식되지 않음 (의심-9, D1: 현재 유지)
EMPTY = "You didn\u2019t search for anything!"
EMPTY_CASES = [
    case("missing", "no-param", "/search/", 200, EMPTY),
    case("missing", "empty-value", "/search/?q=", 200, EMPTY),
    case("normal", "no-match", "/search/?q=zzzqqqxxx", 200, "No results found"),
    case("invalid", "percent-sign", "/search/?q=%25", 200, "No results found"),
    case("invalid", "script-tag", "/search/?q=%3Cscript%3E", 200, "No results found"),
    case("invalid", "whitespace-only-suspect-8", "/search/?q=%20%20", 500, None),
    case("invalid", "wrong-param-name-suspect-9", "/search/?query=yeast", 200, EMPTY),
]


@pytest.mark.tid("T-SEARCH-002-FUNC-001")
@pytest.mark.parametrize("path,status,phrase", EMPTY_CASES)
def test_search_guides_empty_and_no_result_queries(client, path, status, phrase):
    # Given: 검색어가 없거나, 공백이거나, 결과가 없는 검색
    client.raise_request_exception = False
    # When: 검색한다
    response = client.get(path)
    # Then: 상태 코드와 안내 문구가 현재 동작과 같다
    assert response.status_code == status
    if phrase:
        assert phrase in text(response)


# 근거: F-SEARCH-003 쪽 크기 10 [코드], 숫자가 아닌 쪽은 1쪽, 범위 초과는 마지막 쪽 [코드], page=99는 200 [확인]
PAGING_CASES = [
    case("below", "nine", 9, "", 9),
    case("edge", "ten", 10, "", 10),
    case("above", "eleven-page-1", 11, "", 10),
    case("above", "eleven-page-2", 11, "&page=2", 1),
    case("invalid", "page-not-a-number", 11, "&page=abc", 10),
    case("above", "page-out-of-range-goes-to-last", 11, "&page=99", 1),
]


@pytest.mark.tid("T-SEARCH-003-FUNC-001")
@pytest.mark.parametrize("posts,query,count", PAGING_CASES)
def test_search_results_are_paged_by_ten(client, posts, query, count):
    # Given: 같은 단어가 제목에 든 글 여러 개 (기준 데이터에는 이 단어가 없다)
    for i in range(posts):
        make_blog_page(title="Zebra stripes %d" % i)
    # When: 쪽 번호를 붙여 검색한다
    html = text(client.get("/search/?q=zebra" + query))
    # Then: 한 쪽에 최대 10개가 나온다
    assert len(result_rows(html)) == count


# 근거: F-SEARCH-004 [확인] 종류 표시(글 Blog post:, 매장 Location:, 빵 Bread), 소개 페이지 등은 검색 제외, 비게시 제외
KIND_CASES = [
    case("normal", "blog", "wild", None, ("Blog post:", "Tracking Wild Yeast")),
    case("normal", "bread", "bagel", None, ("Bread", "Bagel")),
    case("normal", "location", "reykjavik", None, ("Location:", "Reykjavik")),
]


@pytest.mark.tid("T-SEARCH-004-FUNC-001")
@pytest.mark.parametrize("query,unpublish,expected", KIND_CASES)
def test_search_labels_each_result_with_its_page_type(client, query, unpublish, expected):
    # Given: 글, 빵, 매장 페이지
    # When: 유형별 대표 단어로 검색한다
    rows = result_rows(text(client.get("/search/", {"q": query})))
    # Then: 종류 표시와 제목이 함께 나온다
    assert expected in rows


@pytest.mark.tid("T-SEARCH-004-FUNC-002")
@pytest.mark.parametrize("query,unpublish", [
    case("invalid", "excluded-type-contact", "contact", None),
    case("state", "unpublished-bread", "bagel", "bagel"),
])
def test_search_excludes_other_page_types_and_unpublished_pages(client, query, unpublish):
    # Given: 검색 대상이 아닌 유형이거나 비게시로 만든 페이지
    if unpublish:
        set_live(unpublish, False)
    # When: 검색한다
    rows = result_rows(text(client.get("/search/", {"q": query})))
    # Then: 결과가 나오지 않는다
    assert rows == []


# 근거: F-SEARCH-005 [코드] 검색어마다 기록과 조회 횟수, 빈 검색은 기록 없음 (대소문자 합침은 레거시 관측)
RECORD_CASES = [
    case("normal", "once", ["zebra"], "zebra", 1, 1),
    case("edge", "twice", ["zebra", "zebra"], "zebra", 1, 2),
    case("missing", "empty-search", [""], None, 0, None),
    case("edge", "case-only-difference", ["zebra", "ZEBRA"], "zebra", 1, 2),
]


@pytest.mark.tid("T-SEARCH-005-FUNC-001")
@pytest.mark.parametrize("queries,recorded,records,hits", RECORD_CASES)
def test_search_records_query_hits(client, queries, recorded, records, hits):
    # Given: 기록이 없는 검색어 (기준 데이터의 기록은 별개다)
    before = query_model().objects.count()
    # When: 검색한다
    for q in queries:
        client.get("/search/", {"q": q})
    # Then: 검색어 기록이 생기고 조회 횟수가 쌓이며, 빈 검색은 기록하지 않는다
    assert query_model().objects.count() - before == records
    if recorded:
        assert query_model().objects.get(query_string=recorded).hits == hits
