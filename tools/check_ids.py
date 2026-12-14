"""기능/테스트 ID 검증 하네스. 오류가 하나라도 있으면 종료 코드 1을 돌려준다.

검사: 형식 위반, 중복(YAML 키와 코드의 tid), 용어 사전 위반, 매핑 누락, 끊어진 참조, 폐기 ID 사용.
"""
import ast
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
FEATURE_RE = re.compile(r"^F-([A-Z]+)-(\d{3})$")
TEST_RE = re.compile(r"^T-([A-Z]+)-(\d{3})-([A-Z]+)-(\d{3})$")


class _UniqueKeyLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        seen = set()
        for key_node, _ in node.value:
            key = self.construct_object(key_node, deep=deep)
            if key in seen:
                raise yaml.YAMLError("중복 키: %s (line %d)" % (key, key_node.start_mark.line + 1))
            seen.add(key)
        return super().construct_mapping(node, deep)


def load(name, errors):
    try:
        return yaml.load((ROOT / "traceability" / name).read_text(encoding="utf-8"), _UniqueKeyLoader) or {}
    except (OSError, yaml.YAMLError) as exc:
        errors.append("%s: %s" % (name, exc))
        return {}


def test_ids_in_code(errors):
    """tests/ 아래 테스트 함수에서 tid 마커 값을 모은다. {id: [위치, ...]}"""
    found = {}
    for path in sorted((ROOT / "tests").glob("test_*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if not (isinstance(node, ast.FunctionDef) and node.name.startswith("test_")):
                continue
            ids = [d.args[0].value for d in node.decorator_list
                   if isinstance(d, ast.Call) and isinstance(d.func, ast.Attribute) and d.func.attr == "tid"
                   and d.args and isinstance(d.args[0], ast.Constant)]
            where = "%s::%s" % (path.name, node.name)
            if not ids:
                errors.append("tid 마커 없음: " + where)
            for tid in ids:
                found.setdefault(tid, []).append(where)
    return found


def main():
    errors = []
    glossary = load("glossary.yml", errors)
    features = load("features.yml", errors)
    tests = load("tests.yml", errors)
    mapping = load("mapping.yml", errors)
    deps = load("deps.yml", errors)
    domains, types = set(glossary.get("domains", {})), set(glossary.get("types", {}))

    for fid in features:
        m = FEATURE_RE.match(fid)
        if not m:
            errors.append("기능 ID 형식 위반: " + fid)
        elif m.group(1) not in domains:
            errors.append("용어 사전에 없는 DOMAIN: " + fid)
    for tid in tests:
        m = TEST_RE.match(tid)
        if not m:
            errors.append("테스트 ID 형식 위반: " + tid)
            continue
        if m.group(1) not in domains:
            errors.append("용어 사전에 없는 DOMAIN: " + tid)
        if m.group(3) not in types:
            errors.append("용어 사전에 없는 TYPE: " + tid)
        if "F-%s-%s" % (m.group(1), m.group(2)) not in features:
            errors.append("테스트 ID 앞부분에 해당하는 기능 없음: " + tid)

    in_code = test_ids_in_code(errors)
    for tid, places in in_code.items():
        if len(places) > 1:
            errors.append("코드에서 tid 중복: %s -> %s" % (tid, ", ".join(places)))
        if tid not in tests:
            errors.append("대장에 없는 tid 사용: %s (%s)" % (tid, places[0]))
        elif tests[tid].get("status") == "retired":
            errors.append("폐기된 tid 재사용: " + tid)
    for tid, info in tests.items():
        if info.get("status") == "active" and tid not in in_code:
            errors.append("코드에 없는 활성 테스트: " + tid)

    for tid, fids in mapping.items():
        if tid not in tests:
            errors.append("매핑이 없는 테스트를 가리킴: " + tid)
            continue
        for fid in fids or []:
            if fid not in features:
                errors.append("매핑이 없는 기능을 가리킴: %s -> %s" % (tid, fid))
        m = TEST_RE.match(tid)
        if m and fids and "F-%s-%s" % (m.group(1), m.group(2)) != fids[0]:
            errors.append("매핑 첫 항목이 테스트 ID 앞부분과 다름: " + tid)
    for tid, info in tests.items():
        if info.get("status") == "active" and not mapping.get(tid):
            errors.append("매핑 누락 테스트: " + tid)
    for fid, info in features.items():
        if info.get("status") == "active" and not any(
                fid in (f or []) and tests.get(t, {}).get("status") == "active" for t, f in mapping.items()):
            errors.append("검증하는 테스트가 없는 기능: " + fid)

    for fid, paths in deps.get("features", {}).items():
        if fid not in features:
            errors.append("deps가 없는 기능을 가리킴: " + fid)
        for p in paths:
            if not (ROOT / p).exists():
                errors.append("deps 경로 없음: %s (%s)" % (p, fid))
    for fid, info in features.items():
        if info.get("status") == "active" and fid not in deps.get("features", {}):
            errors.append("deps 누락 기능: " + fid)

    for e in errors:
        print("ERROR " + e)
    print("OK" if not errors else "%d error(s)" % len(errors))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
