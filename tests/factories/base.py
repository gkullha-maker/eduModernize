import json

from django.apps import apps

from tests.factories._common import UNSET, default_image, parent_by_slug
from tests.factories.sequence import next_seq
from tests.helpers.pages import get_page


def make_view_restriction(*, page=None, **overrides):
    """페이지 보기 제한 1건. 기본은 L1 소개 페이지(about)에 로그인 제한."""
    model = apps.get_model("wagtailcore", "PageViewRestriction")
    values = {"page": page if page is not None else get_page("about"), "restriction_type": "login"}
    values.update(overrides)
    return model.objects.create(**values)


def make_standard_page(*, parent=None, body=UNSET, **overrides):
    """게시된 소개(일반) 페이지. body는 블록 목록 [{"type": ..., "value": ...}] (생략=빈 본문). 이미지 블록의 image는 L1 첫 이미지 id를 쓴다."""
    n = next_seq()
    values = {"title": f"Standard page {n}", "slug": f"standard-page-{n}", "introduction": f"Introduction {n}",
              "image": default_image()}
    values.update(overrides)
    blocks = [] if body is UNSET else body
    for block in blocks:
        if block["type"] == "image_block" and "image" not in block["value"]:
            block["value"]["image"] = default_image().pk
    page = apps.get_model("base", "StandardPage")(body=json.dumps(blocks), **values)
    parent_by_slug(parent, "home").add_child(instance=page)
    return page


def make_footer_text(*, body="<p>Footer text</p>"):
    """푸터 문구 1건."""
    return apps.get_model("base", "FooterText").objects.create(body=body)


def make_redirect(*, old_path="/old/", to="about", **overrides):
    """영구 리디렉트 1건 (옛 주소 -> L1 페이지 슬러그)."""
    redirect_model = apps.get_model("wagtailredirects", "Redirect")
    values = {"old_path": redirect_model.normalise_path(old_path), "redirect_page": get_page(to), "is_permanent": True}
    values.update(overrides)
    return redirect_model.objects.create(**values)
