import shutil
from pathlib import Path

import pytest
from django.conf import settings
from django.core.management import call_command
from django.db import connections
from django.test import override_settings

pytest_plugins = ["tests.helpers.plugin"]

FIXTURES_DIR = settings.PROJECT_DIR + "/base/fixtures"
SNAPSHOT = Path(__file__).resolve().parent / "golden" / "baseline.sqlite3"


@pytest.fixture(scope="session")
def django_db_setup(django_db_blocker, tmp_path_factory):
    """레거시 상태의 DB 스냅샷 복사본을 테스트 DB로 쓰고 migrate를 적용한다 (이미지 파일은 임시 미디어 폴더에 둔다).

    스냅샷은 tools/make_snapshot.py 로 레거시에서 만든 것이다. 올린 뒤에는 migrate가 새 마이그레이션을 얹는다.
    """
    media_root = tmp_path_factory.mktemp("media")
    shutil.copytree(FIXTURES_DIR + "/media", media_root, dirs_exist_ok=True)
    override = override_settings(MEDIA_ROOT=str(media_root))
    override.enable()
    db_path = tmp_path_factory.mktemp("db") / "test.sqlite3"
    shutil.copyfile(SNAPSHOT, db_path)
    connection = connections["default"]
    real_name = connection.settings_dict["NAME"]
    assert str(db_path) != str(real_name)
    with django_db_blocker.unblock():
        connection.close()
        connection.settings_dict["NAME"] = str(db_path)
        call_command("migrate", verbosity=0)
    yield
    with django_db_blocker.unblock():
        connection.close()
        connection.settings_dict["NAME"] = real_name
    override.disable()


@pytest.fixture(autouse=True)
def _enable_db(db):
    """모든 테스트는 적재된 데이터를 전제로 한다."""


@pytest.fixture(autouse=True)
def _reset_factory_sequence():
    """factory의 일련번호는 테스트마다 0에서 시작한다."""
    from tests.factories import sequence

    sequence.reset()
