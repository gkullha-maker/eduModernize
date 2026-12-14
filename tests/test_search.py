import pytest

from tests.helpers.html import links, text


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
