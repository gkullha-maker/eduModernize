import pytest

from tests.helpers.golden import assert_matches_golden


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
