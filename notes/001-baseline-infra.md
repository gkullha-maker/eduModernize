# 001 baseline infra: 테스트 환경의 버전 독립화와 레거시 기준 기록 (ROADMAP 단계 0, W0-3 ~ W0-6)

## 결과

| 항목 | 결과 | 확인 |
|---|---|---|
| W0-3 테스트의 버전 독립화 | `tests/`에 `wagtail.core` 참조 없음. 모델은 `apps.get_model("wagtailcore", ...)`로 얻는다 | `grep -rn "wagtail.core" tests` 결과 없음 |
| W0-4 DB 스냅샷 방식 | 테스트 세션이 `tests/golden/baseline.sqlite3`의 복사본을 열고 `migrate`를 적용한다. `loaddata`는 쓰지 않는다 | 133개 통과, 테스트 DB 파일 경로가 임시 폴더, 마이그레이션 기록 185건 확인 |
| W0-5 폐기 경고 인벤토리 | 아래 표 | `python -W always -m pytest` |
| W0-6 환경 고정 | 아래 `pip freeze` | `uv pip freeze --python .venv/Scripts/python.exe` |

실제 DB 파일(`bakerydemodb`)은 만들기와 테스트 모두에서 열지 않았다 (수정 시각이 작업 전과 같다).

## W0-4 설계 근거

- 새 버전에서 데모 fixture(`bakerydemo.json`)를 `loaddata`하면 모델 이름이 맞지 않아 실패할 수 있다 (`wagtailsearch.query` 등). 스냅샷은 레거시에서 한 번 만들어 두고, 올린 뒤에는 `migrate`로 마이그레이션만 얹는다. 이것이 "기존 DB가 마이그레이션 후에도 그대로"라는 F-DATA-001의 실제 의미에 가깝다.
- 스냅샷 생성: `.venv\Scripts\python.exe tools/make_snapshot.py tests/golden/baseline.sqlite3` (migrate, fixture 적재, 검색 색인 갱신). 파일이 이미 있으면 실행을 거부한다. 업그레이드 중에는 다시 만들지 않는다 (갱신은 사용자 승인 필요).
- 위치를 `tests/golden/`로 한 이유: 레거시에서 저장한 기준 자료라는 뜻이 같고, 이미 전체 회귀 대상 경로(`deps.yml`)다. 새 디렉터리를 만들지 않았다 (ROADMAP 초안의 `tests/data/`에서 변경).
- 크기는 약 1.2MB. 렌디션 행은 없다 (렌디션은 테스트 중 만들어지고 롤백된다).
- 한계: 스냅샷의 마이그레이션 기록은 레거시 시점이다. 올린 뒤에는 `migrate`가 새 마이그레이션을 적용하는 것까지가 테스트 환경의 일부다. 새 버전에서 이 적용이 실패하면 그것이 F-DATA-003 계열의 신호다.

## W0-3 변경

- `tests/conftest.py`: `wagtail.core.models` 가져오기를 없애고 스냅샷 방식으로 교체.
- `tests/test_data.py`: `Page`를 `apps.get_model("wagtailcore", "Page")`로 얻는다.
- 앱 라벨 `wagtailcore`가 이후 버전에서도 유지되는지는 확인하지 못했다 (ROADMAP U7 계열, 추측).

## W0-5 폐기 경고 인벤토리 (레거시, `python -W always -m pytest`, 133 passed, 경고 298건)

| 경고 | 출처 | 구분 | 처리 시점 |
|---|---|---|---|
| RemovedInDjango50Warning: USE_L10N 설정 폐기 | `bakerydemo/settings/base.py:152` | 프로젝트 | 단계 4 (Django 5.0 경계) |
| UserWarning: pkg_resources 폐기 | `wagtailfontawesome/wagtail_hooks.py:2` | 라이브러리 | 단계 2~3 (D3, U2) |
| DeprecationWarning: ANTIALIAS 폐기 (Pillow 10에서 제거) | `willow/plugins/pillow.py:67` | 라이브러리 | 단계 3 (Pillow 갱신 시 willow 호환 확인) |

Wagtail 2.16 자체는 `wagtail.core` 같은 구형 이름에 대한 폐기 경고를 내지 않았다. 이 경고들은 3.0부터 나오므로 단계 1의 hop 마다 다시 인벤토리를 만든다.

## W0-6 레거시 환경 고정 (Python 3.10.22, `.venv`)

```
anyascii==0.3.3
asgiref==3.12.1
beautifulsoup4==4.9.3
certifi==2026.11.20
charset-normalizer==3.5.3
colorama==0.4.6
django==4.0.10
django-debug-toolbar==3.8.1
django-dotenv==1.4.1
django-filter==21.1
django-modelcluster==5.3
django-taggit==2.1.0
django-treebeard==4.7.1
djangorestframework==3.15.1
draftjs-exporter==2.1.7
et-xmlfile==2.0.0
exceptiongroup==1.3.2
html5lib==1.1
idna==3.21
iniconfig==2.3.1
l18n==2021.3
openpyxl==3.1.5
packaging==26.4
pillow==9.5.0
pluggy==1.7.0
pygments==2.21.0
pytest==8.4.2
pytest-django==4.14.0
pytz==2026.6
pyyaml==6.0.4
requests==2.34.2
setuptools==81.0.0
six==1.17.0
soupsieve==2.10
sqlparse==0.6.1
tablib==3.10.0
telepath==0.3.1
tomli==2.5.0
typing-extensions==4.16.0
tzdata==2026.6
urllib3==2.8.0
wagtail==2.16.3
wagtailfontawesome==1.1.4
webencodings==0.6.1
willow==1.4.1
xlrd==2.0.2
xlsxwriter==3.3.5
xlwt==1.3.0
```

## 남은 단계 0 작업

W0-2 기준 테스트 확장(남은 기능), W0-7 기준선 태그 `baseline-0` (사용자 커밋 후).
