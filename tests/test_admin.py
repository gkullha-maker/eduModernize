import re

import pytest

from tests.factories import make_redirect, make_user
from tests.helpers.cases import case
from tests.helpers.html import text

# 근거: FEATURE_CHECKLIST 4.11 F-ADMIN-001 [확인] 비로그인 302, 로그인 화면 200, 슈퍼유저 대시보드
LOGIN_CASES = [
    case("perm", "anonymous-admin", "client", "/admin/", 302, "/admin/login/?next=/admin/", None),
    case("perm", "anonymous-django-admin", "client", "/django-admin/", 302,
         "/django-admin/login/?next=/django-admin/", None),
    case("normal", "login-screen", "client", "/admin/login/", 200, None, None),
    case("perm", "superuser-dashboard", "admin_client", "/admin/", 200, None, "Dashboard"),
]


@pytest.mark.tid("T-ADMIN-001-FUNC-001")
@pytest.mark.parametrize("who,path,status,location,phrase", LOGIN_CASES)
def test_admin_requires_login(request, who, path, status, location, phrase):
    # Given: 비로그인 또는 슈퍼유저
    client = request.getfixturevalue(who)
    # When: 관리자 주소를 연다
    response = client.get(path)
    # Then: 비로그인은 로그인 화면으로 이동하고 슈퍼유저는 대시보드가 열린다
    assert response.status_code == status
    if location:
        assert response["Location"] == location
    if phrase:
        assert phrase in text(response)


# 근거: F-ADMIN-002 [확인] 탐색, 편집, 검색 화면 (홈 3 빵 목록, 62 글, 69 문의)
PAGE_SCREEN_CASES = [
    case("normal", "explorer-root", "/admin/pages/"),
    case("normal", "explorer-bread-index", "/admin/pages/3/"),
    case("normal", "explorer-blog-post", "/admin/pages/62/"),
    case("normal", "edit-bread-index", "/admin/pages/3/edit/"),
    case("normal", "edit-blog-post", "/admin/pages/62/edit/"),
    case("normal", "edit-form-page", "/admin/pages/69/edit/"),
    case("normal", "search", "/admin/pages/search/?q=bread"),
]

# F-ADMIN-004 [확인] 문의 제출 내역, F-ADMIN-005 [확인] 미디어, F-ADMIN-007 [확인] 운영 설정
SCREEN_CASES = [
    case("normal", "forms", "/admin/forms/"),
    case("normal", "form-submissions", "/admin/forms/submissions/69/"),
    case("normal", "images", "/admin/images/"),
    case("normal", "documents", "/admin/documents/"),
    case("normal", "collections", "/admin/collections/"),
    case("normal", "redirects", "/admin/redirects/"),
    case("normal", "users", "/admin/users/"),
    case("normal", "groups", "/admin/groups/"),
    case("normal", "workflows", "/admin/workflows/list/"),
]


@pytest.mark.tid("T-ADMIN-002-FUNC-001")
@pytest.mark.parametrize("path", PAGE_SCREEN_CASES)
def test_editor_opens_page_tree_and_edit_screens(admin_client, path):
    # Given: 슈퍼유저로 로그인
    # When: 페이지 탐색, 편집, 검색 화면을 연다
    response = admin_client.get(path)
    # Then: 화면이 열린다
    assert response.status_code == 200


@pytest.mark.tid("T-ADMIN-007-FUNC-001")
@pytest.mark.parametrize("path", SCREEN_CASES)
def test_editor_opens_forms_media_and_site_settings_screens(admin_client, path):
    # Given: 슈퍼유저로 로그인
    # When: 문의 제출 내역, 미디어, 운영 설정 화면을 연다
    response = admin_client.get(path)
    # Then: 화면이 열린다
    assert response.status_code == 200


# 근거: F-ADMIN-003 [확인] 분류와 기타 메뉴. 주소가 아니라 메뉴 이름으로 찾는다 (D7: 주소 변경 허용)
MENU_LABELS = [
    case("normal", "ingredients", "Bread Ingredients"),
    case("normal", "types", "Bread Types"),
    case("normal", "countries", "Countries Of Origin"),
    case("normal", "people", "People"),
    case("normal", "footer", "Footer Text"),
]


@pytest.mark.tid("T-ADMIN-003-FUNC-001")
@pytest.mark.parametrize("label", MENU_LABELS)
def test_editor_opens_category_screens_from_admin_menu(admin_client, label):
    # Given: 슈퍼유저로 로그인한 관리자 메뉴
    menu = text(admin_client.get("/admin/"))
    # When: 메뉴 항목의 링크를 연다
    url = re.search(r'"label": "%s"[^{}]*?"url": "([^"]+)"' % label, menu).group(1)
    response = admin_client.get(url)
    # Then: 화면이 열린다
    assert response.status_code == 200


# 근거: F-ADMIN-006 [확인] 허용 자식 유형 (빵 목록 3은 빵만, 글 62는 자식 없음), 나머지는 레거시 관측
SUBPAGE_CASES = [
    case("normal", "single-type-bread", "/admin/pages/3/add_subpage/", "/admin/pages/add/breads/breadpage/3/"),
    case("normal", "single-type-blog", "/admin/pages/61/add_subpage/", "/admin/pages/add/blog/blogpage/61/"),
    case("invalid", "no-children-post", "/admin/pages/62/add_subpage/", "/admin/"),
    case("invalid", "no-children-gallery", "/admin/pages/70/add_subpage/", "/admin/"),
]


@pytest.mark.tid("T-ADMIN-006-FUNC-001")
@pytest.mark.parametrize("path,location", SUBPAGE_CASES)
def test_add_subpage_follows_allowed_child_types(admin_client, path, location):
    # Given: 허용 자식 유형이 정해진 부모 페이지
    # When: 하위 페이지 추가를 누른다
    response = admin_client.get(path)
    # Then: 유형이 하나면 만들기 화면으로, 없으면 관리자 홈으로 이동한다
    assert response.status_code == 302
    assert response["Location"] == location


# 근거: FEATURE_CHECKLIST F-ADMIN-001 그룹 권한 사용자 (Editors: 관리자 접근, 페이지와 이미지, 사용자/그룹 메뉴는 제한), 레거시 관측
EDITOR_CASES = [
    case("perm", "editor-dashboard", "/admin/", 200, None),
    case("perm", "editor-pages", "/admin/pages/", 200, None),
    case("perm", "editor-images", "/admin/images/", 200, None),
    case("perm", "editor-users-blocked", "/admin/users/", 302, "/admin/"),
    case("perm", "editor-groups-blocked", "/admin/groups/", 302, "/admin/"),
]


@pytest.mark.tid("T-ADMIN-001-FUNC-002")
@pytest.mark.parametrize("path,status,location", EDITOR_CASES)
def test_group_user_opens_only_permitted_admin_screens(client, path, status, location):
    # Given: Editors 그룹 사용자로 로그인
    client.force_login(make_user(groups=["Editors"]))
    # When: 관리자 화면을 연다
    response = client.get(path)
    # Then: 허용된 화면은 열리고 제한된 화면은 관리자 홈으로 돌려보낸다
    assert response.status_code == status
    if location:
        assert response["Location"] == location


@pytest.mark.tid("T-ADMIN-001-FUNC-003")
def test_wrong_password_shows_login_screen_again(client):
    # Given: 틀린 비밀번호
    # When: 로그인을 시도한다
    response = client.post("/admin/login/", {"username": "admin", "password": "wrong"})
    # Then: 로그인 화면이 다시 나오고 불일치 안내가 보인다
    assert response.status_code == 200
    assert "Your username and password didn't match" in text(response)


# 근거: F-ADMIN-007 리디렉트 등록 후 옛 주소는 새 주소로 이동 (레거시 관측)
@pytest.mark.tid("T-ADMIN-007-FUNC-002")
def test_registered_redirect_moves_old_address_to_page(client):
    # Given: 옛 주소 /old/ 를 소개 페이지로 보내는 리디렉트
    make_redirect(old_path="/old/", to="about")
    # When: 옛 주소를 연다
    response = client.get("/old/")
    # Then: 소개 페이지로 영구 이동한다
    assert response.status_code == 301
    assert response["Location"].endswith("/about/")
