import pytest

from tests.helpers.html import text

ALL_POSTS = [
    "The Great Icelandic Baking Show", "Desserts with Benefits", "Bread and Circuses",
    "The Joy of (Baking) Soda", "The Greatest Thing Since Sliced Bread", "Tracking Wild Yeast",
]


def titles_in_order(html, candidates):
    found = [(html.index("<h2 class=\"blog-list-title\">" + t), t) for t in candidates
             if "<h2 class=\"blog-list-title\">" + t in html]
    return [t for _, t in sorted(found)]


@pytest.mark.tid("T-BLOG-001-FUNC-001")
def test_blog_list_order_is_newest_first(client):
    # Given: 발행일이 다른 글 6개
    # When: 블로그 목록을 연다
    html = text(client.get("/blog/"))
    # Then: 글이 발행일 내림차순으로 나온다
    assert titles_in_order(html, ALL_POSTS) == ALL_POSTS


@pytest.mark.tid("T-BLOG-002-FUNC-001")
# 태그 화면은 정렬 지정이 없어 페이지 트리 순서로 나온다 (레거시 관측값을 그대로 고정)
@pytest.mark.parametrize("tag,expected", [
    ("yeast", ["Tracking Wild Yeast", "Bread and Circuses", "The Joy of (Baking) Soda"]),
    ("fermentation", ["Tracking Wild Yeast", "The Great Icelandic Baking Show"]),
    ("grain", ["The Great Icelandic Baking Show", "The Joy of (Baking) Soda"]),
    ("fire", ["Bread and Circuses"]),
    ("soda", ["The Joy of (Baking) Soda"]),
    ("sandwich", ["The Greatest Thing Since Sliced Bread"]),
    ("baking", ["The Greatest Thing Since Sliced Bread"]),
    ("dessert", ["Desserts with Benefits"]),
])
def test_tag_filters_posts(client, tag, expected):
    # Given: 태그가 붙은 글들
    # When: 태그 주소로 이동한다
    response = client.get("/blog/tags/" + tag + "/")
    # Then: 그 태그의 글만 남는다
    assert response.status_code == 200
    assert titles_in_order(text(response), ALL_POSTS) == expected
