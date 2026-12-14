import re

from django.apps import apps


def result_rows(html):
    """검색 결과 화면의 (종류 표시, 제목) 목록. 종류 표시는 'Blog post:', 'Location:', 'Bread' 중 하나다."""
    found = re.findall(r"<h4>\s*(Blog post:|Location:|Bread)\s*<a href=\"[^\"]*\">(.*?)</a>", html, re.S)
    return [(kind, title) for kind, title in found]


def query_model():
    """검색어 기록 모델. Wagtail 버전에 따라 앱 라벨이 달라질 수 있어 둘 다 시도한다."""
    for label in ("wagtailsearchpromotions.Query", "wagtailsearch.Query"):
        try:
            return apps.get_model(label)
        except LookupError:
            continue
    raise LookupError("검색어 기록 모델을 찾을 수 없다")
