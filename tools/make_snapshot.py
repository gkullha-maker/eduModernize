"""레거시 상태의 데모 데이터 DB 스냅샷을 만든다. 사용: python tools/make_snapshot.py <출력 파일>

migrate, 데모 fixture 적재, 검색 색인 갱신까지 한 DB 파일이다. 레거시(업그레이드 전) 환경에서만 실행하고,
만든 파일은 tests/golden/baseline.sqlite3 로 두며 업그레이드 중에는 다시 만들지 않는다 (AGENTS.md 5절).
실제 DB(bakerydemodb)에는 접근하지 않는다.
"""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bakerydemo.settings.dev")

import django  # noqa: E402

django.setup()

from django.apps import apps  # noqa: E402
from django.conf import settings  # noqa: E402
from django.core.management import call_command  # noqa: E402
from django.db import connections  # noqa: E402


def main(out):
    out = Path(out).resolve()
    real = Path(settings.DATABASES["default"]["NAME"]).resolve()
    if out.exists() or out == real:
        sys.exit("출력 파일이 이미 있거나 실제 DB와 같다: " + str(out))
    connections["default"].settings_dict["NAME"] = str(out)
    call_command("migrate", verbosity=0)
    apps.get_model("wagtailcore", "Site").objects.filter(hostname="localhost").delete()
    apps.get_model("wagtailcore", "Page").objects.filter(title="Welcome to your new Wagtail site!").delete()
    call_command("loaddata", str(ROOT / "bakerydemo/base/fixtures/bakerydemo.json"), verbosity=0)
    call_command("update_index", verbosity=0)
    connections["default"].close()
    print("OK", out, out.stat().st_size, "bytes")


if __name__ == "__main__":
    main(sys.argv[1])
