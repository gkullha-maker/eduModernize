"""변경된 파일로 실행할 pytest 인자를 정한다. 사용: python tools/select_tests.py [경로 ...]

경로를 안 주면 `git diff --name-only HEAD`와 추적되지 않은 파일을 쓴다.
출력은 `-m "blog or menu"` 같은 인자, 전체 회귀가 필요하면 빈 줄, 영향 없으면 NONE.
"""
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent


def changed_files():
    run = lambda *a: subprocess.run(a, cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()
    return run("git", "diff", "--name-only", "HEAD") + run("git", "ls-files", "--others", "--exclude-standard")


def main(paths):
    deps = yaml.safe_load((ROOT / "traceability" / "deps.yml").read_text(encoding="utf-8"))
    paths = paths or changed_files()
    if any(p.startswith(tuple(deps["full_regression"])) for p in paths):
        print("")
        return
    domains = sorted({fid.split("-")[1].lower() for fid, srcs in deps["features"].items()
                      if any(p.startswith(tuple(srcs)) for p in paths)})
    print('-m "%s"' % " or ".join(domains) if domains else "NONE")


if __name__ == "__main__":
    main(sys.argv[1:])
