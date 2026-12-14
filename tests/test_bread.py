import pytest

from tests.helpers.html import text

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
