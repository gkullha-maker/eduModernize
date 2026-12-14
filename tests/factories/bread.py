from tests.factories._common import UNSET, default_image, model, parent_by_slug, published_at
from tests.factories.sequence import next_seq


def make_bread_page(*, parent=None, origin=UNSET, bread_type=UNSET, ingredients=UNSET, **overrides):
    """게시된 빵. origin, bread_type은 제목 문자열(get-or-create, 생략=기본값, None=비움), ingredients는 이름 목록."""
    n = next_seq()
    values = {
        "title": f"Bread {n}", "slug": f"bread-{n}", "introduction": f"Introduction {n}",
        "image": default_image(), "first_published_at": published_at(n),
    }
    values.update(overrides)
    if origin is not None:
        values["origin"] = model("breads.Country").objects.get_or_create(
            title="Testland" if origin is UNSET else origin)[0]
    if bread_type is not None:
        values["bread_type"] = model("breads.BreadType").objects.get_or_create(
            title="Test bread" if bread_type is UNSET else bread_type)[0]
    page = model("breads.BreadPage")(**values)
    parent_by_slug(parent, "breads").add_child(instance=page)
    for name in [] if ingredients is UNSET else (ingredients or []):
        page.ingredients.add(model("breads.BreadIngredient").objects.get_or_create(name=name)[0])
    page.save()
    return page
