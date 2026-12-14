import shutil
import pytest
from django.conf import settings
from django.core.management import call_command
from django.test import override_settings

pytest_plugins = ["tests.helpers.plugin"]

FIXTURES_DIR = settings.PROJECT_DIR + "/base/fixtures"


@pytest.fixture(scope="session")
def django_db_setup(django_db_setup, django_db_blocker, tmp_path_factory):
    """테스트 DB에 데모 데이터와 이미지 파일을 한 번만 적재한다 (load_initial_data와 같은 절차)."""
    from wagtail.core.models import Page, Site

    media_root = tmp_path_factory.mktemp("media")
    shutil.copytree(FIXTURES_DIR + "/media", media_root, dirs_exist_ok=True)
    override = override_settings(MEDIA_ROOT=str(media_root))
    override.enable()
    with django_db_blocker.unblock():
        Site.objects.filter(hostname="localhost").delete()
        Page.objects.filter(title="Welcome to your new Wagtail site!").delete()
        call_command("loaddata", FIXTURES_DIR + "/bakerydemo.json", verbosity=0)
        call_command("update_index", verbosity=0)
    yield
    override.disable()


@pytest.fixture(autouse=True)
def _enable_db(db):
    """모든 테스트는 적재된 데이터를 전제로 한다."""
