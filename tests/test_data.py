import pytest
from django.apps import apps
from wagtail.images.models import Image

from tests.helpers.golden import assert_matches_golden


@pytest.mark.tid("T-DATA-001-REG-001")
def test_pages_are_unchanged():
    # Given: 적재된 데모 데이터
    # When: 페이지 목록을 읽는다
    Page = apps.get_model("wagtailcore", "Page")
    pages = list(Page.objects.order_by("path").values("id", "title", "slug", "url_path", "live", "show_in_menus"))
    # Then: 저장본과 같다
    assert_matches_golden("data_pages.json", pages)


@pytest.mark.tid("T-DATA-001-REG-002")
def test_images_are_unchanged():
    # Given: 적재된 데모 데이터
    # When: 이미지 목록을 읽는다
    images = list(Image.objects.order_by("id").values("id", "title", "file", "width", "height"))
    # Then: 저장본과 같다
    assert_matches_golden("data_images.json", images)
