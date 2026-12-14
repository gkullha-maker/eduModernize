import pytest
from django.apps import apps
from django.core.management import call_command
from wagtail.images.models import Image

from tests.helpers.db import migrate_empty_db
from tests.helpers.golden import assert_matches_golden


@pytest.mark.tid("T-DATA-001-REG-001")
def test_pages_are_unchanged():
    # Given: 적재된 데모 데이터
    # When: 페이지 목록을 읽는다
    Page = apps.get_model("wagtailcore", "Page")
    pages = list(Page.objects.order_by("path").values("id", "title", "slug", "url_path", "live", "show_in_menus"))
    # Then: 저장본과 같다
    assert_matches_golden("data_pages.json", pages)


@pytest.mark.tid("T-DATA-001-REG-002")
def test_images_are_unchanged():
    # Given: 적재된 데모 데이터
    # When: 이미지 목록을 읽는다
    images = list(Image.objects.order_by("id").values("id", "title", "file", "width", "height"))
    # Then: 저장본과 같다
    assert_matches_golden("data_images.json", images)


# 근거: FEATURE_CHECKLIST 4.9 F-DATA-002 [코드] 명령은 설치 기본 사이트와 환영 페이지를 지우고 fixture를 적재한다.
# 이 테스트 DB는 이미 적재된 스냅샷이므로 "빈 DB 1회"는 검증하지 못하고, 재실행(경계) 시 같은 상태인지만 확인한다.
@pytest.mark.tid("T-DATA-002-REG-001")
def test_load_initial_data_command_is_repeatable(capsys):
    # Given: 데모 데이터가 적재된 DB
    Page = apps.get_model("wagtailcore", "Page")
    before = (Page.objects.count(), Image.objects.count())
    # When: 초기 데이터 적재 명령을 다시 실행한다
    call_command("load_initial_data")
    # Then: 완료 문구가 나오고 페이지와 이미지 건수가 그대로다
    assert "Your data is loaded!" in capsys.readouterr().out
    assert (Page.objects.count(), Image.objects.count()) == before == (31, 37)


# 근거: F-DATA-003 [확인] 빈 DB에 끝까지 적용된다 (모델과 마이그레이션의 일치 점검은 레거시에서 불일치라 쓰지 않았다: notes/002)
@pytest.mark.tid("T-DATA-003-REG-001")
def test_migrations_apply_to_an_empty_database(tmp_path):
    # Given: 빈 SQLite 파일
    # When: 모든 마이그레이션을 적용한다
    code, applied = migrate_empty_db(tmp_path / "empty.sqlite3")
    # Then: 오류 없이 끝나고 적용 기록이 남는다
    assert code == 0
    assert applied > 0
