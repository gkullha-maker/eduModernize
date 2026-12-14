import datetime as dt

from tests.factories._common import UNSET, default_image, default_person, model, parent_by_slug
from tests.factories.sequence import next_seq


def make_blog_page(*, parent=None, authors=UNSET, tags=UNSET, **overrides):
    """게시된 블로그 글. authors는 사람 목록(생략=L1 첫 사람, None/빈 목록=저자 없음), tags는 이름 목록."""
    n = next_seq()
    values = {
        "title": f"Blog post {n}", "slug": f"blog-post-{n}", "introduction": f"Introduction {n}",
        "image": default_image(), "date_published": dt.date(2020, 1, 1),
    }
    values.update(overrides)
    page = model("blog.BlogPage")(**values)
    for person in [default_person()] if authors is UNSET else (authors or []):
        page.blog_person_relationship.add(model("blog.BlogPeopleRelationship")(people=person))
    for name in [] if tags is UNSET else (tags or []):
        page.tags.add(name)
    parent_by_slug(parent, "blog").add_child(instance=page)
    return page
