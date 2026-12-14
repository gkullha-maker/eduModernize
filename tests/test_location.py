import datetime as dt
import re

import pytest

from bakerydemo.locations import models as location_models
from tests.factories import make_location_page
from tests.helpers.cases import case
from tests.helpers.html import text
from tests.helpers.pages import set_live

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


def at(day, hour, minute=0, second=0):
    """2022-04-11(월)부터의 요일별 날짜. day: 0=월 ... 6=일"""
    return dt.datetime(2022, 4, 11 + day, hour, minute, second)


# 근거: FEATURE_CHECKLIST 4.5 F-LOCATION-004 [확인] 월 09:00-18:00 경계 (양 끝 포함), 수 12:00 영업
# 화요일/목요일은 영업시간 안인데도 closed (의심-3, 결정 D1: 현재 동작 유지, 요일 이름 TUES/THUR vs TUE/THU)
# 휴무 플래그 무시 (의심-5, D1: 현재 유지), 영업시간 행 없음은 closed [코드]
STATUS_CASES = [
    case("below", "monday-before-opening", "reykjavik", at(0, 8, 59, 59), CLOSED),
    case("edge", "monday-opening", "reykjavik", at(0, 9), OPEN),
    case("normal", "wednesday-noon", "reykjavik", at(2, 12), OPEN),
    case("edge", "monday-closing", "reykjavik", at(0, 18), OPEN),
    case("above", "monday-after-closing", "reykjavik", at(0, 18, 0, 1), CLOSED),
    case("invalid", "tuesday-noon-suspect-3", "reykjavik", at(1, 12), CLOSED),
    case("invalid", "thursday-noon-suspect-3", "reykjavik", at(3, 12), CLOSED),
    case("normal", "wellington-monday", "wellington", at(0, 12), OPEN),
    case("state", "sunday-closed-day", "reykjavik", at(6, 12), CLOSED),
]


@pytest.mark.tid("T-LOCATION-004-FUNC-001")
@pytest.mark.parametrize("slug,moment,expected", STATUS_CASES)
def test_open_status_follows_day_and_time_rules(client, monkeypatch, slug, moment, expected):
    # Given: 영업시간이 있는 매장과 고정한 시각
    freeze_now(monkeypatch, moment)
    # When: 매장 화면을 연다
    html = text(client.get("/locations/" + slug + "/"))
    # Then: 영업 상태 문구가 규칙대로 나온다
    assert expected in html


# 근거: F-LOCATION-004 [코드] 휴무 플래그를 보지 않는다(의심-5, D1: 현재 유지), 행이 없으면 closed
FACTORY_STATUS_CASES = [
    case("invalid", "closed-flag-with-hours-suspect-5", [("MON", "09:00", "18:00", True)], OPEN),
    case("missing", "no-hours", [], CLOSED),
]


@pytest.mark.tid("T-LOCATION-004-FUNC-002")
@pytest.mark.parametrize("hours,expected", FACTORY_STATUS_CASES)
def test_open_status_for_closed_flag_with_times_and_missing_hours(client, monkeypatch, hours, expected):
    # Given: 월요일 낮에 고정한 시각과 조건이 다른 영업시간의 매장
    freeze_now(monkeypatch, at(0, 12))
    page = make_location_page(hours=hours)
    # When: 매장 화면을 연다
    html = text(client.get(page.url))
    # Then: 영업 상태 문구가 현재 동작대로 나온다
    assert expected in html


# 근거: F-LOCATION-001 [코드] 영업시간 행이 없으면 영역 없음, 시간 값이 비면 "-"
@pytest.mark.tid("T-LOCATION-001-FUNC-004")
@pytest.mark.parametrize("hours,area,line", [
    case("missing", "no-hours-rows", [], False, None),
    case("edge", "blank-times", [("MON", None, None, False)], True, "-"),
])
def test_opening_hours_area_depends_on_rows(client, hours, area, line):
    # Given: 영업시간 행이 없거나 시간 값이 빈 매장
    page = make_location_page(hours=hours)
    # When: 매장 화면을 연다
    html = text(client.get(page.url))
    # Then: 행이 없으면 영역이 없고, 시간이 비면 줄이 "-"만 나온다
    assert ("<h3>Opening hours</h3>" in html) == area
    if line:
        shown = re.search(r'<span class="hours">(.*?)</span>', html, re.S).group(1)
        assert " ".join(shown.split()) == line


# 근거: F-LOCATION-002 [확인] 제목 오름차순 6곳 (Hofn은 비ASCII), 지도 링크 [코드], 비게시 제외 [코드]
LOCATION_TITLES = ["Akranes", "Hof", "H\u00f6fn", "Reykjavik", "Selfoss", "Vik"]


@pytest.mark.tid("T-LOCATION-002-FUNC-001")
@pytest.mark.parametrize("unpublished,expected", [
    case("normal", "baseline", None, LOCATION_TITLES),
    case("state", "one-unpublished", "akranes", LOCATION_TITLES[1:]),
])
def test_location_list_is_sorted_by_title_with_address_and_map_link(client, unpublished, expected):
    # Given: 게시된 매장 6곳 (한 곳이 비게시일 수 있다)
    if unpublished:
        set_live(unpublished, False)
    # When: 매장 목록을 연다
    html = text(client.get("/locations/"))
    # Then: 제목 순서로 나오고 매장마다 주소와 지도 링크가 있다
    assert re.findall(r'<span class="title">(.*?)</span>', html) == expected
    assert html.count("<address>") == len(expected)
    assert html.count('href="https://google.com/maps/?q=') == len(expected)


# 근거: F-LOCATION-003 [확인] Reykjavik 지도 중심 64.144018, -21.950953, 공백 유무는 둘 다 정상 [코드]
COORD_CASES = [
    case("normal", "reykjavik", None, "64.144018", "-21.950953"),
    case("normal", "with-space", "64.144367, -21.939182", "64.144367", "-21.939182"),
    case("normal", "without-space", "64.1,-21.9", "64.1", "-21.9"),
]


@pytest.mark.tid("T-LOCATION-003-FUNC-001")
@pytest.mark.parametrize("lat_long,lat,lng", COORD_CASES)
def test_location_detail_map_center_comes_from_coordinates(client, lat_long, lat, lng):
    # Given: 좌표가 있는 매장
    path = make_location_page(lat_long=lat_long).url if lat_long else "/locations/reykjavik/"
    # When: 매장 상세를 연다
    html = text(client.get(path))
    # Then: 지도 스크립트의 위도와 경도가 좌표와 같다
    assert re.search(r"lat:\s*(\S+),", html).group(1) == lat
    assert re.search(r"lng:\s*(\S+)", html).group(1) == lng


@pytest.mark.tid("T-LOCATION-003-FUNC-002")
def test_location_detail_with_coordinates_without_comma_fails(client):
    # Given: 쉼표 없는 좌표 (DB에 직접 저장된 값). 의심-4, 결정 D1: 현재 동작(500)을 유지한다
    page = make_location_page(lat_long="64.1")
    client.raise_request_exception = False
    # When: 매장 상세를 연다
    response = client.get(page.url)
    # Then: 서버 오류(500)가 난다
    assert response.status_code == 500


@pytest.mark.tid("T-LOCATION-003-FUNC-003")
@pytest.mark.parametrize("introduction,shown", [
    case("normal", "with-intro", "About us", True),
    case("missing", "no-intro", "", False),
])
def test_location_detail_shows_introduction_only_when_present(client, introduction, shown):
    # Given: 소개가 있거나 없는 매장
    page = make_location_page(introduction=introduction)
    # When: 매장 상세를 연다
    html = text(client.get(page.url))
    # Then: 소개가 있을 때만 소개 영역이 나온다
    assert ('<div class="intro' in html) == shown


# 근거: F-LOCATION-004 [코드] 영업시간 표기에는 항상 "UTC"가 붙는다 (의심-6, 결정 D1: 현재 동작 유지), 레거시 관측
@pytest.mark.tid("T-LOCATION-004-FUNC-003")
def test_opening_hours_are_labeled_utc(client):
    # Given: 요일별 영업시간이 있는 매장 Reykjavik (일요일은 휴무, 시간 없음)
    # When: 매장 화면을 연다
    html = text(client.get("/locations/reykjavik/"))
    # Then: 시간 표기가 "요일: 시작 - 끝 UTC" 형식이다 (의심-6, D1: 현재 유지)
    stamps = re.findall(r'<time[^>]*datetime="([^"]*)"', html)
    assert stamps[0] == "MON: 09:00 - 18:00 UTC"
    assert stamps[-1] == "SUN: -- - -- UTC"
    assert all(s.endswith(" UTC") for s in stamps)
