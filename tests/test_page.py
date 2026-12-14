import re

import pytest

from tests.factories import make_view_restriction
from tests.helpers.cases import case
from tests.helpers.html import text
from tests.helpers.pages import set_live

SITE = "http://127.0.0.1:8000"

# 근거: FEATURE_CHECKLIST 4.10 F-PAGE-006 [확인] (슬래시 보정 301, 없는 주소 404)
SLASH_CASES = [
    case("normal", "contact-us", "/contact-us", 301, "/contact-us/"),
    case("normal", "search", "/search", 301, "/search/"),
    case("normal", "tag", "/blog/tags/baking", 301, "/blog/tags/baking/"),
    case("invalid", "unknown", "/nope/", 404, None),
    case("invalid", "case-sensitive", "/Blog/", 404, None),
    case("invalid", "home-slug-in-path", "/home/blog/", 404, None),
]


@pytest.mark.tid("T-PAGE-006-FUNC-001")
@pytest.mark.parametrize("path,status,location", SLASH_CASES)
def test_unknown_paths_404_and_missing_slash_redirects(client, path, status, location):
    # Given: 슬래시가 없거나 존재하지 않는 주소
    # When: 주소를 연다
    response = client.get(path)
    # Then: 상태 코드와 이동 위치가 기대와 같다
    assert response.status_code == status
    if location:
        assert response["Location"] == location


@pytest.mark.tid("T-PAGE-007-FUNC-001")
def test_sitemap_lists_published_pages_with_site_host(client):
    # Given: 게시된 페이지 30건과 사이트 레코드(127.0.0.1:8000) [확인]
    # When: 사이트맵을 연다
    response = client.get("/sitemap.xml")
    # Then: 30건의 주소가 사이트 호스트로 나온다
    urls = re.findall(r"<loc>(.*?)</loc>", text(response))
    assert response.status_code == 200
    assert len(urls) == 30
    assert urls[0] == SITE + "/"
    assert all(u.startswith(SITE + "/") for u in urls)


# 근거: F-PAGE-008 [확인] (글 상세 제목: 사이트명 + 글 제목)
TITLE_CASES = [
    case("normal", "blog-post", "/blog/wild-yeast/", "Tracking Wild Yeast"),
]


@pytest.mark.tid("T-PAGE-008-FUNC-001")
@pytest.mark.parametrize("path,page_title", TITLE_CASES)
def test_tab_title_has_site_name_and_page_title(client, path, page_title):
    # Given: 게시된 페이지
    # When: 화면을 연다
    html = text(client.get(path))
    # Then: 탭 제목에 사이트명과 페이지 제목이 함께 나온다
    title = " ".join(re.search(r"<title>(.*?)</title>", html, re.S).group(1).split())
    assert title == "Wagtail demo bakery " + page_title


# 근거: F-PAGE-005 [확인] (비게시 빵 bagel: 상세 404, 목록/검색 제외), 다시 게시는 [코드]
BAGEL = "/breads/bagel/"
UNPUBLISH_CASES = [
    case("state", "live-detail", "/breads/bagel/", True, 200, None),
    case("state", "unpublished-detail", "/breads/bagel/", False, 404, None),
    case("state", "live-list", "/breads/", True, 200, True),
    case("state", "unpublished-list", "/breads/", False, 200, False),
    case("state", "live-search", "/search/?q=bagel", True, 200, True),
    case("state", "unpublished-search", "/search/?q=bagel", False, 200, False),
]


@pytest.mark.tid("T-PAGE-005-FUNC-001")
@pytest.mark.parametrize("path,live,status,link_shown", UNPUBLISH_CASES)
def test_unpublished_page_disappears_from_paths_lists_and_search(client, path, live, status, link_shown):
    # Given: 게시 상태가 정해진 빵 bagel
    set_live("bagel", live)
    # When: 상세, 목록, 검색 화면을 연다
    response = client.get(path)
    # Then: 비게시면 상세는 404이고 목록과 검색에서 링크가 사라진다
    assert response.status_code == status
    if link_shown is not None:
        assert (('href="' + BAGEL + '"') in text(response)) == link_shown


# 근거: F-PAGE-005 [확인] 로그인 제한 비로그인 302 (로그인 사용자 200은 레거시 관측으로 고정)
RESTRICTION_CASES = [
    case("perm", "anonymous", "client", 302),
    case("perm", "logged-in", "admin_client", 200),
]


@pytest.mark.tid("T-PAGE-005-FUNC-002")
@pytest.mark.parametrize("who,status", RESTRICTION_CASES)
def test_login_restricted_page_redirects_anonymous_to_login(request, who, status):
    # Given: 로그인 제한이 걸린 소개 페이지
    make_view_restriction()
    # When: 비로그인 또는 로그인 사용자가 연다
    response = request.getfixturevalue(who).get("/about/")
    # Then: 비로그인은 로그인 화면으로 이동하고, 로그인 사용자는 열린다
    assert response.status_code == status
    if status == 302:
        assert response["Location"] == "/_util/login/?next=/about/"
