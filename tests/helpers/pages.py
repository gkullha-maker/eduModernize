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


def update_page(slug, **fields):
    """L1 페이지의 필드를 바꾸고 저장한다 (롤백됨). 관계 필드는 모델 객체나 None을 넘긴다."""
    page = get_page(slug)
    for name, value in fields.items():
        setattr(page, name, value)
    page.save()
    return page


def keep_live_children(slug, count):
    """L1 목록 페이지의 게시된 자식을 트리 순서로 count개만 남기고 나머지는 비게시로 만든다."""
    for child in list(get_page(slug).get_children().live().specific())[count:]:
        child.unpublish()


def get_people(count):
    """L1 사람(저자 후보)을 id 순서로 count명 돌려준다."""
    return list(apps.get_model("base", "People").objects.order_by("id")[:count])


def delete_row(label, **lookup):
    """분류 데이터(원산지, 푸터 등)를 삭제한다 (롤백됨). 조건을 생략하면 모두 지운다. 예: delete_row("breads.Country", title="Japan")"""
    apps.get_model(label).objects.filter(**lookup).delete()


def move_image(title, collection):
    """L1 이미지 한 장을 다른 컬렉션으로 옮긴다 (롤백됨)."""
    image = apps.get_model("wagtailimages", "Image").objects.get(title=title)
    image.collection = collection
    image.save()
