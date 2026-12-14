from django.apps import apps

from tests.helpers.pages import get_page


def make_view_restriction(*, page=None, **overrides):
    """페이지 보기 제한 1건. 기본은 L1 소개 페이지(about)에 로그인 제한."""
    model = apps.get_model("wagtailcore", "PageViewRestriction")
    values = {"page": page if page is not None else get_page("about"), "restriction_type": "login"}
    values.update(overrides)
    return model.objects.create(**values)
