import pytest

from tests.helpers.html import links, text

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
