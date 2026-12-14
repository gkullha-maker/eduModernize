import pytest


def pytest_collection_modifyitems(items):
    """tid 마커의 DOMAIN 부분을 소문자 마커로 추가한다 (예: T-BLOG-001-FUNC-001 -> blog)."""
    for item in items:
        marker = item.get_closest_marker("tid")
        if marker is None:
            raise pytest.UsageError("tid 마커 없는 테스트: " + item.nodeid)
        domain = marker.args[0].split("-")[1].lower()
        item.add_marker(getattr(pytest.mark, domain))
