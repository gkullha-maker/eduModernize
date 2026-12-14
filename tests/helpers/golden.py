import json
import os
from pathlib import Path

GOLDEN_DIR = Path(__file__).resolve().parent.parent / "golden"


def assert_matches_golden(name, data):
    """레거시 상태에서 저장한 JSON과 같은지 비교한다. UPDATE_GOLDEN=1 일 때만 파일을 새로 쓴다."""
    path = GOLDEN_DIR / name
    text = json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True) + "\n"
    if os.environ.get("UPDATE_GOLDEN") == "1":
        path.write_text(text, encoding="utf-8", newline="\n")
    assert path.read_text(encoding="utf-8") == text
