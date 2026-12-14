from tests.factories._common import UNSET, default_image, model, parent_by_slug
from tests.factories.sequence import next_seq


def make_location_page(*, parent=None, hours=UNSET, **overrides):
    """게시된 매장. lat_long은 형식 검증을 거치지 않고 원하는 값을 넣을 수 있다. hours는 (요일, 시작, 끝, 휴무) 목록 (예: ("MON", "09:00", "18:00", False))."""
    n = next_seq()
    values = {
        "title": f"Location {n}", "slug": f"location-{n}", "introduction": f"Introduction {n}",
        "image": default_image(), "address": f"Address {n}", "lat_long": "64.1, -21.9",
    }
    values.update(overrides)
    raw_lat_long = values["lat_long"]
    values["lat_long"] = "64.1, -21.9"  # 저장 시 형식 검증을 통과시키고, 아래에서 원하는 값으로 바꾼다
    page = model("locations.LocationPage")(**values)
    for day, start, end, closed in [] if hours is UNSET else (hours or []):
        page.hours_of_operation.add(model("locations.LocationOperatingHours")(
            day=day, opening_time=start, closing_time=end, closed=closed))
    parent_by_slug(parent, "locations").add_child(instance=page)
    if raw_lat_long != values["lat_long"]:
        model("locations.LocationPage").objects.filter(pk=page.pk).update(lat_long=raw_lat_long)
        page.refresh_from_db()
    return page
