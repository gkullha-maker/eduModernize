import pytest

from tests.factories import make_document
from tests.helpers.cases import case
from tests.helpers.golden import assert_matches_golden
from tests.helpers.pages import set_live


@pytest.mark.tid("T-API-001-REG-001")
@pytest.mark.parametrize("name,path", [
    ("api_pages.json", "/api/v2/pages/"),
    ("api_pages_offset20.json", "/api/v2/pages/?offset=20"),
    ("api_pages_detail_blog.json", "/api/v2/pages/62/"),
    ("api_pages_filtered.json", "/api/v2/pages/?type=blog.BlogPage&order=title"),
])
def test_pages_api_response_is_unchanged(client, name, path):
    # Given: 레거시에서 저장해 둔 응답 (항목 이름과 값)
    # When: 페이지 API를 호출한다
    response = client.get(path)
    # Then: 응답이 저장본과 같다
    assert response.status_code == 200
    assert_matches_golden(name, response.json())


# 근거: FEATURE_CHECKLIST 4.8 F-API-002 [확인] 조건 호출 (query, total_count, 항목 수, 앞쪽 id)
PAGE_QUERY_CASES = [
    case("normal", "type-filter", "?type=base.FormPage", 1, 1, [69]),
    case("normal", "slug-filter", "?slug=bagel", 1, 1, [39]),
    case("normal", "child-of-limit", "?child_of=3&limit=2", 11, 2, []),
    case("normal", "search", "?search=yeast", 1, 1, [62]),
    case("normal", "order-title", "?order=title&limit=3", 30, 3, [76]),
    case("edge", "limit-20", "?limit=20", 30, 20, []),
]


@pytest.mark.tid("T-API-002-FUNC-001")
@pytest.mark.parametrize("query,total,count,leading_ids", PAGE_QUERY_CASES)
def test_pages_api_filters_sorts_and_searches(client, query, total, count, leading_ids):
    # Given: 게시된 페이지 30건
    # When: 조건을 붙여 호출한다
    response = client.get("/api/v2/pages/" + query)
    # Then: 건수와 앞쪽 항목이 기대와 같다
    body = response.json()
    assert response.status_code == 200
    assert body["meta"]["total_count"] == total
    assert len(body["items"]) == count
    assert [i["id"] for i in body["items"]][:len(leading_ids)] == leading_ids


# 근거: F-API-002 [확인] 오류 응답, 경로로 찾기는 상세 주소로 이동
PAGE_ERROR_CASES = [
    case("above", "limit-21", "/api/v2/pages/?limit=21", 400, "limit cannot be higher than 20"),
    case("invalid", "unknown-id", "/api/v2/pages/999999/", 404, None),
    case("invalid", "unknown-param", "/api/v2/pages/?foo=1", 400,
         "query parameter is not an operation or a recognised field: foo"),
    case("invalid", "unknown-field", "/api/v2/pages/?fields=origin,bread_type", 400, "unknown fields"),
    case("invalid", "unknown-locale", "/api/v2/pages/?locale=de", 404, "No Locale matches the given query."),
    case("normal", "find-by-path", "/api/v2/pages/find/?html_path=/blog/", 302, "/api/v2/pages/61/"),
]


@pytest.mark.tid("T-API-002-FUNC-002")
@pytest.mark.parametrize("path,status,expected", PAGE_ERROR_CASES)
def test_pages_api_error_and_redirect_responses(client, path, status, expected):
    # Given: 잘못된 조건 또는 경로로 찾기 요청
    # When: 호출한다
    response = client.get(path)
    # Then: 상태 코드와 안내(또는 이동 위치)가 기대와 같다
    assert response.status_code == status
    if expected:
        assert expected in (response["Location"] if status == 302 else response.content.decode())


# 근거: F-API-003 [확인] 이미지 37건, F-API-004 [확인] 문서 0건 (나머지 행은 레거시 관측)
@pytest.mark.tid("T-API-003-FUNC-001")
def test_images_api_lists_images_with_fixed_item_names(client):
    # Given: 이미지 37건
    # When: 이미지 API를 호출한다
    response = client.get("/api/v2/images/?limit=2")
    # Then: 총 37건 중 2건이 나오고 항목 이름이 고정이다
    body = response.json()
    assert response.status_code == 200
    assert body["meta"]["total_count"] == 37
    assert len(body["items"]) == 2
    assert set(body["items"][0]) == {"id", "meta", "title"}
    assert body["items"][0]["meta"]["type"] == "wagtailimages.Image"


# 근거: F-API-003 레거시 관측 (없는 id 404, 상한 21 초과 400)
IMAGE_ERROR_CASES = [
    case("invalid", "unknown-id", "/api/v2/images/999999/", 404),
    case("above", "limit-21", "/api/v2/images/?limit=21", 400),
]


@pytest.mark.tid("T-API-003-FUNC-002")
@pytest.mark.parametrize("path,status", IMAGE_ERROR_CASES)
def test_images_api_error_responses(client, path, status):
    # Given: 없는 이미지 또는 상한을 넘는 limit
    # When: 호출한다
    response = client.get(path)
    # Then: 오류 상태 코드가 나온다
    assert response.status_code == status


@pytest.mark.tid("T-API-004-FUNC-001")
def test_documents_api_is_empty_when_no_documents(client):
    # Given: 문서가 하나도 없는 기준 데이터
    # When: 문서 API를 호출한다
    response = client.get("/api/v2/documents/")
    # Then: 빈 목록이 나온다
    body = response.json()
    assert response.status_code == 200
    assert body["meta"]["total_count"] == 0
    assert body["items"] == []


# 근거: F-API-005 [확인] 비게시 빵은 0건, 게시 상태는 [코드]
UNPUBLISHED_API_CASES = [
    case("state", "live", True, 1),
    case("state", "unpublished", False, 0),
]


@pytest.mark.tid("T-API-005-FUNC-001")
@pytest.mark.parametrize("live,total", UNPUBLISHED_API_CASES)
def test_unpublished_page_is_hidden_from_pages_api(client, live, total):
    # Given: 게시 상태가 정해진 빵 bagel
    set_live("bagel", live)
    # When: 슬러그로 조회한다
    body = client.get("/api/v2/pages/?slug=bagel").json()
    # Then: 비게시면 나오지 않는다
    assert body["meta"]["total_count"] == total


@pytest.mark.tid("T-API-004-FUNC-002")
def test_documents_api_lists_a_document_with_fixed_item_names(client):
    # Given: 문서 1건
    document = make_document(title="Menu PDF")
    # When: 문서 API를 호출한다
    body = client.get("/api/v2/documents/").json()
    # Then: 1건이 나오고 항목 이름이 고정이다
    assert body["meta"]["total_count"] == 1
    assert set(body["items"][0]) == {"id", "meta", "title"}
    assert body["items"][0]["title"] == "Menu PDF"
    assert body["items"][0]["id"] == document.pk
