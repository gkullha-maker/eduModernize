import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent

_SCRIPT = """
import json, os, sys
os.environ["DJANGO_SETTINGS_MODULE"] = "bakerydemo.settings.dev"
sys.path.insert(0, sys.argv[1])
import django
django.setup()
from django.core.management import call_command
from django.db import connections
connections["default"].settings_dict["NAME"] = sys.argv[2]
call_command("migrate", verbosity=0)
cursor = connections["default"].cursor()
cursor.execute("select count(*) from django_migrations")
print(json.dumps({"migrations": cursor.fetchone()[0]}))
"""


def migrate_empty_db(path):
    """빈 SQLite 파일에 모든 마이그레이션을 적용하는 별도 프로세스를 실행한다. (종료 코드, 적용된 마이그레이션 수)를 돌려준다."""
    done = subprocess.run([sys.executable, "-c", _SCRIPT, str(ROOT), str(path)],
                          capture_output=True, text=True, cwd=ROOT)
    count = json.loads(done.stdout.strip().splitlines()[-1])["migrations"] if done.returncode == 0 else None
    return done.returncode, count
