import html as htmllib
import re

import pytest

from tests.factories import make_blog_page
from tests.helpers.cases import case
from tests.helpers.html import text
from tests.helpers.pages import get_people, keep_live_children, set_live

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


# 근거: FEATURE_CHECKLIST 4.3 F-BLOG-003 [확인] 없는 태그는 안내와 함께 목록으로, 태그 생략은 안내 없이 목록으로
TAG_REDIRECT_CASES = [
    case("invalid", "unknown-tag", "/blog/tags/nonexistent/", True),
    case("missing", "no-tag", "/blog/tags/", False),
]


@pytest.mark.tid("T-BLOG-003-FUNC-001")
@pytest.mark.parametrize("path,notice", TAG_REDIRECT_CASES)
def test_unknown_or_missing_tag_redirects_to_list(client, path, notice):
    # Given: 없는 태그 또는 태그 없는 주소
    # When: 연다
    response = client.get(path)
    # Then: 목록으로 이동하고, 없는 태그일 때만 안내가 따라온다
    assert response.status_code == 302
    assert response["Location"] == "/blog/"
    followed = text(client.get(path, follow=True))
    assert ("There are no blog posts tagged with" in followed) == notice


# 근거: F-BLOG-004 [확인] 글에 쓰인 태그 8개가 이름순, 나머지는 [코드]
TAGS_IN_USE = ["baking", "dessert", "fermentation", "fire", "grain", "sandwich", "soda", "yeast"]


def listed_tags(html):
    block = re.search(r'<ul class="blog-tags tags list-inline">(.*?)</ul>', html, re.S)
    return re.findall(r'<a href="/blog/tags/([^"]+)">', block.group(1)) if block else []


TAG_LIST_CASES = [
    case("normal", "baseline", [], None, TAGS_IN_USE),
    case("state", "new-tag-on-new-post", [["aaa"]], None, ["aaa"] + TAGS_IN_USE),
    case("state", "only-post-unpublished", [], "joy-baking-soda",
         [t for t in TAGS_IN_USE if t != "soda"]),
    case("missing", "no-tags-at-all", None, None, []),
]


@pytest.mark.tid("T-BLOG-004-FUNC-001")
@pytest.mark.parametrize("new_posts,unpublish,expected", TAG_LIST_CASES)
def test_blog_list_shows_used_tags_once_in_name_order(client, new_posts, unpublish, expected):
    # Given: 태그가 붙은 글들 (새 글 추가, 비게시, 모든 글 비게시)
    for tags in new_posts or []:
        make_blog_page(tags=tags)
    if new_posts is None:
        keep_live_children("blog", 0)
    if unpublish:
        set_live(unpublish, False)
    # When: 블로그 목록을 연다
    html = text(client.get("/blog/"))
    # Then: 쓰인 태그가 중복 없이 이름순으로 한 번씩 나온다
    assert listed_tags(html) == expected


# 근거: F-BLOG-005 [확인] 기준 글에 저자, 발행일, 태그 영역, 나머지 누락 행은 [코드] 분기
DETAIL_CASES = [
    case("normal", "baseline", "/blog/wild-yeast/", {}, {"blog-avatars", "blog-byline", "Tagged with"}),
    case("missing", "no-date", None, {"date_published": None, "tags": ["x"]}, {"blog-avatars", "Tagged with"}),
    case("missing", "no-authors", None, {"authors": None, "tags": ["x"]}, {"blog-byline", "Tagged with"}),
    case("missing", "no-tags", None, {}, {"blog-avatars", "blog-byline"}),
]
DETAIL_AREAS = {"blog-avatars", "blog-byline", "Tagged with"}


@pytest.mark.tid("T-BLOG-005-FUNC-001")
@pytest.mark.parametrize("path,overrides,present", DETAIL_CASES)
def test_blog_detail_shows_author_date_and_tags_when_present(client, path, overrides, present):
    # Given: 모든 영역이 있는 글, 또는 한 영역이 빠진 새 글
    path = path or make_blog_page(**overrides).url
    # When: 글 상세를 연다
    html = text(client.get(path))
    # Then: 값이 있는 영역만 나온다
    assert {a for a in DETAIL_AREAS if a in html} == present


@pytest.mark.tid("T-BLOG-005-FUNC-002")
@pytest.mark.parametrize("subtitle,shown", [
    case("normal", "with-subtitle", "Sub title", True),
    case("missing", "no-subtitle", "", False),
])
def test_blog_detail_shows_subtitle_only_when_present(client, subtitle, shown):
    # Given: 소제목이 있거나 없는 글
    page = make_blog_page(subtitle=subtitle)
    # When: 글 상세를 연다
    html = text(client.get(page.url))
    # Then: 소제목이 있을 때만 소제목 줄이 나온다
    assert ('<p class="stand-first">' in html) == shown


# 근거: F-BLOG-006 [확인] 카드 문구 형식(Lightnin' Hopkins), 소개 15단어 제한과 빈 상태는 [코드]
def intro(words):
    return " ".join("w%d" % i for i in range(1, words + 1))


def card(html, title):
    return re.search(r'blog-list-title">' + re.escape(title) + r"</h2>\s*<p>(.*?)</p>", html, re.S).group(1)


INTRO_CASES = [
    case("below", "14-words", 14, False),
    case("edge", "15-words", 15, False),
    case("above", "16-words", 16, True),
]


@pytest.mark.tid("T-BLOG-006-FUNC-001")
@pytest.mark.parametrize("words,truncated", INTRO_CASES)
def test_blog_card_truncates_introduction_after_15_words(client, words, truncated):
    # Given: 소개 글자 수가 한계 근처인 글
    page = make_blog_page(introduction=intro(words))
    # When: 블로그 목록을 연다
    text_ = htmllib.unescape(card(text(client.get("/blog/")), page.title))
    # Then: 15단어를 넘을 때만 15단어에서 잘리고 말줄임이 붙는다
    assert ("w15" in text_) == (words >= 15)
    assert ("w16" in text_) is False
    assert text_.endswith("\u2026") == truncated


@pytest.mark.tid("T-BLOG-006-FUNC-002")
def test_blog_card_shows_date_and_comma_separated_authors(client):
    # Given: 저자 2명과 발행일이 있는 최신 글
    first, second = get_people(2)
    make_blog_page(authors=[first, second])
    # When: 블로그 목록을 연다
    html = htmllib.unescape(text(client.get("/blog/")))
    # Then: 발행일과 저자가 "A, B" 형식으로 나온다
    footer = " ".join(re.search(r'<div class="small footer">(.*?)</div>', html, re.S).group(1).split())
    assert footer == "Jan. 1, 2020 by %s %s, %s %s" % (first.first_name, first.last_name, second.first_name, second.last_name)


@pytest.mark.tid("T-BLOG-006-FUNC-003")
@pytest.mark.parametrize("keep,expected_text,expected_cards", [
    case("normal", "baseline", 6, "Lightnin", 6),
    case("state", "no-posts", 0, "Oh, snap", 0),
])
def test_blog_list_shows_cards_or_empty_notice(client, keep, expected_text, expected_cards):
    # Given: 게시된 글이 있거나 하나도 없는 블로그 목록
    keep_live_children("blog", keep)
    # When: 블로그 목록을 연다
    html = htmllib.unescape(text(client.get("/blog/")))
    # Then: 카드가 나오거나 빈 상태 안내가 나온다
    assert expected_text in html
    assert html.count("blog-list-item") == expected_cards
