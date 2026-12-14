from django.apps import apps


def get_page(slug):
    """슬러그로 L1 페이지를 찾는다 (앱 라벨로 모델을 얻어 Wagtail 버전 이름에 의존하지 않는다)."""
    return apps.get_model("wagtailcore", "Page").objects.get(slug=slug).specific


def set_live(slug, live):
    """L1 페이지의 게시 상태를 바꾼다. 테스트 트랜잭션이 끝나면 롤백된다."""
    page = get_page(slug)
    if live:
        page.save_revision().publish()
    else:
        page.unpublish()
