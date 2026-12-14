import re

import pytest

from tests.helpers.cases import case
from tests.helpers.html import links, text
from tests.helpers.pages import update_page

MENU = [("Breads", "/breads/"), ("Blog", "/blog/"), ("Locations", "/locations/"),
        ("Contact Us", "/contact-us/"), ("Gallery", "/gallery/"), ("About", "/about/")]
SCREENS = ["/", "/breads/", "/blog/", "/locations/", "/contact-us/", "/gallery/", "/about/"]


@pytest.mark.tid("T-MENU-001-FUNC-001")
@pytest.mark.parametrize("screen", SCREENS)
def test_every_screen_has_home_and_menu_links(client, screen):
    # Given: 임의의 화면
    # When: 화면을 연다
    response = client.get(screen)
    # Then: 홈 링크와 모든 메뉴 항목 링크가 있다
    assert response.status_code == 200
    found = links(response)
    assert ("/", "The Wagtail Bakery") in found
    for label, url in MENU:
        assert (url, label) in found


@pytest.mark.tid("T-MENU-001-FUNC-002")
@pytest.mark.parametrize("label,url", MENU)
def test_menu_item_leads_to_screen(client, label, url):
    # Given: 홈 화면의 메뉴 항목
    # When: 항목의 주소로 이동한다
    response = client.get(url)
    # Then: 화면이 열린다
    assert response.status_code == 200


@pytest.mark.tid("T-MENU-002-FUNC-001")
@pytest.mark.parametrize("screen", ["/", "/blog/"])
def test_narrow_screen_toggle_button_controls_menu(client, screen):
    # Given: 임의의 화면 (HTML 구조만 검증, 실제 열림 동작은 범위 밖)
    # When: 화면을 연다
    html = text(client.get(screen))
    # Then: 토글 버튼이 접힌 메뉴(main-navigation)를 가리킨다
    assert 'class="navbar-toggle collapsed"' in html
    assert 'data-target="#main-navigation"' in html
    assert 'id="main-navigation"' in html
    assert 'class="collapse navbar-collapse"' in html


# 근거: FEATURE_CHECKLIST 4.1 F-MENU-003 [확인] 트리 순서, 메뉴 표시와 게시 조건 [코드], 하위 메뉴 [확인]
MENU_ORDER = ["breads", "locations", "blog", "gallery", "contactus", "about"]
MENU_ITEM_CASES = [
    case("normal", "baseline", None, {}, MENU_ORDER, []),
    case("state", "hidden-from-menu", "about", {"show_in_menus": False},
         [n for n in MENU_ORDER if n != "about"], []),
    case("state", "unpublished", "gallery", {"live": False},
         [n for n in MENU_ORDER if n != "gallery"], []),
    case("state", "child-in-menu", "bagel", {"show_in_menus": True}, MENU_ORDER, ["breads"]),
]


@pytest.mark.tid("T-MENU-003-FUNC-001")
@pytest.mark.parametrize("slug,fields,names,submenus", MENU_ITEM_CASES)
def test_menu_shows_only_published_menu_pages_in_tree_order(client, slug, fields, names, submenus):
    # Given: 메뉴 표시나 게시 상태가 바뀐 페이지
    if slug:
        update_page(slug, **fields)
    # When: 홈을 연다
    html = text(client.get("/"))
    # Then: 메뉴 항목이 조건에 맞게 트리 순서로 나오고, 하위 메뉴는 자식이 있을 때만 생긴다
    items = re.findall(r'<li class="presentation ([^"]+)">', html)
    assert [i.split()[0] for i in items] == names
    assert [i.split()[0] for i in items if "has-submenu" in i.split()] == submenus
    if slug == "bagel":
        assert ("/breads/bagel/", "Bagel") in links(client.get("/"))


# 근거: F-MENU-004 [확인] 강조는 접두사 일치, 빵 부스러기는 깊이 3부터 (홈은 없음)
CRUMB_CASES = [
    case("normal", "blog-index", "/blog/", ["blog"], ["Home", "Blog"]),
    case("normal", "blog-post", "/blog/wild-yeast/", ["blog"], ["Home", "Blog", "Tracking Wild Yeast"]),
    case("edge", "home", "/", [], []),
    case("above", "about", "/about/", ["about"], ["Home", "About"]),
]


@pytest.mark.tid("T-MENU-004-FUNC-001")
@pytest.mark.parametrize("path,active,crumbs", CRUMB_CASES)
def test_menu_highlights_current_section_and_shows_breadcrumbs(client, path, active, crumbs):
    # Given: 깊이가 다른 화면
    # When: 화면을 연다
    html = text(client.get(path))
    # Then: 현재 최상위 메뉴가 강조되고 빵 부스러기가 깊이에 맞게 나온다
    assert re.findall(r'<li class="presentation (\S+) active', html) == active
    ol = re.search(r'<ol class="breadcrumb">(.*?)</ol>', html, re.S)
    found = [" ".join(re.sub(r"<[^>]+>", " ", i).split()) for i in re.findall(r"<li[^>]*>(.*?)</li>", ol.group(1), re.S)] if ol else []
    assert found == crumbs
