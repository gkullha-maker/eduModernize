import datetime as dt

from django.apps import apps

from tests.helpers.pages import get_page

UNSET = object()


def model(label):
    return apps.get_model(label)


def default_image():
    """L1 이미지 중 id가 가장 작은 것."""
    return model("wagtailimages.Image").objects.order_by("id").first()


def default_person():
    """L1 사람 중 id가 가장 작은 것."""
    return model("base.People").objects.order_by("id").first()


def parent_by_slug(parent, slug):
    return parent if parent is not None else get_page(slug)


def published_at(n):
    """결정적인 최초 게시일 (n번째 만든 페이지일수록 뒤)."""
    return dt.datetime(2020, 1, 1, tzinfo=dt.timezone.utc) + dt.timedelta(minutes=n)
