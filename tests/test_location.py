import datetime as dt

import pytest

from bakerydemo.locations import models as location_models
from tests.helpers.html import text

OPEN = "This location is currently open"
CLOSED = "Sorry, this location is currently closed"


def freeze_now(monkeypatch, moment):
    class FrozenDatetime(dt.datetime):
        @classmethod
        def now(cls, tz=None):
            return moment

    monkeypatch.setattr(location_models, "datetime", FrozenDatetime)


@pytest.mark.tid("T-LOCATION-001-FUNC-001")
@pytest.mark.parametrize("slug,moment,expected", [
    ("reykjavik", dt.datetime(2022, 4, 11, 12, 0), OPEN),    # 월요일 낮, 09:00-18:00
    ("reykjavik", dt.datetime(2022, 4, 11, 3, 0), CLOSED),   # 월요일 새벽
    ("reykjavik", dt.datetime(2022, 4, 11, 19, 0), CLOSED),  # 월요일 영업 종료 후
    ("wellington", dt.datetime(2022, 4, 11, 12, 0), OPEN),   # 월요일 08:00-18:00
    ("wellington", dt.datetime(2022, 4, 12, 12, 0), CLOSED), # 화요일은 휴무
])
def test_location_shows_open_status(client, monkeypatch, slug, moment, expected):
    # Given: 영업시간이 있는 매장과 고정한 현재 시각
    freeze_now(monkeypatch, moment)
    # When: 매장 화면을 연다
    html = text(client.get("/locations/" + slug + "/"))
    # Then: 영업 상태 문구가 보인다
    assert expected in html
    assert (OPEN in html) != (CLOSED in html)


@pytest.mark.tid("T-LOCATION-001-FUNC-002")
@pytest.mark.parametrize("slug,line", [
    ("reykjavik", '<span class="day">MON</span>'),
    ("reykjavik", '<span class="day">TUES</span>'),
    ("wellington", '<span class="day">WED</span>'),
])
def test_location_shows_opening_hours(client, slug, line):
    # Given: 영업시간이 있는 매장
    # When: 매장 화면을 연다
    html = text(client.get("/locations/" + slug + "/"))
    # Then: 영업시간 구역과 요일별 줄이 보인다
    assert "<h3>Opening hours</h3>" in html
    assert line in html


@pytest.mark.tid("T-LOCATION-001-FUNC-003")
def test_location_closed_day_is_shown_as_closed(client):
    # Given: 화요일이 휴무로 설정된 매장
    # When: 매장 화면을 연다
    html = text(client.get("/locations/wellington/"))
    # Then: 화요일 줄이 Closed로 표시된다
    day = html.index('<span class="day">TUES</span>')
    assert "Closed" in html[day:day + 200]
