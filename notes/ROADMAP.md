# ROADMAP: bakerydemo 현대화 로드맵 (Wagtail 8.1 / Django 6 / Python 3.12)

이 문서는 계획서다. 현대화 작업(의존성 변경, 코드 변경, 마이그레이션, 테스트 추가)은 이 단계에서 하지 않았고, 조사와 분석만 했다. 단계별 실행, 검증, 리뷰 결과는 이 문서 10절에 누적 기록한다 (한 파일 유지).

## 0. 읽는 법

### 0.1 문서 구성

| 절 | 내용 | 언제 읽나 |
|---|---|---|
| 1 | 최상위 목적과 완료 조건, 반드시 보존할 기능 | 먼저 |
| 2 | 현재 상태, 문제, 근본 원인, 영향받는 기능과 코드 | 먼저 |
| 3 | 기술 제약(공식 문서 근거)과 조사에서 확인하지 못한 것 | 계획 검토 시 |
| 4 | 변경 대상과 변경하지 않을 대상 | 작업 전 |
| 5 | 로드맵 개요(5단계)와 순서의 근거 | 먼저 |
| 6 | 모든 단계에 공통인 절차(hop, 영향 범위 분석, 실패 처리, 리뷰, 게이트) | 작업 중 항상 |
| 7 | 단계 0: 착수 전 선행 게이트 | 착수 전 |
| 8 | 단계 1~5 상세 | 해당 단계 작업 시 |
| 9 | 최종 검증 | 마지막 |
| 10 | 기록 양식과 누적 기록 | 작업 중 항상 |
| 11 | 사용자 결정이 필요한 사항 | 착수 전 |

### 0.2 근거 표기와 용어

| 표기 | 뜻 |
|---|---|
| [확인] | 이 환경에서 실제로 실행하거나 파일을 열어 확인했다 |
| [문서] | 공식 문서(링크 표기)에서 확인했다. 이 프로젝트에서 실행해 보지는 않았다 |
| [코드] | 이 프로젝트의 코드를 읽어 확인했다 |
| [추측] | 근거가 부족하다. 해당 단계 작업 전에 반드시 확인한다 |

- hop: 의존성 버전을 한 번 올리는 최소 작업 단위. Wagtail 한 feature 릴리스, 또는 Django 한 버전, 또는 Python 한 버전. 6.2절의 절차를 따른다.
- 게이트: 단계 사이의 관문. 완료 조건 충족과 리뷰 PASS 후에만 다음 단계로 간다.
- 기준선: 단계 0이 끝날 때의 태그 `baseline-0`. 테스트와 기대값의 기준이다.
- 체크리스트: `notes/FEATURE_CHECKLIST.md` (기능 54개, 의심 동작 12건).
- 매핑: `traceability/` (`features.yml`, `tests.yml`, `mapping.yml`, `deps.yml`).

## 1. 최상위 목적과 완료 조건

### 1.1 최상위 목적

bakerydemo를 Python 3.12, Django 6, Wagtail 8.1 위에서 동작하게 올리되, `notes/request.md`의 유지할 기능(메뉴, 블로그, 빵, 매장, 검색, 문의, 외부 연동 API, 데이터)과 체크리스트의 기능이 올린 뒤에도 그대로 동작한다. 이를 기능 보존 테스트의 기대값을 한 줄도 바꾸지 않고 증명한다.

### 1.2 정량 완료 조건 (최종, 9절에서 측정)

| 번호 | 조건 | 측정 방법 |
|---|---|---|
| Q1 | Python 3.12.x | `python --version` |
| Q2 | Django 6.0.x (결정 D4, 6.1을 택하면 6.1.x) | `python -c "import django; print(django.__version__)"` |
| Q3 | Wagtail 8.1.x | `python -c "import wagtail; print(wagtail.__version__)"` |
| Q4 | 의존성 충돌 0건 | `python -m pip check` (uv 환경이면 `uv pip check`) |
| Q5 | 시스템 점검 문제 0건 | `python manage.py check` |
| Q6 | 모델과 마이그레이션이 일치한다 | `python manage.py makemigrations --check --dry-run` 이 변경 없음 |
| Q7 | 기준선 DB 스냅샷에 마이그레이션이 성공하고 건수가 같다 (페이지 31, 이미지 37) | `data_pages.json`, `data_images.json` golden 일치 |
| Q8 | 전체 테스트: 실패 0, 오류 0, 사유 없는 건너뜀 0, 테스트 수는 기준선 이상 | `python -m pytest` |
| Q9 | 기준선 이후 `tests/`, `traceability/`, `tests/golden/`의 변경 0줄 (승인된 항목은 10절 기록에 목록으로 남긴다) | `git diff baseline-0 -- tests traceability` |
| Q10 | 경고를 켠 실행에서 프로젝트 코드가 일으키는 Wagtail/Django 폐기 경고 0건 | `python -W always -m pytest` 의 경고 요약 |
| Q11 | ID 대장 검증 통과 | `python tools/check_ids.py` 가 OK |
| Q12 | 기능 보존: 체크리스트의 기능 중 단계 0에서 테스트로 고정한 기능이 모두 통과한다 (기존 기능 ID 10개 포함 100%) | 10절 기능 보존 표 |
| Q13 | 구버전 흔적 0건: 마이그레이션을 제외한 코드에 `wagtail.core`, `edit_handlers`, `StreamFieldPanel`, `ImageChooserPanel`, `SnippetChooserPanel`, `PageChooserPanel`, `modeladmin`, `BASE_URL`, `USE_L10N`, `STATICFILES_STORAGE`, `DEFAULT_FILE_STORAGE` 가 없다 (`production.py`의 DEFAULT_FILE_STORAGE는 대체 설정으로 바뀐다) | `git grep` |
| Q14 | 최초 문제 해결: 2절의 문제 P1~P4가 해소됐다 | 9.3절 표 |

### 1.3 정성 완료 조건

- 편집자가 관리자 화면에서 페이지, 이미지, 분류 데이터, 문의 제출 내역을 이전과 같은 일을 할 수 있다 (화면 주소가 바뀌어도 기능은 유지, 주소 변경 허용 여부는 결정 D7).
- 변경은 올리는 데 필요한 것으로 한정되고, 요청에 연결되지 않는 변경이 없다 (코드 리뷰가 확인).
- 테스트를 통과시키기 위해 기대 결과나 기능 명세를 바꾼 곳이 없다. 동작이 달라진 곳은 모두 10절에 기록되고 사용자가 결정했다.
- 모든 단계에 리뷰 기록과 게이트 통과 기록이 남아 있다.

### 1.4 반드시 보존해야 하는 기능 (체크리스트 분석)

`notes/request.md`의 유지할 기능 8개를 체크리스트의 기능 ID로 풀면 다음과 같다. 각 단계(8절)는 이 표에서 그 단계에 영향이 있는 행을 다시 가져와 검증한다.

| 유지할 기능 | 기능 ID | 현재 기준 테스트 (`mapping.yml`) |
|---|---|---|
| 메뉴 | F-MENU-001, F-MENU-002 (+ 신규 F-MENU-003, 004) | T-MENU-001-FUNC-001, T-MENU-001-FUNC-002, T-MENU-002-FUNC-001 |
| 블로그 | F-BLOG-001, F-BLOG-002 (+ 신규 F-BLOG-003~006) | T-BLOG-001-FUNC-001, T-BLOG-002-FUNC-001 |
| 빵 | F-BREAD-001 (+ F-BREAD-002, 003) | T-BREAD-001-FUNC-001, T-BREAD-001-FUNC-002 |
| 매장 | F-LOCATION-001 (+ F-LOCATION-002~004) | T-LOCATION-001-FUNC-001, 002, 003 |
| 검색 | F-SEARCH-001 (+ F-SEARCH-002~005) | T-SEARCH-001-FUNC-001, T-SEARCH-001-FUNC-002 |
| 문의 | F-INQUIRY-001 (+ F-INQUIRY-002~004) | T-INQUIRY-001-INT-001, T-INQUIRY-001-INT-002 |
| 외부 연동 API | F-API-001 (+ F-API-002~005) | T-API-001-REG-001 |
| 데이터 | F-DATA-001 (+ F-DATA-002, 003) | T-DATA-001-REG-001, T-DATA-001-REG-002 |

현재 상태: 기능 ID 54개 중 테스트가 있는 것은 10개(기존 ID)뿐이고, 테스트 ID 17개(pytest 70개 케이스)다 [확인]. 관리자 화면(F-ADMIN-001~007), 사이트맵, 홈, API 상세/필터, 문의 저장과 메일, 비게시 처리 같은 올릴 때 깨지기 쉬운 기능이 테스트 없이 남아 있다. 그래서 단계 0(7절)에서 먼저 테스트로 고정한다.

## 2. 현재 상태와 문제

### 2.1 현재와 목표

| 항목 | 현재 [확인] | 목표 (`notes/request.md`) |
|---|---|---|
| Python | 3.10.22 (`.venv`), 시스템에 3.12.10 설치됨 | 3.12 |
| Django | 4.0.10 | 6 |
| Wagtail | 2.16.3 | 8.1 |
| 주요 의존성 | django-taggit 2.1.0, django-modelcluster 5.3, django-treebeard 4.7.1, djangorestframework 3.15.1, django-filter 21.1, Pillow 9.5.0, django-debug-toolbar 3.8.1, django-dotenv 1.4.1, wagtailfontawesome 1.1.4, willow 1.4.1 | 각 버전이 호환 범위로 따라 올라간다 |
| DB | SQLite (`bakerydemodb`, git 무시) | 동일 |
| 테스트 | 70개 통과 (기준선 테스트, `.venv`) | 올린 뒤에도 그대로 통과 |
| git | 커밋 1개(`e6ce35a`), 태그 `legacy-start`. 작업물(`tests/`, `tools/`, `traceability/`, `notes/`, `AGENTS.md` 등)은 아직 커밋되지 않았다 | 단계 0에서 기준선 커밋 |

### 2.2 문제와 근본 원인

| 번호 | 문제 | 근본 원인 | 근거 |
|---|---|---|---|
| P1 | 한 번에 목표 버전으로 올릴 수 없다 | 호환 표에서 Wagtail 2.16은 Django 3.2/4.0, Python 3.7~3.10만 지원하고, Wagtail 8.1은 Django 5.2/6.0/6.1, Python 3.11~3.15만 지원한다. 두 범위가 겹치지 않는다. Django 6.0은 Python 3.12 이상이 필요하다 | [문서] [Upgrading Wagtail](https://docs.wagtail.org/en/stable/releases/upgrading.html), [Django 6.0 notes](https://docs.djangoproject.com/en/6.0/releases/6.0/) |
| P2 | 코드가 제거된 이름과 방식에 의존한다 | `wagtail.core.*`(3.0에서 이름 변경, 5.0에서 제거), 구형 패널(`StreamFieldPanel` 등, 5.0에서 제거), `wagtail.contrib.modeladmin`(6.0에서 제거), `wagtail.search.models.Query`(6.0에서 제거), `BASE_URL` 설정(5.0에서 제거), `StreamField`의 `use_json_field`(3.0에서 필요) | [문서] 각 버전 릴리스 노트 (3.3절) |
| P3 | 마이그레이션 파일이 제거될 모듈을 직접 가져온다 | 마이그레이션 8개 파일에 `wagtail.core.*` 참조가 206곳 있다. `wagtail.core`가 5.0에서 제거되면 빈 DB 마이그레이션이 실패한다 | [코드] [확인] |
| P4 | 올린 뒤에 기능이 그대로인지 확인할 수단이 부족하다 | 기능 54개 중 10개만 테스트가 있다. 그리고 테스트 환경이 구버전 fixture(`bakerydemo.json`)를 `loaddata`로 적재하는데, fixture가 쓰는 모델 이름(`wagtailsearch.query` 등)이 새 버전에서 달라질 수 있다 | [확인] 기능 대장, [코드] `tests/conftest.py`, fixture 모델 목록. 새 버전에서의 적재 실패는 [추측] |

### 2.3 영향받는 코드 (실측) [확인]

| 항목 | 규모 | 위치 | 바뀌는 시점 |
|---|---|---|---|
| `wagtail.core.*` 참조(마이그레이션 제외) | 10개 파일 14곳 | `urls.py`, `base/blocks.py`, `base/models.py`, `base/management/commands/load_initial_data.py`, `base/templatetags/navigation_tags.py`, `blog/models.py`, `breads/models.py`, `locations/models.py`, `search/views.py`, `settings/base.py`(INSTALLED_APPS의 `wagtail.core`) | 3.0에서 경고, 5.0에서 제거 |
| 구형 패널 클래스 호출 | 4개 파일 24곳 | `base`, `blog`, `breads`, `locations`의 `models.py` | 3.0 경고, 5.0 제거 |
| `wagtail.admin.edit_handlers` 가져오기 | 4개 파일 9곳 | 위와 같음 | 3.0 경고, 5.0 제거 |
| `StreamField(` (use_json_field 없음) | 4개 파일 7곳 | `base`(소개, 홈, 갤러리, 문의), `blog`, `breads`, `locations` | 3.0에서 인자 필요, 6.0에서 불필요 |
| 패널의 `classname="full"` | 5개 파일 20곳 | 위와 `blocks.py` | 4.0에서 지원 중단 |
| `BASE_URL` | 2개 파일 4곳 | `settings/dev.py`, `settings/production.py` | 3.0 경고, 5.0 제거 (`WAGTAILADMIN_BASE_URL`) |
| `wagtail.contrib.modeladmin` | `base/wagtail_hooks.py` 전체와 `settings/base.py` | 관리자 메뉴 "Bread Categories", "Bakery Misc" | 5.1 경고, 6.0 제거 |
| `wagtail.search.models.Query` | `search/views.py:6` | 검색어 기록 | 5.0에서 이동, 6.0에서 제거 |
| `serve_preview` 직접 정의 | `blog/models.py:200` | 블로그 목록 미리보기 | 4.0에서 미리보기 구조 변경 |
| `title` 패널 직접 구성 | `locations/models.py:166`부터 (`Page.content_panels`를 쓰지 않음) | 매장 편집 화면 | 5.0에서 슬러그 자동 생성 방식 변경 |
| `USE_L10N = True` | `settings/base.py:152` | 설정 | Django 5.0에서 제거 |
| `STATICFILES_STORAGE`, `DEFAULT_FILE_STORAGE` | `settings/production.py` | 운영 설정 | Django 5.1에서 제거 (`STORAGES`) |
| 마이그레이션의 `wagtail.core.*` | 8개 파일 206곳 | `base`, `blog`, `breads`, `locations`의 0001, 0002 또는 0003 | 5.0에서 제거 |
| `pkg_resources` 사용 외부 패키지 | `wagtailfontawesome` | 개발 환경 경고 | Python 3.12 가상환경에는 setuptools가 기본 설치되지 않는다 [추측] |
| 테스트 코드의 `wagtail.core.models` 가져오기 | `tests/conftest.py`, `tests/test_data.py` | 테스트 | 5.0에서 제거. 단계 0에서 버전 독립으로 바꾼다 |
| 운영 전용 | `Dockerfile`(python:3.9), `runtime.txt`(python-3.10.2), `Procfile`, `.travis.yml`, `docker-compose.yml`, `settings/production.py`(Elasticsearch 5 백엔드), `requirements/production.txt` | 배포 | 이 환경에서 실행할 수 없다 (Docker 없음) |

### 2.4 영향받는 기능 (체크리스트 ID)

| 영향 원인 | 영향받는 기능 ID |
|---|---|
| 패널, 모듈 이름, `edit_handlers`, `classname`, 슬러그 자동 생성 | F-ADMIN-002, F-ADMIN-006 (편집 화면, 페이지 추가) |
| `modeladmin` 제거 | F-ADMIN-003 (빵 분류, 기타 관리 메뉴), F-BREAD-001 (분류 수정 연계 X5) |
| `StreamField` JSON 변환과 본문 렌더링 | F-DATA-001, F-PAGE-004, F-HOME-004, F-PAGE-001, F-BLOG-005, F-BREAD-003, F-LOCATION-003, F-INQUIRY-004 |
| 검색 백엔드와 `Query`, 색인 갱신 방식(6.4 이후 지연 실행, 7.2 이후 별도 라이브러리) | F-SEARCH-001~005, F-API-002 (`?search=`) |
| 외부 연동 API 응답과 이미지/문서 API | F-API-001~005 |
| 사이트맵 (8.1에서 다국어 트리 포함) | F-PAGE-007 |
| 문의 양식 내부(제출 데이터 JSON, 메일 발송) | F-INQUIRY-001~004, F-ADMIN-004 |
| 날짜/시간 표기, 지역화 설정(`USE_L10N` 제거) | F-LOCATION-001, F-BLOG-006 |
| 비게시/보기 제한 처리, 리디렉트 | F-PAGE-005, F-ADMIN-007 |
| 마이그레이션 | F-DATA-001, F-DATA-003 |
| 라우팅 페이지 | F-BLOG-002, F-BLOG-003 |
| 템플릿 태그(`image`, `pageurl`), 렌더링 | 홈, 목록, 상세 화면 전체 (F-HOME-*, F-MENU-*, F-BREAD-*, F-LOCATION-*) |

## 3. 기술 제약과 조사 근거

### 3.1 호환 경로 (공식 호환 표 발췌) [문서]

출처: [Upgrading Wagtail, Compatible Django / Python versions](https://docs.wagtail.org/en/stable/releases/upgrading.html)

| Wagtail | Django | Python | 비고 |
|---|---|---|---|
| 2.16 (현재) | 3.2, 4.0 | 3.7~3.10 | |
| 3.0 | 3.2, 4.0 | 3.7~3.10 | |
| 4.0 | 3.2, 4.0, 4.1 | 3.7~3.10 | |
| 4.1 LTS | 3.2, 4.0, 4.1 | 3.7~3.11 | |
| 4.2 | 3.2, 4.0, 4.1 | 3.7~3.11 | |
| 5.0 | 3.2, 4.1, 4.2 | 3.7~3.11 | Django 4.0 지원 중단 |
| 5.1 | 3.2, 4.1, 4.2 | 3.8~3.11 | |
| 5.2 LTS | 3.2, 4.1, 4.2, 5.0 (5.0은 패치 릴리스에서 추가) | 3.8~3.12 | 처음으로 Python 3.12 지원 |
| 6.0, 6.1, 6.2 | 4.2, 5.0 | 3.8~3.12 | |
| 6.3 LTS | 4.2, 5.0, 5.1, 5.2 (5.2는 패치 릴리스에서 추가) | 3.9~3.13 | |
| 6.4 | 4.2, 5.0, 5.1, 5.2 | 3.9~3.13 | |
| 7.0 LTS, 7.1 | 4.2, 5.1, 5.2 | 3.9~3.13 | |
| 7.2 | 4.2, 5.1, 5.2, 6.0 | 3.10~3.14 | |
| 7.3 | 4.2, 5.2, 6.0 | 3.10~3.14 | |
| 7.4 LTS | 5.2, 6.0 | 3.10~3.14 | |
| 8.0 | 5.2, 6.0, 6.1 | 3.10~3.14 | |
| 8.1 (목표) | 5.2, 6.0, 6.1 | 3.11~3.15 | Python 3.10 지원 중단 |

Python과 Django 쪽 근거 [문서] ([Django 6.0 release notes](https://docs.djangoproject.com/en/6.0/releases/6.0/), [Django 폐기 일정](https://docs.djangoproject.com/en/6.0/internals/deprecation/)):
- Django 4.2.8 이상, 5.0, 5.1, 5.2, 6.0이 Python 3.12를 지원한다. Django 4.1은 3.12를 지원하지 않는다. Django 6.0은 Python 3.12 이상만 지원한다.
- SQLite 최소 버전: 4.2는 3.21.0, 5.0은 3.27.0, 5.1 이후는 3.31.0 (6.0 문서 기준).

### 3.2 공식 권장 사항 (이 로드맵의 설계 원칙) [문서]

출처: [Upgrading Wagtail](https://docs.wagtail.org/en/stable/releases/upgrading.html)

1. 여러 버전 뒤처졌더라도 feature 릴리스를 한 번에 하나씩 올린다. 문제가 생기면 어느 버전 때문인지 알 수 있고, 폐기 경고가 다음 버전에서 필요한 변경을 알려 주며, `makemigrations`가 한 번에 너무 많은 스키마 변경이 있으면 실패할 수 있기 때문이다.
2. Django와 Python 업그레이드는 Wagtail 업그레이드와 별도 단계로 한다.
3. 각 단계 전에 다음 버전의 릴리스 노트(특히 "upgrade considerations")와 호환 표를 읽고, 현재 버전에서 폐기 경고를 먼저 해결하며(`python -Wa manage.py test`, `PYTHONWARNINGS=always pytest`), DB를 백업한다.
4. 요구사항 파일의 `wagtail` 줄을 바꾸고, 설치하고, `makemigrations`, `migrate`를 실행하고, "upgrade considerations"의 코드 변경을 하고, 테스트한다.
5. 운영 환경에서는 `collectstatic`을 다시 실행한다.

이 로드맵은 1~4를 따른다. 3.5의 이유로 LTS만 건너뛰는 축약은 기본 설계에 넣지 않았고 결정 D5로 남겼다.

### 3.3 릴리스별 변경 중 이 프로젝트에 해당하는 것 [문서] + [코드]

출처: 각 [Wagtail 릴리스 노트](https://docs.wagtail.org/en/stable/releases/3.0.html) (3.0, 4.0, 4.1, 5.0, 5.1, 5.2, 6.0, 6.1, 6.2, 6.3, 6.4, 7.0, 7.1, 7.2, 8.0, 8.1을 조회했다). 4.2, 7.3, 패치 릴리스 노트는 조회하지 못했다.

| 버전 | 변경 | 이 프로젝트의 해당 위치 | 종류 | 단계 |
|---|---|---|---|---|
| 3.0 | `wagtail.core.*` 가 `wagtail.*` 로 이동 (`wagtail updatemodulepaths` 제공) | 2.3절 10개 파일 + 마이그레이션 8개 | 경고, 5.0에서 제거 | 1 |
| 3.0 | `wagtail.admin.edit_handlers` 가 `wagtail.admin.panels` 로 이동 | 4개 파일 | 경고, 5.0에서 제거 | 1 |
| 3.0 | `StreamFieldPanel`, `ImageChooserPanel`, `SnippetChooserPanel` 은 `FieldPanel` 로 대체. `PageChooserPanel` 은 옵션 없이 쓰면 `FieldPanel` 로 대체 | 24곳 | 경고, 5.0에서 제거 | 1 |
| 3.0 | `StreamField` 에 `use_json_field=True` 필요, 마이그레이션 생성과 적용 | 7곳 | 필수 | 1 |
| 3.0 | `BASE_URL` 은 `WAGTAILADMIN_BASE_URL` 로 | `dev.py`, `production.py` | 경고, 5.0에서 제거 | 1 |
| 3.0 | 문의 제출 `form_data` 가 JSON 필드로 변경, 이메일 주소 검증 추가 | 문의 양식 (fixture의 `wagtailforms.formsubmission` 1건) | 동작 변경 | 1 |
| 3.0 | SQLite JSON1 확장 필요 | DB | 필수 | 1 |
| 4.0 | 패널의 `classname="full"` 지원 중단 | 20곳 | 제거 | 1 |
| 4.0 | 미리보기 구조 변경, `serve()` 를 바꾸면 `serve_preview` 도 확인 | `blog/models.py:200` | 동작 변경 | 1 |
| 4.0 | 스니펫 URL 이름 변경 | `wagtailsnippets:` 사용처 없음 [확인] | 해당 없음 | 1 |
| 4.1 | 문의 양식: 같은 `clean_name` 중복 시 편집 검증 실패 | 문의 양식 | 동작 변경 | 1 |
| 4.1 | `django-taggit` 3.0 이상이 Django 4.1에 필요 (4.0 노트) | 의존성 | 필수 | 2 |
| 5.0 | 제거: `wagtail.core`, `edit_handlers`, 구형 패널 | 1단계에서 모두 정리돼 있어야 한다 | 제거 | 2 |
| 5.0 | `Query` 모델이 `wagtail.contrib.search_promotions.models` 로 이동. 기존 조회수는 `copy_daily_hits_from_wagtailsearch` 로 복사 | `search/views.py:6`, fixture의 `wagtailsearch.query` 3건 | 경고, 6.0에서 제거 | 2 |
| 5.0 | `BASE_URL` 제거 | 1단계에서 정리 | 제거 | 2 |
| 5.0 | `FieldPanel("title")` 이 슬러그 동기화를 맡지 않음. `TitleFieldPanel` 사용(5.0.2) | `locations/models.py:166` 부터 (`Page.content_panels` 를 쓰지 않는 유일한 곳) | 동작 변경 | 2 |
| 5.1 | `wagtail.contrib.modeladmin` 폐기 경고 | `base/wagtail_hooks.py` | 경고, 6.0에서 제거 | 2 (대체 방식 결정 반영) |
| 5.2 | 스니펫/ModelViewSet 주소 구조 변경 | 해당 없음(주소를 직접 쓰는 코드 없음) [확인: `wagtailsnippets:` 검색] | 해당 없음 | 2 |
| 6.0 | `wagtail.contrib.modeladmin` 제거 (외부 패키지 `wagtail-modeladmin`, 스니펫, 6.1의 `PageListingViewSet` 로 대체) | `base/wagtail_hooks.py`, `settings/base.py` | 제거 | 4 |
| 6.0 | `wagtail.search.models.Query` 제거. `search_promotions` 가 설치되어 있어야 불필요한 마이그레이션이 생기지 않는다 | `search/views.py`, `settings/base.py`(이미 설치됨 [확인]) | 제거 | 4 |
| 6.0 | `use_json_field` 는 효과 없음 (제거 가능) | 7곳 | 선택 | 4 |
| 6.0 | Elasticsearch 5, 6 백엔드 제거 | `production.py`, `requirements/production.txt`(elasticsearch 5.5.3) | 제거 (운영 전용) | 4 |
| 6.1 | 리치 텍스트 처리에서 html5lib 제거 | 리치 텍스트 필드(홈 홍보 문구, 문의 감사 문구, 푸터) | 동작 변경 | 4 |
| 6.4 | 검색 색인 갱신이 트랜잭션 종료 시점에 실행됨 (django-tasks). 테스트에서는 커밋 콜백 실행이 필요할 수 있다 | 검색, 테스트 factory | 동작 변경 | 5 |
| 6.4 | 이미지/문서 응답 헤더 변경 (보기 제한 문서는 캐시 금지) | 이미지, 문서 서빙 | 동작 변경 | 5 |
| 7.0 | 초안 저장 시 `full_clean()` 생략, 필수 검사 완화. 필요하면 `required_on_save=True` | 비게시 페이지 처리, 편집 화면 | 동작 변경 | 5 |
| 7.1 | `wagtail.telepath` 등 모듈 이동 | 프로젝트에서 직접 쓰지 않음 [확인: 검색] | 해당 없음 | 5 |
| 7.2 | 검색이 외부 라이브러리(Modelsearch)에 위임됨. Elasticsearch는 `update_index` 재실행 필요 | 검색(DB 백엔드) | 동작 변경 | 5 |
| 8.0 | 문서/이미지 API가 비공개 컬렉션 하위의 항목을 목록에 내지 않음 | F-API-003, F-API-004 (현재 데이터에 비공개 컬렉션 없음 [추측]) | 동작 변경 | 5 |
| 8.0 | AVIF/WebP 가 더 이상 PNG 로 변환되지 않음 | 이미지 렌더링 (데모 이미지는 jpg/png [코드]) | 동작 변경 | 5 |
| 8.1 | `WAGTAIL_I18N_ENABLED=True` 이면 사이트맵이 모든 언어 트리의 페이지를 포함하고 대체 링크를 추가 | `settings/base.py` (True) , F-PAGE-007 | 동작 변경 | 5 |
| 8.1 | 자동 리디렉트는 게시된 페이지를 이동하거나 이름을 바꿀 때만 생성 (`WAGTAILREDIRECTS_AUTO_CREATE='always'` 로 복원) | 리디렉트 앱 설치됨 | 동작 변경 | 5 |
| 8.1 | Wagtail v2 API 는 8.2부터 폐기 경고, 9.0 제거 예정 (8.1에서는 그대로) | `bakerydemo/api.py`, F-API-* | 예고 | 후속 (이 로드맵 범위 밖) |

Django 쪽 [문서] ([4.2](https://docs.djangoproject.com/en/5.2/releases/4.2/), [5.0](https://docs.djangoproject.com/en/5.2/releases/5.0/), [5.1](https://docs.djangoproject.com/en/5.2/releases/5.1/), [6.0](https://docs.djangoproject.com/en/6.0/releases/6.0/)):

| Django | 변경 | 이 프로젝트의 해당 위치 | 단계 |
|---|---|---|---|
| 4.2 | `STATICFILES_STORAGE`, `DEFAULT_FILE_STORAGE` 폐기, `STORAGES` 도입 | `settings/production.py` (운영 전용) | 2 (경고만), 4 (5.1 제거 대비) |
| 5.0 | `USE_L10N` 제거 (지역화는 항상 켜짐) | `settings/base.py:152` (현재 True 이므로 동작 동일) | 4 |
| 5.0 | `USE_TZ` 기본값 True | 이미 True 로 설정 [코드] | 없음 |
| 5.0 | 양식의 `{{ form }}` 기본 렌더링이 div 기반으로 | 문의 양식은 항목별 수동 렌더링 [코드] | 4 확인 |
| 5.1 | `STATICFILES_STORAGE`, `DEFAULT_FILE_STORAGE` 제거 | `production.py` | 4 |
| 6.0 | `DEFAULT_AUTO_FIELD` 기본값이 `BigAutoField` | 명시적으로 `AutoField` 지정 [코드] (유지) | 5 확인 |
| 6.0 | Python 3.12 이상 | 단계 3에서 충족 | 5 |
| 6.0 | 이메일 API 변경, JSON 직렬화기 끝 줄바꿈, 최소 asgiref 3.9.1 | 문의 메일, (fixture 재생성 시) | 5 확인 |

### 3.4 조사 도구와 한계

- 사용한 근거: Wagtail 공식 문서(릴리스 노트, 업그레이드 문서, 릴리스 일정), Django 공식 문서(릴리스 노트, 폐기 일정), PyPI 페이지(검색 결과 요약), 이 프로젝트의 코드와 테스트 실행 결과. 문서 조회는 웹 검색과 페이지 조회 에이전트로 했다. 이 환경에는 Wagtail/Django 전용 문서 MCP가 없다.
- 이 환경에서 실행하지 못한 것: Docker 기반 운영 구성, Elasticsearch, S3/GCS, Heroku 배포.

### 3.5 확인하지 못한 것 (착수 전에 확인할 [추측] 목록)

| 번호 | 내용 | 확인 시점과 방법 |
|---|---|---|
| U1 | `wagtail-modeladmin` 패키지가 Wagtail 7, 8과 호환되는지. 조사한 정보로는 2.1.0이 Wagtail 6.3까지 임시 지원이며 유지보수 모드라고 한다 ([PyPI](https://pypi.org/project/wagtail-modeladmin/)) | 결정 D3에서 사용. 단계 4 착수 전 PyPI/GitHub 확인 |
| U2 | `wagtailfontawesome` 의 최신 버전과 Wagtail 5 이상 호환. 조사 결과 최신은 1.2.1(2020년)로 보이며 FontAwesome 4.7을 포함하고 호환 정보가 없다. `pkg_resources` 를 쓰는 코드가 있다 [확인: `wagtail_hooks.py`] | 단계 2 착수 전. 대체(내장 아이콘 사용 또는 제거)를 결정 D3과 함께 정한다 |
| U3 | `django-dotenv` 1.4.1 이 Python 3.12/Django 6 에서 동작하는지 (페이지 조회가 권한 문제로 실패했다) | 단계 3, 5에서 실행으로 확인 |
| U4 | `django-debug-toolbar` 의 Django 6.0 지원 버전. 조사 결과 6.2.0이 Django 6.0 지원을 선언했다. Python 3.12 지원은 미확인 ([변경 이력](https://django-debug-toolbar.readthedocs.io/en/stable/changes.html)) | 단계 4(Django 5.2), 5(Django 6.0)에서 호환 버전 확인 |
| U5 | `pytest-django` 가 Django 6.0 에서 동작하는지 | 단계 5 Django 6.0 hop 에서 확인 |
| U6 | Wagtail 4.2, 7.3 릴리스 노트와 패치 릴리스의 변경 | 해당 hop 직전에 읽는다 (6.2절 H2) |
| U7 | 이미지가 없는 페이지, 12개 초과 쪽 나누기, 그룹 권한 사용자 등 체크리스트 6.2절의 미확인 항목 | 단계 0의 테스트 확장에서 처리 |
| U8 | fixture(`bakerydemo.json`)가 새 버전에서 `loaddata` 되는지 | 이 로드맵은 스냅샷 방식(7절 W0-4)으로 우회한다. fixture 재생성 여부는 결정 D6 |

## 4. 변경 대상과 변경하지 않을 대상

### 4.1 변경 대상

| 대상 | 변경 내용 | 단계 |
|---|---|---|
| `requirements/base.txt` | 버전 범위를 hop 마다 올린다 (Wagtail, Django, 의존 패키지) | 1~5 |
| `requirements/test.txt` | 필요한 경우만 (pytest-django 호환) | 5 |
| `bakerydemo/base/blocks.py`, `base/models.py`, `blog/models.py`, `breads/models.py`, `locations/models.py` | 모듈 경로, 패널, `use_json_field`, `classname`, `TitleFieldPanel` | 1, 2, 4 |
| `bakerydemo/base/wagtail_hooks.py` | `modeladmin` 을 대체 방식으로 교체 | 4 |
| `bakerydemo/search/views.py` | `Query` 가져오기 경로 | 2 |
| `bakerydemo/urls.py`, `base/templatetags/navigation_tags.py`, `base/management/commands/load_initial_data.py` | `wagtail.core` 경로 | 1 |
| `bakerydemo/settings/base.py`, `dev.py` | `INSTALLED_APPS`(`wagtail.core` -> `wagtail`), `USE_L10N` 제거, `BASE_URL` -> `WAGTAILADMIN_BASE_URL`, 필요한 설정 | 1, 4, 5 |
| `bakerydemo/*/migrations/` 의 8개 파일 | 가져오기 경로만 변경 (스키마 의미 변경 금지) | 1 |
| 새 마이그레이션 | `use_json_field` 변환 등 Wagtail 이 요구하는 것. 생성된 내용을 검토한 뒤 포함 | 1, 4, 5 |
| `runtime.txt` | Python 버전 | 3 |
| `settings/production.py`, `requirements/production.txt`, `Dockerfile`, `.travis.yml` | 운영 전용. 호환에 필요한 최소 변경만 하고 실행 검증은 하지 못한다 (결정 D6) | 3, 4, 5 |

### 4.2 변경하지 않을 대상

| 대상 | 이유 |
|---|---|
| `tests/`, `tests/golden/`, `traceability/` (기준선 이후) | 기능 보존의 기준이다. 변경은 사용자 승인과 10절 기록이 필요하다 (Q9) |
| `notes/request.md`, `notes/FEATURE_CHECKLIST.md` (명세) | 기능 명세는 임의로 바꾸지 않는다 |
| `bakerydemo/templates/`, `bakerydemo/static/` | 레거시 화면이 기준이다. 템플릿 태그가 호환되지 않아 깨질 때만 최소 수정한다 (해당 수정은 10절에 사유 기록) |
| `bakerydemo/base/fixtures/` | 레거시 데이터 원본이다. 재생성은 결정 D6 |
| 기존 마이그레이션의 스키마 의미 | 적용된 이력이다. 가져오기 경로만 바꾼다 |
| 데이터 파일 `bakerydemodb` | 작업 대상이 아니다. 직접 수정하거나 삭제하지 않는다 (AGENTS.md 4절) |
| 의심 동작(체크리스트 6.1절)의 수정 | 사용자 결정(D1) 전에는 고치지 않는다 |
| Wagtail v2 API 의 사용 방식(`bakerydemo/api.py`) | 8.1에서는 그대로 동작한다. v3 이전은 후속 과제다 |

### 4.3 기능 간 의존 관계 요약 (`deps.yml` + 체크리스트 5절)

- `settings/`, `base/`, `requirements/`, `tests/conftest.py`, `tests/helpers/`, `tests/golden/`, `pytest.ini` 가 바뀌면 영향 범위를 좁히지 않고 전체 회귀를 돌린다 (`deps.yml`의 `full_regression`). 버전 hop 은 항상 여기에 해당한다.
- 앱 단위 코드(`blog/`, `breads/`, `locations/`, `search/`) 와 해당 템플릿은 기능 도메인과 1:1이다 (`deps.yml`).
- 도메인을 넘는 연계(체크리스트 5절 X1~X14): 비게시 -> 목록/검색/API/사이트맵(X1), 문의 -> 제출 내역(X2), 사이트 레코드 -> API/사이트맵 주소(X12), 데이터 적재 -> 색인 -> 검색(X14).

## 5. 로드맵 개요

### 5.1 단계 한눈에 보기

착수 전에 단계 0(선행 게이트)을 끝내야 한다. 단계 0은 현대화가 아니라 안전장치 구축이므로 5개 단계에 넣지 않았다.

| 단계 | 이름 | 버전 변화 | hop 수 | 변경 위험 | 핵심 변경 | 검증 중점 |
|---|---|---|---|---|---|---|
| 0 | 선행 게이트 | 없음 | - | 낮음 | 기준 테스트 확장, 테스트 DB를 스냅샷 방식으로, 의존성 고정, 기준선 태그 | 70개 이상 통과, 확장한 기능 통과 |
| 1 | 구형 이름 정리와 데이터 형식 전환 | Wagtail 2.16 -> 3.0 -> 4.0 -> 4.1 LTS (Django 4.0, Python 3.10 유지) | 3 | 높음 (StreamField JSON 변환) | `wagtail.core`, 패널, `use_json_field`, `BASE_URL`, `classname` | F-DATA-001, F-PAGE-004, 관리자 화면 |
| 2 | 구형 인터페이스 제거 경계 통과 | Django 4.0 -> 4.1, Wagtail 4.1 -> 4.2 -> 5.0, Django 4.1 -> 4.2 LTS, Wagtail 5.0 -> 5.1 -> 5.2 LTS (Python 3.10 유지) | 6 | 중간 | `Query` 이동, `TitleFieldPanel`, taggit, 경고 0 확인 | F-SEARCH-*, F-ADMIN-002 |
| 3 | Python 3.12 전환 | Python 3.10 -> 3.12 (Wagtail 5.2 LTS, Django 4.2 LTS 유지) | 1 | 낮음~중간 | 새 가상환경, 의존 패키지 재설치 | 전체 회귀, 환경 문제 |
| 4 | modeladmin 제거 경계 통과 | Wagtail 5.2 -> 6.0 -> 6.1 -> 6.2 -> 6.3 LTS, Django 4.2 -> 5.2 LTS | 5 | 높음 (modeladmin 대체) | `modeladmin` 교체, `Query` 제거, Django 설정 정리 | F-ADMIN-003, F-BREAD-001, F-SEARCH-005 |
| 5 | 목표 버전 도달 | Wagtail 6.3 -> 6.4 -> 7.0 -> 7.1 -> 7.2 -> 7.3 -> 7.4 LTS, Django 5.2 -> 6.0, Wagtail 7.4 -> 8.0 -> 8.1 | 9 | 중간 (검색, 초안 저장, 사이트맵 동작 변경) | 동작 변경 대응, 최종 검증 | F-SEARCH-*, F-PAGE-005, F-PAGE-007, F-API-* |

### 5.2 순서의 근거 (의존 관계와 위험도)

1. 구형 이름을 가장 먼저 정리한다 (단계 1). 3.0에서 새 이름이 생기고 구형은 경고만 낸다. 지금 정리해 두면 5.0(제거)과 6.0(제거)에서 코드 변경이 거의 없다 [문서].
2. 데이터 형식 전환(StreamField JSON, 단계 1)을 앞쪽에 둔다. 데이터 손상 위험이 가장 큰 변경을 가장 이른 시점에 발견한다. 이 시점에는 변경 요소가 Wagtail 하나뿐이라 원인 추적이 쉽다.
3. Python은 Wagtail 5.2 LTS에서 올린다 (단계 3). 2.16~5.1은 Python 3.12를 지원하지 않고, 5.2 LTS부터 3.10과 3.12를 모두 지원한다 [문서]. Python 변경은 Wagtail/Django 변경과 분리하라는 공식 권고를 따른다. 3.12를 넘으면 Django 6.0(Python 3.12 이상)이 가능해진다.
4. Django는 호환이 열릴 때 따로 올린다: 4.0 -> 4.1 (Wagtail 5.0이 4.0을 지원하지 않는다), 4.1 -> 4.2 LTS (Wagtail 5.0 이상), 4.2 -> 5.2 LTS (Wagtail 6.3), 5.2 -> 6.0 (Wagtail 7.4) [문서].
5. `modeladmin` 제거(6.0)는 이 프로젝트에서 가장 큰 코드 변경이므로 단계 4 한 곳에 격리한다. 5.1부터 경고가 나오므로 대체 방식은 단계 2에서 결정해 둔다 (결정 D3).
6. 검색과 초안 저장의 동작 변경(6.4, 7.0, 7.2)은 마지막 단계에 둔다. 앞 단계들의 테스트 통과가 확보된 상태에서 동작 변경의 원인을 분리해 볼 수 있다.
7. 모든 단계는 단독으로 검증 가능하고, 끝에서 앱이 동작하는 상태다. 어느 단계에서 멈춰도 그 버전 조합으로 서비스할 수 있다 (단계 3 끝은 지원 중인 LTS 조합, 단계 4 끝도 LTS 조합이다).

### 5.3 단계 흐름

```
[단계 0 게이트] -> [단계 1] -> G1 -> [단계 2] -> G2 -> [단계 3] -> G3 -> [단계 4] -> G4 -> [단계 5] -> G5 -> 최종 검증(9절)
                    (각 G = 완료 조건 + 리뷰 PASS + 사용자 승인 + 태그)
```

단계 사이에 건너뛰기는 없다. 뒤 단계 작업은 앞 게이트가 닫히기 전에 시작하지 않는다.

## 6. 공통 절차 (모든 단계)

### 6.1 환경과 명령 규칙

- 명령은 `AGENTS.md` 규칙대로 한 줄에 하나씩 실행한다. 기본 가상환경은 `.venv`(Python 3.10, 단계 1~2)이고, 단계 3부터 `.venv-new`(Python 3.12)를 쓴다. 이 문서의 `PY`는 현재 단계의 가상환경 Python이다 (`.venv\Scripts\python.exe` 또는 `.venv-new\Scripts\python.exe`).
- 의존성 설치: `uv pip install --python <PY 경로> -r requirements/test.txt`
- 새 가상환경(단계 3): `uv venv --python 3.12 .venv-new` (`.gitignore`의 `.venv*/` 로 무시됨)
- 커밋과 태그는 사용자가 한다 (AGENTS.md 2절). 이 문서의 "태그"는 사용자가 커밋 후 붙이는 것을 뜻한다. 태그 이름 규칙: `baseline-0`, `hop-<번호>`(예: `hop-1-3.0`), `stage-<번호>-done`.

### 6.2 hop 절차 (버전 하나를 올릴 때마다 반복)

| 번호 | 작업 | 확인 |
|---|---|---|
| H1 | 시작 상태 확인: 직전 태그와 비교해 작업 트리가 깨끗하고, 전체 테스트가 통과한다 | `git status`, `PY -m pytest` 통과 (실패가 있으면 hop 을 시작하지 않는다) |
| H2 | 다음 버전의 릴리스 노트 "upgrade considerations" 를 읽고 3.3절 표와 대조한다. 표에 없던 항목이 있으면 10절 hop 기록에 추가한다 | 기록 |
| H3 | 현재 버전에서 폐기 경고를 켜고 실행해 프로젝트 코드가 일으키는 경고를 해결한다 | `PY -W always -m pytest` 의 경고 중 프로젝트 코드 발 0건 |
| H4 | DB 백업: 스냅샷 파일과 `bakerydemodb` 를 별도 폴더에 복사한다 (실제 DB 파일은 수정하지 않는다) | 복사본 존재 |
| H5 | `requirements/base.txt` 의 해당 줄만 바꾸고 설치한다 (예: `wagtail>=3.0,<3.1`). 한 hop 에서 Wagtail, Django, Python 중 하나만 바꾼다 | `PY -m pip check`, 버전 출력 |
| H6 | `PY manage.py check`, `PY manage.py makemigrations --check --dry-run` 으로 필요한 마이그레이션을 확인하고, 필요한 것만 생성해 내용을 읽는다 (예상 밖의 변경이 있으면 멈춘다). 스냅샷 DB 복사본에 `PY manage.py migrate` 를 적용한다 | 오류 없음, 생성된 마이그레이션 목록 기록. 기준선 시점에 이미 필요한 마이그레이션은 `blog 0004_alter_blogpagetag_tag` 하나다 (결정 D8, 이것은 hop 의 변경으로 세지 않는다) |
| H7 | 코드 변경: 해당 단계 표의 변경만 한다 (요청에 연결되지 않는 변경 금지). 변경을 앱 단위로 쪼개 하나씩 적용한다 | `git diff --stat` |
| H8 | 영향 범위 분석과 테스트: 6.3절을 따른다. 버전을 바꾼 직후와 hop 끝에는 전체 회귀를 돌린다 | 전체 통과 |
| H9 | 하네스: `PY tools/check_ids.py` 가 OK | OK |
| H10 | hop 기록(10절 양식 B)을 쓴다. 사용자가 커밋하고 태그 `hop-N-버전` 을 붙인다 | 기록, 태그 |

### 6.3 영향 범위 분석과 선별 실행

작업 전후에 같은 절차를 쓴다.

| 시점 | 절차 |
|---|---|
| 작업 전 | (1) 직전 태그를 기준으로 `git diff --name-only <직전 태그>` 가 비어 있는지 확인 (2) 이번 hop 의 변경 예정 파일을 4.1절 표에서 뽑아 기록 (3) `PY tools/select_tests.py <예정 파일들>` 로 영향 도메인을 미리 계산 |
| 작업 중 (코드 한 군데를 고칠 때마다) | `PY tools/select_tests.py` (인자 없이 실행하면 `git diff` 와 추적되지 않은 파일을 쓴다) 가 출력한 `-m "도메인 or 도메인"` 으로 `PY -m pytest -m "..."` 를 먼저 돌린다. 출력이 빈 줄이면 전체를 돌린다. `NONE` 이면 이 변경은 매핑된 기능에 영향이 없다고 판단하고 근거를 기록한다 |
| 직접 의존 | `deps.yml` 의 기능 -> 소스 경로 매핑 |
| 간접 의존 | 바꾼 코드를 쓰는 곳을 검색한다 (`git grep`). 템플릿 태그, 공용 모델(`base/`), 설정이 바뀌면 `full_regression` 규칙으로 전체를 돌린다. 체크리스트 5절의 연계(X1~X14)에 걸리면 연계의 주 기능 도메인을 추가로 돌린다 |
| 확정할 수 없을 때 | 전체 회귀 (`PY -m pytest`) |
| hop 끝, 단계 끝 | 항상 전체 회귀 |
| 작업 후 | `git diff --stat <직전 태그>` 와 위 절차로 실제 영향 범위를 다시 계산해, 작업 전 예상과 다르면 차이를 10절에 기록하고 추가 도메인을 돌린다 |

주의: `deps.yml` 에는 새로 생긴 경로(예: `wagtail_hooks.py` 교체로 생기는 파일)가 없을 수 있다. 새 파일은 `select_tests.py` 가 영향 없음(`NONE`)으로 판단할 수 있으므로, 새 파일을 만든 변경은 해당 기능의 도메인을 수동으로 돌리고 `deps.yml` 을 사용자 승인 후 갱신한다.

### 6.4 테스트 실패 시 처리 (기대값을 바꾸지 않는다)

1. 분류: 실패 출력을 읽고 아래 중 어느 것인지 정한다.

| 유형 | 예 | 처리 |
|---|---|---|
| 환경, 설치 | 패키지 충돌, 가져오기 오류 | 요구사항, 가상환경 수정. 코드 변경 전에 `pip check` |
| 마이그레이션 | 마이그레이션 적용 실패, 스키마 불일치 | 마이그레이션 오류 위치 확인. 데이터 손실 가능성이 있으면 멈추고 사용자에게 알린다 |
| 제거된 인터페이스 | 가져오기 오류, 속성 오류 | 릴리스 노트의 대체 방법을 적용 (코드만 수정) |
| 출력 차이 | 화면 문구, 순서, JSON 값이 다르다 | 5번 |
| 새로 드러난 기존 버그 | 체크리스트 6.1절의 의심 동작이 달라졌다 | 사용자 결정 D1 에 따른다 |

2. 최소 재현: 가장 작은 실패 테스트 하나로 줄이고 `PY -m pytest <노드 ID> -x` 로 반복한다.
3. 원인 추적: 직전 hop 태그와 `git diff` 로 비교하고, 해당 버전 릴리스 노트와 공식 문서를 확인한다. 분석 노트는 `analyze-cause` 스킬로 `notes/` 에 기록한다.
4. 수정: 앱 코드, 설정, 의존성 쪽에서 해결한다 (`fix-issue` 스킬). 수정 후 6.3절의 선별 실행으로 재검증하고 마지막에 전체 회귀를 돌린다.
5. 프레임워크가 의도적으로 동작을 바꿔서 레거시와 달라진 경우: 테스트와 기대값을 고치지 않는다. 다음 중 하나를 사용자가 정하게 한다. 가. 앱 코드로 레거시 동작을 복원한다. 나. 명세 변경을 승인받고(체크리스트와 `tests/`, `tests/golden/`, `traceability/` 갱신, 10절에 사유와 승인 기록) 진행한다. 승인 없이는 단계를 닫지 않는다.
6. 같은 실패를 3회 고쳐도 해소되지 않으면 멈추고 사용자에게 알린다 (접근 변경 여부는 사용자와 결정).

### 6.5 단계 완료 리뷰 (코드 리뷰 스킬 사용)

단계 완료 때마다 다음을 한다.

1. 입력 자료 준비: 이 단계의 10절 기록(테스트 실행 현황, Git Diff 요약, 변경 사유, 기능 보존 표, 잔여 위험).
2. `requesting-code-review` 스킬(`.claude/skills/requesting-code-review/SKILL.md`)을 호출한다. 입력에 이 단계의 기록 위치, 직전 태그, 완료 조건 목록, `notes/request.md` 를 넘긴다. 스킬은 AGENTS.md 4절(공통 기준), 5절(테스트 표준), 6절(ID 규칙)을 기준으로 변경분을 따로 검토한다. 필요하면 코드 리뷰 전용 슬래시 명령 `/code-review` 도 함께 쓴다.
3. 리뷰 점검 항목 (스킬 보고에 포함): 변경이 4.1절 범위 안에 있는지, 변경 금지 대상(4.2절)이 그대로인지, 테스트 기대값과 golden 이 그대로인지(Q9), 테스트 통과를 위해 명세를 바꾼 곳이 없는지, 직접 확인하지 못한 항목, 잔여 위험.
4. 리뷰 결과를 10절 양식 D 에 누적 기록한다. 지적 사항은 해결 또는 사용자 승인된 보류 여부를 적는다.
5. 판정이 PASS(지적 0건 또는 모두 해결/보류 승인)이고 완료 조건이 모두 충족되면 사용자가 게이트 승인 칸에 서명(승인 표시)하고 `stage-N-done` 태그를 붙인다. 그 전에는 다음 단계의 작업을 시작하지 않는다.

### 6.6 모든 단계에 공통인 보존 확인

- 단계 끝의 기능 보존 표(10절 양식 C)는 단계 0에서 고정한 모든 기능 ID 를 행으로 가진다. "통과", "실패", "미실행(사유)" 중 하나를 적는다. 미실행이 하나라도 있으면 완료 조건 미충족이다.
- 단계마다 8절에 적힌 "이 단계의 보존 핵심 기능" 은 hop 마다 최소 한 번 더 개별 실행해 눈으로 확인한다.

## 7. 단계 0: 착수 전 선행 게이트

### 7.1 목적

올리는 도중에 기능이 바뀌었는지 판별할 수 있는 상태를 만든다. 지금은 기능 54개 중 10개만 테스트가 있고, 테스트 환경이 새 버전에서 그대로 동작하지 않을 가능성이 높다 (2.2절 P4).

### 7.2 선행 조건

- 사용자 결정 D1, D2, D3, D4, D5, D6, D7 (11절). 결정 전에는 W0-2 의 일부(의심 동작, 신규 DOMAIN)를 진행하지 못한다.

### 7.3 해결 대상과 변경 범위

- 해결 대상: P4 (테스트 부족과 테스트 환경의 버전 의존).
- 변경 범위: `tests/`, `traceability/`, `tools/`(필요 시), `requirements/test.txt`(필요 시), 스냅샷 파일. 앱 코드와 설정은 변경하지 않는다.

### 7.4 작업 방법

| 번호 | 작업 | 방법과 근거 | 확인 |
|---|---|---|---|
| W0-1 | 결정 확정 | 11절 D1~D7 을 사용자가 정한다. 의심 동작 12건은 결정에 따라 행을 쓰거나 `xfail(strict=True)` 로 둔다 (AGENTS.md 5.3절) | 11절에 결정 기록 |
| W0-2 | 기준 테스트 확장 | `feature-tests` 스킬로 한 기능씩. 올릴 때 깨질 가능성이 큰 기능을 우선한다 (아래 표). 결과는 기존 70개 + 신규 | 표의 기능이 모두 레거시에서 통과 |
| W0-3 | 테스트의 버전 독립화 | `tests/conftest.py`, `tests/test_data.py` 가 `wagtail.core.models` 를 직접 가져온다 [코드]. `django.apps.apps.get_model("wagtailcore", "Page")` 처럼 앱 라벨로 모델을 얻도록 바꾼다 (앱 라벨 `wagtailcore` 는 새 버전에서도 유지된다 [추측: 확인 필요]). 이후 `tests/` 에서 버전 의존 이름이 없어야 한다 | `git grep -n "wagtail\.core" tests` 가 비어 있음 |
| W0-4 | 테스트 DB를 스냅샷 방식으로 | 레거시 상태에서 `loaddata` + `update_index` 직후의 DB 를 `tests/golden/baseline.sqlite3` 로 저장한다 (`tools/make_snapshot.py`, 기록은 `notes/001-baseline-infra.md`). 테스트 세션은 이 파일의 복사본을 열고 `migrate` 를 적용한 뒤 시작한다. 이렇게 하면 새 버전에서 구 fixture 의 모델 이름(`wagtailsearch.query` 등)이 맞지 않아 `loaddata` 가 실패하는 문제를 피하고, "기존 DB 가 마이그레이션 후에도 그대로"라는 F-DATA-001 의 실제 의미를 검증한다 | 기존 70개가 같은 결과로 통과, 스냅샷에는 렌디션 행이 없음 |
| W0-5 | 폐기 경고 인벤토리 | `PY -W always -m pytest` 의 레거시 경고 목록을 `notes/` 에 기록한다 (프로젝트 발 / 라이브러리 발 구분). 이후 단계의 경고 0 기준 | 기록 |
| W0-6 | 환경 고정 | 레거시 `pip freeze` 결과를 `notes/` 에 기록한다. 복구 절차 문서 | 기록 |
| W0-7 | 기준선 커밋과 태그 | 사용자가 작업물을 커밋하고 `baseline-0` 태그를 붙인다 (이후 `git diff` 의 기준) | 태그 존재, `git status` 깨끗 |

W0-2 우선 기능 (올릴 때의 위험 근거):

| 기능 ID | 올릴 때의 위험 | 근거 |
|---|---|---|
| F-ADMIN-001~004, F-ADMIN-006 | 패널 이름, `modeladmin` 제거, 슬러그 동작, 편집 화면 구조 | 3.3절 (3.0, 4.0, 5.0, 6.0) |
| F-API-002~005 | API 필터, 이미지/문서 API 동작 | 3.3절 (8.0) |
| F-PAGE-007 | 사이트맵 (8.1 다국어) | 3.3절 (8.1) |
| F-PAGE-004, F-HOME-004, F-PAGE-001 | StreamField JSON 변환 후 본문 렌더링 | 3.3절 (3.0) |
| F-PAGE-005, F-ADMIN-007 | 비게시, 보기 제한, 리디렉트 | 3.3절 (7.0, 8.1) |
| F-INQUIRY-002, F-INQUIRY-003, F-ADMIN-004 | 문의 데이터 형식, 메일, 제출 내역 | 3.3절 (3.0, 4.1, 8.1) |
| F-SEARCH-002, 004, 005 | 검색 백엔드, `Query` 이동, 색인 갱신 | 3.3절 (5.0, 6.0, 6.4, 7.2) |
| F-HOME-001, 003 | 홈 렌더링, 이미지 태그 | 템플릿 태그 호환 |
| F-BLOG-003, 004, 005 | 라우팅 페이지, 태그 | 3.3절 (4.0) |
| F-DATA-002, F-DATA-003 | 마이그레이션 | P3 |

신규 기능을 테스트로 만들 때 기능 ID 승인(D2), `traceability/` 갱신, `check_ids.py` OK 가 함께 필요하다.

### 7.5 예상 결과

- 기준선 태그 `baseline-0` 시점의 전체 테스트: 모두 통과. 통과하는 케이스 수는 기록(현재 70, 확장 후 N).
- `tests/` 가 Wagtail/Django 버전 이름에 의존하지 않는다.
- 테스트가 DB 스냅샷 복사본에 마이그레이션을 적용해서 시작한다.

### 7.6 완료 조건

| 번호 | 조건 | 측정 |
|---|---|---|
| G0-a | 7.4절의 W0-2 표 기능이 모두 테스트로 고정되어 레거시에서 통과 | `PY -m pytest` 전체 통과, 기능 보존 표(양식 C) 작성 |
| G0-b | 의심 동작 12건의 처리가 결정되고 테스트에 반영됨 | 11절 기록 |
| G0-c | `tests/` 에 `wagtail.core` 참조 없음 | `git grep` |
| G0-d | 스냅샷 방식으로 전체 테스트 통과 | `PY -m pytest` |
| G0-e | `check_ids.py` OK | `PY tools/check_ids.py` |
| G0-f | 폐기 경고 인벤토리와 `pip freeze` 기록 | 파일 존재 |
| G0-g | 리뷰 PASS, 기준선 태그 `baseline-0` | 10절 기록, 태그 |

## 8. 단계 상세

각 단계의 "보존 핵심 기능" 표에서 "테스트" 열은 `mapping.yml` 의 기존 테스트 ID 이고, "(단계 0 추가)" 는 7.4절 W0-2 에서 만들어질 테스트다 (ID 는 `feature-tests` 스킬이 부여).

### 8.1 단계 1: 구형 이름 정리와 데이터 형식 전환 (Wagtail 2.16 -> 4.1 LTS)

| 항목 | 내용 |
|---|---|
| 목적 | 구형 모듈 이름과 패널을 새 이름으로 바꾸고 StreamField 저장 형식을 JSON 으로 전환해, 5.0 제거 시점에 변경이 없도록 만든다. 데이터 손상 위험을 가장 먼저 확인한다 |
| 선행 조건 | 게이트 G0 통과 (`baseline-0` 태그), Django 4.0, Python 3.10 유지 |
| 해결 대상 | P2 중 `wagtail.core`, 구형 패널, `use_json_field`, `BASE_URL`, `classname="full"`. P3 중 마이그레이션 가져오기 경로 |
| 변경 범위 (변경) | 2.3절의 `wagtail.core` 10개 파일 14곳, 패널 24곳, `edit_handlers` 9곳, `StreamField` 7곳, `classname` 20곳, `BASE_URL` 4곳, `settings/base.py` INSTALLED_APPS, 마이그레이션 8개 파일의 가져오기 경로, 새 마이그레이션(`use_json_field`) |
| 변경 범위 (비변경) | 템플릿, 정적 파일, fixture, `tests/`, `traceability/`, Django 와 Python 버전 |

hop 구성 (H1~H10 반복):

| hop | 변경 | 코드 변경 | 근거 |
|---|---|---|---|
| 1-1 | Wagtail 2.16 -> 3.0 | (1) `wagtail updatemodulepaths --list`, `--diff` 로 변경 예정을 확인한 뒤 적용해 `wagtail.core.*` 를 새 경로로 바꾼다. 마이그레이션 파일이 바뀌는지 diff 로 확인 (2) `edit_handlers` -> `panels` (3) 구형 패널 -> `FieldPanel` (`PageChooserPanel` 은 옵션 없이 쓰므로 `FieldPanel`) (4) `StreamField(..., use_json_field=True)` 7곳과 `makemigrations`, `migrate` (5) `BASE_URL` -> `WAGTAILADMIN_BASE_URL` (6) INSTALLED_APPS 의 `wagtail.core` -> `wagtail` | [문서] 3.0 노트 |
| 1-2 | Wagtail 3.0 -> 4.0 | (1) `classname="full"` 제거 (2) 미리보기 확인: `blog/models.py:200` 의 `serve_preview` 가 동작하는지 (3) 4.0 릴리스 노트 확인 | [문서] 4.0 노트 |
| 1-3 | Wagtail 4.0 -> 4.1 LTS | 4.1 노트 확인 (문의 양식 `clean_name` 중복 검증). 코드 변경은 없을 것으로 예상 | [문서] 4.1 노트 |

작업 시 주의:
- `use_json_field` 마이그레이션은 데이터를 바꾼다. H4 의 백업 후 스냅샷 복사본에서 먼저 적용하고 건수와 본문을 비교한다.
- 새 마이그레이션 외에 기존 마이그레이션은 스키마 의미를 바꾸지 않는다.
- 3.0 hop 에서 `use_json_field` 와 이름 변경을 한꺼번에 적용하면 실패 원인 분리가 어렵다. 3.0 hop 안에서도 변경을 (이름 변경) -> 테스트 -> (패널) -> 테스트 -> (use_json_field + 마이그레이션) -> 테스트 순서로 쪼갠다.

예상 결과: Wagtail 4.1.x, Django 4.0.x, Python 3.10. 코드에 구형 이름이 없고 폐기 경고가 프로젝트 코드에서 0건. DB 스키마에 JSON 변환 마이그레이션이 추가됐고 기존 데이터가 그대로다.

보존 핵심 기능:

| 기능 ID | 이 단계의 위험 | 테스트 |
|---|---|---|
| F-DATA-001 | JSON 변환, 마이그레이션 | T-DATA-001-REG-001, T-DATA-001-REG-002 |
| F-PAGE-004, F-HOME-004, F-PAGE-001, F-BLOG-005, F-BREAD-003, F-LOCATION-003 | 본문 렌더링 | (단계 0 추가) |
| F-ADMIN-002, F-ADMIN-006 | 패널 변환 | (단계 0 추가) |
| F-INQUIRY-001~003, F-ADMIN-004 | 문의 데이터 형식 | T-INQUIRY-001-INT-001, T-INQUIRY-001-INT-002 + (단계 0 추가) |
| F-BLOG-002, F-BLOG-003 | 라우팅 페이지, 미리보기 | T-BLOG-002-FUNC-001 + (단계 0 추가) |
| F-MENU-001, F-MENU-002, F-BLOG-001, F-BREAD-001, F-LOCATION-001, F-SEARCH-001, F-API-001 | 전체 화면 회귀 | 기존 17개 테스트 ID |

관련 코드: 2.3절 파일 목록. 하네스: `PY -m pytest` (hop 끝 전체), 작업 중 `PY tools/select_tests.py` 출력을 사용한 `-m` 선별. 이 단계의 변경 파일은 `deps.yml` 의 `full_regression`(`base/`, `settings/`, `requirements/`)에 해당하므로 hop 마다 전체 회귀가 기본이다.

완료 조건:

| 번호 | 조건 | 측정 |
|---|---|---|
| S1-a | Wagtail 4.1.x, Django 4.0.x, Python 3.10.x | 버전 출력 |
| S1-b | 전체 테스트 통과 (실패 0, 미실행 0) | `PY -m pytest` |
| S1-c | 프로젝트 코드 발 폐기 경고 0 | `PY -W always -m pytest` |
| S1-d | 마이그레이션을 제외한 코드에 `wagtail.core`, `edit_handlers`, 구형 패널, `BASE_URL`, `classname="full"` 가 없다 | `git grep` |
| S1-e | `makemigrations --check --dry-run` 변경 없음, 스냅샷 복사본에 migrate 성공, 건수 불변 | 명령 출력, golden |
| S1-f | `tests/`, `traceability/` 변경 0 (Q9) | `git diff baseline-0 -- tests traceability` |
| S1-g | 리뷰 PASS, 게이트 승인, 태그 `stage-1-done` | 10절 |

위험과 대응: 데이터 변환 실패 시 스냅샷으로 복원하고 멈춘다. 렌더링 차이는 6.4절 5번 처리 (기대값 변경 금지). `updatemodulepaths` 가 마이그레이션을 바꾸는 범위는 diff 로 가져오기 경로 외 변경이 없는지 확인한다.

### 8.2 단계 2: 구형 인터페이스 제거 경계 통과 (Wagtail 4.1 -> 5.2 LTS, Django 4.0 -> 4.2 LTS)

| 항목 | 내용 |
|---|---|
| 목적 | 5.0의 제거 경계를 넘으면서 Django 를 4.2 LTS 까지 올리고, `Query` 이동과 `TitleFieldPanel` 같은 5.0 동작 변경을 처리한다. 단계 끝은 Python 3.12 를 지원하는 LTS 조합이다 |
| 선행 조건 | G1 통과, `stage-1-done` 태그. 결정 D3(modeladmin 대체 방식)과 U2(wagtailfontawesome 대체) 확인 |
| 해결 대상 | P2 중 `Query`, `TitleFieldPanel`, taggit. Django 4.0 -> 4.2 |
| 변경 범위 (변경) | `requirements/base.txt`, `search/views.py:6`, `locations/models.py:166` 부터의 `title` 패널, `settings/base.py`(Django 4.2 경고 대응), 의존 패키지 호환 버전(django-taggit 3.0 이상 등) |
| 변경 범위 (비변경) | `base/wagtail_hooks.py`(modeladmin 은 5.1 부터 경고만, 6.0 에서 제거되므로 단계 4에서 교체), 템플릿, 테스트, fixture |

hop 구성:

| hop | 변경 | 코드 변경 | 근거 |
|---|---|---|---|
| 2-1 | Django 4.0 -> 4.1 (Wagtail 4.1 유지) | django-taggit 3.0 이상으로 갱신, Django 4.1 폐기 경고 확인 | [문서] 4.0 노트(taggit), Django 4.1 노트 |
| 2-2 | Wagtail 4.1 -> 4.2 | 4.2 노트를 읽고 표에 없는 항목 기록 (U6) | 호환 표 |
| 2-3 | Wagtail 4.2 -> 5.0 | 1단계 정리가 됐는지 경고 0 확인. `search/views.py` 의 `Query` 를 `wagtail.contrib.search_promotions.models` 에서 가져오기. 이미 쌓인 검색어는 `copy_daily_hits_from_wagtailsearch` 로 복사 (스냅샷 복사본에서 시험). `locations/models.py` 의 `title` 패널을 `TitleFieldPanel` 로 | [문서] 5.0 노트 |
| 2-4 | Django 4.1 -> 4.2 LTS | Django 4.2 폐기 경고 해결 (`STATICFILES_STORAGE`, `DEFAULT_FILE_STORAGE` 는 운영 전용이라 경고만 확인) | [문서] Django 4.2 노트 |
| 2-5 | Wagtail 5.0 -> 5.1 | `modeladmin` 폐기 경고가 나오는 것을 확인 (단계 4에서 처리하므로 경고 허용 목록에 기록) | [문서] 5.1 노트 |
| 2-6 | Wagtail 5.1 -> 5.2 LTS | 5.2 노트 확인 | [문서] 5.2 노트 |

예상 결과: Wagtail 5.2.x, Django 4.2.x(4.2.8 이상), Python 3.10. 폐기 경고는 `modeladmin` 관련만 남는다 (허용 목록 기록).

보존 핵심 기능:

| 기능 ID | 이 단계의 위험 | 테스트 |
|---|---|---|
| F-SEARCH-001~005 | `Query` 이동, 조회수 복사 | T-SEARCH-001-FUNC-001, T-SEARCH-001-FUNC-002 + (단계 0 추가) |
| F-ADMIN-002, F-ADMIN-003 | `TitleFieldPanel`, 관리자 메뉴 경고 | (단계 0 추가) |
| F-DATA-001, F-DATA-003 | Django 4.2 스키마 영향 | T-DATA-001-REG-001, T-DATA-001-REG-002 |
| F-LOCATION-001, F-BLOG-006 | 지역화 | T-LOCATION-001-FUNC-001, 002, 003 |
| F-BLOG-002, F-BLOG-004 | taggit 갱신 | T-BLOG-002-FUNC-001 + (단계 0 추가) |
| F-MENU-001, F-BREAD-001, F-API-001, F-INQUIRY-001 | 전체 화면 회귀 | 기존 17개 테스트 ID |

관련 코드: `search/views.py`, `locations/models.py`, `requirements/base.txt`, `settings/base.py`. 하네스는 8.1절과 같다.

완료 조건:

| 번호 | 조건 | 측정 |
|---|---|---|
| S2-a | Wagtail 5.2.x, Django 4.2.8 이상, Python 3.10.x | 버전 출력 |
| S2-b | 전체 테스트 통과 | `PY -m pytest` |
| S2-c | 폐기 경고는 `modeladmin` 관련 허용 목록뿐이다 | `-W always` |
| S2-d | `search/views.py` 가 새 `Query` 경로를 쓰고 기존 조회수가 새 모델에 복사됐다 | 코드, 스냅샷 복사본 확인 |
| S2-e | Q9, `makemigrations --check`, 건수 불변 | 8.1 S1-e, S1-f 와 같음 |
| S2-f | 리뷰 PASS, 게이트 승인, 태그 `stage-2-done` | 10절 |

위험과 대응: `Query` 데이터 복사 누락(F-SEARCH-005)은 복사 전후 건수 비교. Django 4.2 SQLite 최소 버전(3.21.0) 문제 시 환경 확인.

### 8.3 단계 3: Python 3.12 전환 (Wagtail 5.2 LTS, Django 4.2 LTS 유지)

| 항목 | 내용 |
|---|---|
| 목적 | Wagtail, Django 를 바꾸지 않고 Python 만 3.12 로 올린다. 이후 Django 6.0(Python 3.12 이상)이 가능해진다 |
| 선행 조건 | G2 통과. Wagtail 5.2 LTS 와 Django 4.2.8 이상 (둘 다 Python 3.12 지원 [문서]) |
| 해결 대상 | P1 중 Python 축 |
| 변경 범위 (변경) | 새 가상환경 `.venv-new` (Python 3.12), 의존 패키지 재설치(Pillow 등 3.12 호환 버전), `runtime.txt`, 3.12 에서 깨지는 패키지 대응 (예: `wagtailfontawesome` 의 `pkg_resources`) |
| 변경 범위 (비변경) | 앱 코드, 설정(필요한 경우 제외), 테스트, fixture |

hop 구성:

| hop | 변경 | 작업 | 근거 |
|---|---|---|---|
| 3-1 | Python 3.10 -> 3.12 | (1) `uv venv --python 3.12 .venv-new` (2) 동일 버전 요구사항으로 설치. 설치 실패 패키지를 기록 (3) `pkg_resources`, `distutils` 관련 오류가 나는 패키지를 확인하고, 필요하면 setuptools 설치 또는 대체 (결정 D3 와 U2) (4) `runtime.txt` 를 3.12 로 (5) `.venv` 에서 하던 모든 명령을 `.venv-new` 로 | [문서] Python 지원 표 |

예상 결과: Python 3.12.x, Wagtail 5.2.x, Django 4.2.x, 모든 테스트가 같은 결과로 통과.

보존 핵심 기능: 환경 변경이므로 전체 기능이 대상이다. 특히 이미지 렌더링이 있는 화면(F-HOME-001, F-BREAD-003, F-LOCATION-003, F-PAGE-002)은 Pillow 갱신 영향이 있다. 기존 17개 테스트 ID 와 단계 0 추가 테스트 모두.

완료 조건:

| 번호 | 조건 | 측정 |
|---|---|---|
| S3-a | Python 3.12.x, Wagtail 5.2.x, Django 4.2.x | 버전 출력 |
| S3-b | `PY -m pip check` 충돌 0 | 명령 |
| S3-c | 전체 테스트 통과, 케이스 수 동일 | `PY -m pytest` |
| S3-d | 3.12 발 경고(`pkg_resources` 등)가 프로젝트 영향 범위에서 해소 또는 사유 기록 | `-W always` |
| S3-e | 리뷰 PASS, 게이트 승인, 태그 `stage-3-done` | 10절 |

위험과 대응: 패키지가 3.12 를 지원하지 않으면 해당 패키지의 대체나 제거를 사용자와 정한다. Pillow 신 버전으로 이미지 크기가 달라지면 6.4절 5번(기대값 변경 금지, 사용자 결정).

### 8.4 단계 4: modeladmin 제거 경계 통과 (Wagtail 5.2 -> 6.3 LTS, Django 4.2 -> 5.2 LTS)

| 항목 | 내용 |
|---|---|
| 목적 | 6.0 에서 제거되는 `modeladmin` 을 대체하고 `Query` 구형 경로 제거와 Django 5.x 제거 사항을 처리한다. 단계 끝은 Django 5.2 LTS + Wagtail 6.3 LTS 의 안정 조합이다 |
| 선행 조건 | G3 통과. 결정 D3(modeladmin 대체 방식), D7(관리자 주소 변경 허용), U1, U2, U4 확인 |
| 해결 대상 | P2 중 `modeladmin`, `Query` 제거, Django 5.0 / 5.1 제거 사항 |
| 변경 범위 (변경) | `base/wagtail_hooks.py`(대체 방식으로 교체), `settings/base.py`(`wagtail.contrib.modeladmin` 제거 또는 외부 패키지 추가, `USE_L10N` 제거), `use_json_field` 인자 제거(선택), `settings/production.py` 의 `STORAGES` 전환과 Elasticsearch 설정(운영 전용), `django-debug-toolbar` 호환 버전, 필요하면 `wagtailfontawesome` 처리 |
| 변경 범위 (비변경) | 템플릿, 테스트, fixture, 데이터 |

hop 구성:

| hop | 변경 | 코드 변경 | 근거 |
|---|---|---|---|
| 4-1 | Wagtail 5.2 -> 6.0 | `modeladmin` 대체 적용 (아래 선택지). `Query` 구형 경로가 남아 있지 않은지 확인. Elasticsearch 5 백엔드 설정(운영 전용)을 처리 | [문서] 6.0 노트 |
| 4-2 | Wagtail 6.0 -> 6.1 | 리치 텍스트 처리의 html5lib 제거 영향 확인 (홈 홍보 문구, 문의 감사 문구, 푸터 문구의 렌더링) | [문서] 6.1 노트 |
| 4-3 | Wagtail 6.1 -> 6.2 | 6.2 노트 확인 | [문서] 6.2 노트 |
| 4-4 | Wagtail 6.2 -> 6.3 LTS | 6.3 노트 확인 | [문서] 6.3 노트 |
| 4-5 | Django 4.2 -> 5.2 LTS (Wagtail 6.3 최신 패치) | Django 4.2 에서 폐기 경고 0 확인 후 전환. `USE_L10N` 제거, `STORAGES` 전환(운영 전용), `django-debug-toolbar` 호환 버전. Wagtail 6.3 이 Django 5.2 를 지원하는 것은 패치 릴리스부터이므로 최신 6.3.x 를 설치 | [문서] Django 5.0, 5.1, 5.2 노트, 호환 표 각주 |

`modeladmin` 대체 선택지 (결정 D3):

| 선택지 | 내용 | 장점 | 단점/위험 |
|---|---|---|---|
| A. 스니펫 뷰셋 (권장) | `BreadIngredient`, `BreadType`, `Country`, `People`, `FooterText` 는 이미 `@register_snippet` 으로 등록돼 있다 [코드]. 이 모델들을 `SnippetViewSet` 과 `SnippetViewSetGroup` 으로 묶어 "Bread Categories", "Bakery Misc" 메뉴를 재현한다 | Wagtail 공식 기능, 외부 패키지 호환 불확실성 없음 | 관리자 주소가 바뀐다 (D7). 목록 열(이름, 직함, 썸네일)과 필터를 뷰셋 설정으로 재현해야 한다. 7.0 이후 스니펫 사이드바 동작 변경(7.0 노트)에 맞춰 확인 |
| B. `wagtail-modeladmin` 외부 패키지 | 기존 코드를 거의 유지하고 가져오기 경로만 변경 | 변경이 작다 | 조사 결과 Wagtail 6.3까지 임시 지원이고 7, 8 호환 정보가 없으며 유지보수 모드다 (U1). 단계 5 에서 막힐 위험 |

예상 결과: Wagtail 6.3.x, Django 5.2.x, Python 3.12. `modeladmin` 사용 0. 관리자 메뉴에서 분류 데이터(재료, 종류, 원산지)와 기타(사람, 푸터)를 관리할 수 있다.

보존 핵심 기능:

| 기능 ID | 이 단계의 위험 | 테스트 |
|---|---|---|
| F-ADMIN-003 | 메뉴, 목록 화면, 필터 | (단계 0 추가, 화면 주소가 아니라 메뉴 항목과 기능으로 검증) |
| F-BREAD-001 | 분류 수정 반영(연계 X5) | T-BREAD-001-FUNC-001, 002 + (단계 0 추가) |
| F-SEARCH-001~005 | `Query` 구형 경로 제거 | T-SEARCH-001-FUNC-001, 002 + (단계 0 추가) |
| F-PAGE-003 | 리치 텍스트(푸터) | (단계 0 추가) |
| F-INQUIRY-001, 004, F-HOME-002 | 리치 텍스트(감사 문구, 홍보 문구) | T-INQUIRY-001-INT-001 + (단계 0 추가) |
| F-LOCATION-001, F-BLOG-006 | `USE_L10N` 제거, Django 5.x 지역화 | T-LOCATION-001-FUNC-001, 002, 003 |
| F-DATA-001, 003 | Django 5.2 | T-DATA-001-REG-001, T-DATA-001-REG-002 |
| 그 외 전 기능 | 회귀 | 전체 |

관련 코드: `base/wagtail_hooks.py`, `settings/base.py`, `search/views.py`, `settings/production.py`. 하네스: 6.3절. `base/wagtail_hooks.py` 와 `settings/` 는 `full_regression` 대상이므로 전체 회귀를 기본으로 한다. 교체로 새 파일이 생기면 해당 기능(F-ADMIN-003) 도메인을 수동으로 돌린다.

완료 조건:

| 번호 | 조건 | 측정 |
|---|---|---|
| S4-a | Wagtail 6.3.x, Django 5.2.x, Python 3.12 | 버전 출력 |
| S4-b | 전체 테스트 통과 | `PY -m pytest` |
| S4-c | 프로젝트 코드 발 폐기 경고 0 (허용 목록 없음) | `-W always` |
| S4-d | `modeladmin`, `USE_L10N` 이 코드에서 없음 | `git grep` |
| S4-e | F-ADMIN-003 의 메뉴 항목과 목록 화면이 같은 일을 한다 (주소 변경은 D7 결정에 따름) | 테스트, 수동 확인 기록 |
| S4-f | Q9, `makemigrations --check`, 건수 불변 | |
| S4-g | 리뷰 PASS, 게이트 승인, 태그 `stage-4-done` | 10절 |

위험과 대응: 목록 열, 필터 같은 관리자 부가 기능의 재현 범위는 D3 에서 합의한 범위까지만 한다. 합의 밖 기능이 사라지면 잔여 위험으로 기록한다.

### 8.5 단계 5: 목표 버전 도달 (Wagtail 6.3 -> 8.1, Django 5.2 -> 6.0)

| 항목 | 내용 |
|---|---|
| 목적 | 목표 버전(Wagtail 8.1, Django 6, Python 3.12)에 도달하고 6.4~8.1 의 동작 변경(검색 색인 지연 실행, 초안 저장, 검색 라이브러리, 사이트맵, API)에 대응한다 |
| 선행 조건 | G4 통과. U3, U4, U5 확인. 결정 D4(Django 6.0 또는 6.1) |
| 해결 대상 | P1 의 마지막 구간, 동작 변경 대응, Q1~Q14 충족 |
| 변경 범위 (변경) | `requirements/base.txt`, `requirements/test.txt`(pytest-django 호환), 동작 변경 대응 설정(`WAGTAILREDIRECTS_AUTO_CREATE` 등, 필요한 경우만), django-debug-toolbar, django-dotenv(문제 시) |
| 변경 범위 (비변경) | `tests/` 기대값, golden, 템플릿(호환에 필요한 경우 제외) |

hop 구성:

| hop | 변경 | 확인할 것 | 근거 |
|---|---|---|---|
| 5-1 | Wagtail 6.3 -> 6.4 | 검색 색인 갱신이 트랜잭션 종료 시점으로 바뀐다. 테스트가 색인을 기대하는 곳(검색, factory)이 깨지면 커밋 콜백 실행 방식(pytest-django 의 on_commit 콜백 캡처)으로 맞춘다. django-tasks 의존성이 추가됨. 이미지/문서 응답 헤더 변경 확인 | [문서] 6.4 노트 |
| 5-2 | Wagtail 6.4 -> 7.0 LTS | 초안 저장 시 검증 완화: 비게시 페이지 처리(F-PAGE-005)와 편집 화면 확인. `required_on_save` 필요 여부 판단 | [문서] 7.0 노트 |
| 5-3 | Wagtail 7.0 -> 7.1 | 7.1 노트 확인 | [문서] 7.1 노트 |
| 5-4 | Wagtail 7.1 -> 7.2 | 검색이 외부 라이브러리로 위임된다. 검색 결과 동일성(F-SEARCH-001~004) 확인, 필요하면 `update_index` 재실행 | [문서] 7.2 노트 |
| 5-5 | Wagtail 7.2 -> 7.3 | 7.3 노트를 읽고 표에 없는 항목 기록 (U6) | 호환 표 |
| 5-6 | Wagtail 7.3 -> 7.4 LTS | 7.4 노트 확인 | [문서] 7.4 노트 |
| 5-7 | Django 5.2 -> 6.0 | Python 3.12 이상(충족). 이메일 API, `DEFAULT_AUTO_FIELD` 명시 유지, `pytest-django`(U5), `django-debug-toolbar`(U4), `django-dotenv`(U3) 호환 확인 | [문서] Django 6.0 노트 |
| 5-8 | Wagtail 7.4 -> 8.0 | 문서/이미지 API 의 비공개 컬렉션 처리, AVIF/WebP 변환, 검색 설정 `INDEX` 는 해당 없음(DB 백엔드) 확인 | [문서] 8.0 노트 |
| 5-9 | Wagtail 8.0 -> 8.1 | 사이트맵(다국어 트리 포함) 결과를 F-PAGE-007 로 확인, `WAGTAILREDIRECTS_AUTO_CREATE` 동작 확인 | [문서] 8.1 노트 |

예상 결과: Wagtail 8.1.x, Django 6.0.x, Python 3.12.x. 전체 테스트 통과. 기준선 이후 `tests/`, `tests/golden/`, `traceability/` 변경 0.

보존 핵심 기능:

| 기능 ID | 이 단계의 위험 | 테스트 |
|---|---|---|
| F-SEARCH-001~005 | 색인 지연 실행(6.4), 검색 라이브러리(7.2) | T-SEARCH-001-FUNC-001, 002 + (단계 0 추가) |
| F-PAGE-005, F-ADMIN-002, F-ADMIN-007 | 초안 저장 검증(7.0), 리디렉트(8.1) | (단계 0 추가) |
| F-PAGE-007 | 사이트맵(8.1) | (단계 0 추가) |
| F-API-001~005 | API 변경(8.0) | T-API-001-REG-001 + (단계 0 추가) |
| F-INQUIRY-001~004 | 이메일(Django 6.0) | T-INQUIRY-001-INT-001, 002 + (단계 0 추가) |
| F-DATA-001, 003 | 마이그레이션 | T-DATA-001-REG-001, T-DATA-001-REG-002 |
| 그 외 전 기능 | 회귀 | 전체 |

관련 코드와 하네스: 변경이 주로 `requirements/` 이므로 hop 마다 전체 회귀(`full_regression`). 동작 변경 대응으로 코드를 고칠 때는 6.3절의 선별 실행을 먼저 쓰고 hop 끝에 전체 회귀를 돌린다.

완료 조건:

| 번호 | 조건 | 측정 |
|---|---|---|
| S5-a | Q1~Q3 (Python 3.12.x, Django 6.0.x, Wagtail 8.1.x) | 버전 출력 |
| S5-b | Q4~Q11 충족 | 1.2절 명령 |
| S5-c | Q12 기능 보존 100% (기능 보존 표에 미실행 0) | 10절 |
| S5-d | 리뷰 PASS, 게이트 승인, 태그 `stage-5-done` | 10절 |

위험과 대응: 색인 지연 실행(6.4)은 테스트 factory 의 설계에 영향이 있다. 5-1 hop 에서 실패하면 `AGENTS.md` 5.2절의 "색인 반영은 factory 책임" 규칙대로 factory 안에서 해결하고 테스트 본문은 바꾸지 않는다 (factory 는 `tests/` 이므로 변경이 필요하면 Q9 예외로 승인받고 기록).

## 9. 최종 검증

### 9.1 전체 기능 보존 검증

1. 최종 상태에서 `PY -m pytest` 전체와 `PY tools/check_ids.py` 를 실행한다.
2. 10절 양식 C 를 단계 0 의 모든 기능 ID 행으로 채운다 (통과 / 실패 / 미실행).
3. `git diff baseline-0 -- tests traceability` 가 비어 있음을 확인한다 (Q9).
4. 체크리스트의 의심 동작 12건이 결정(D1)대로인지 기록한다.
5. 수동 확인 목록 (자동화하지 않은 것): 좁은 화면 메뉴 버튼의 실제 열림(F-MENU-002), 관리자 화면의 쓰기 동작(저장, 게시, 이미지 업로드)을 대표 3건 이상.

### 9.2 영향 범위를 확정할 수 없는 변경

- 마지막 단계의 마지막 hop 과 최종 검증은 항상 전체 회귀다 (6.3절).
- 단계 중에 영향 범위를 확정하지 못한 변경이 있었다면 그 변경 건수와 전체 회귀 결과를 10절 최종 기록에 적는다.

### 9.3 최초 정의한 문제의 해결 여부

| 문제 | 해결 판정 기준 | 판정 |
|---|---|---|
| P1 한 번에 올릴 수 없었다 | 목표 버전 조합이 `pip check` 통과 상태로 설치되고 동작한다 (Q1~Q5) | 미판정 |
| P2 제거된 이름에 의존 | 구버전 흔적 0건 (Q13), 폐기 경고 0건 (Q10) | 미판정 |
| P3 마이그레이션이 제거될 모듈에 의존 | 빈 DB 와 스냅샷 DB 양쪽에서 마이그레이션 성공 (Q6, Q7) | 미판정 |
| P4 보존 확인 수단 부족 | 단계 0 에서 고정한 기능이 모두 통과 (Q12), 기대값 변경 0 (Q9) | 미판정 |

### 9.4 최종 산출물

- 최종 리뷰 기록(10절 양식 E), 잔여 위험 목록, 후속 과제(Wagtail v2 API 폐기 예고(8.2), 운영 환경 파일 실행 검증, fixture 재생성(D6)).

## 10. 기록 양식과 누적 기록

### 10.1 양식

작업할 때마다 아래 양식을 복사해 10.2절의 해당 단계 아래에 채운다. 한 단계의 기록은 시간순으로 아래에 이어 붙인다 (이전 기록은 지우지 않는다).

양식 A: 단계 착수 기록

```
#### 착수 기록 (단계 N)
- 날짜:
- 선행 조건 확인: [ ] 직전 게이트 통과(태그 stage-(N-1)-done)  [ ] 결정 사항 반영(D번호)  [ ] 백업 완료
- 기준 태그:
- 변경 예정 파일(4.1절 기준):
- 예상 영향 도메인(select_tests.py 출력):
- 시작 시점 전체 테스트 결과: (통과 N / 실패 N / 미실행 N)
```

양식 B: hop 기록

```
#### hop 기록 (단계 N, hop N-M, <변경 내용>)
- 날짜:
- 릴리스 노트에서 새로 찾은 항목(3.3절에 없던 것):
- 변경한 파일:
- 생성한 마이그레이션:
- 변경 사유 (파일/변경 단위):
- 영향 범위: 작업 전 예상 / 작업 후 실제 (git diff --stat 결과)
- 선별 실행: 명령과 결과
- 전체 회귀: 통과 N / 실패 N / 미실행 N (사유)
- 실패와 해결: (유형, 원인, 수정, 재검증 결과)
- 기대값/명세 변경 여부: 없음 / 있음 (사유와 사용자 승인)
- 태그:
```

양식 C: 기능 보존 표 (단계 끝, 최종)

```
| 기능 ID | 테스트 ID | 결과 (통과/실패/미실행) | 사유 또는 근거 |
|---|---|---|---|
```

양식 D: 코드 리뷰 기록

```
#### 리뷰 기록 (단계 N)
- 날짜:
- 입력 자료: (기록 위치, 직전 태그)
- 테스트 실행 현황: 통과 N / 실패 N / 미실행 N (미실행 사유)
- Git Diff 요약: (명령, 변경 파일 수, 추가/삭제 줄 수)
- 변경 사유 요약:
- 기능 보존 여부: (양식 C 결과 요약)
- 지적 사항: | 번호 | 내용 | 근거(파일:줄) | 처리(해결/보류 승인/미처리) |
- 직접 확인하지 못한 것(추측):
- 잔여 위험:
- 판정: PASS / FAIL
```

양식 E: 완료 조건 판정과 게이트

```
#### 완료 조건 판정 (단계 N)
| 번호 | 조건 | 측정 결과 | 충족 |
|---|---|---|---|
- 게이트 승인: 사용자 승인 (날짜, 태그 stage-N-done)
```

### 10.2 누적 기록

현재 상태: 단계 0 미착수. 결정 D1~D7은 권장안으로 확정됐다. 아래에 단계별로 이어 붙인다.

#### 결정 기록 (11절 D1~D7)

| 결정 | 내용 | 결정자와 날짜 |
|---|---|---|
| D1 | 의심 동작 12건은 현재 동작 유지. 관측값을 정상 기대로 쓰고 근거를 적는다. 버그 수정은 현대화 완료 후 별도 작업 | 2026-12-14, 사용자 (권장안 일괄 승인) |
| D2 | 신규 DOMAIN HOME, PAGE, ADMIN 승인 (glossary.yml, AGENTS.md 6절 반영) | 2026-12-14, 사용자 (권장안 일괄 승인) |
| D3 | modeladmin은 스니펫 뷰셋(SnippetViewSet, SnippetViewSetGroup)으로 대체. wagtailfontawesome는 대체 또는 제거 (단계 2 착수 전 U2 확인 후 확정) | 2026-12-14, 사용자 (권장안 일괄 승인) |
| D4 | Django 6.0 | 2026-12-14, 사용자 (권장안 일괄 승인) |
| D5 | 모든 feature 릴리스를 거친다 (hop 24개) | 2026-12-14, 사용자 (권장안 일괄 승인) |
| D6 | 운영 전용 파일은 호환에 필요한 최소 변경만 하고 실행 검증은 하지 못한 것으로 기록. 데모 fixture 재생성은 이번 범위 제외 | 2026-12-14, 사용자 (권장안 일괄 승인) |
| D7 | 관리자 화면 주소 변경 허용 (메뉴 항목과 기능 보존 기준) | 2026-12-14, 사용자 (권장안 일괄 승인) |
| D8 | 기준선 시점의 모델과 마이그레이션 불일치(`blog 0004_alter_blogpagetag_tag`, django-taggit 2.1.0)는 레거시의 기존 상태로 두고, hop 마다 새로 생긴 마이그레이션 목록으로 기록한다 | 2026-12-14, 사용자 (권장안) |
| D9 | 의심-2(빵 목록 쪽 이동 영역), 의심-6(영업시간 UTC 표기)도 현재 동작 유지로 테스트에 넣는다 | 2026-12-14, 사용자 (권장안) |
| D10 | 그룹 권한 사용자, 문서, 리디렉트 factory가 필요한 행은 레거시에서만 관측할 수 있으므로 단계 0에 넣는다 | 2026-12-14, 사용자 (권장안) |

#### 단계 0 (선행 게이트)

상태: 미착수

#### 단계 1 (Wagtail 2.16 -> 4.1 LTS)

상태: 미착수

#### 단계 2 (Wagtail 4.1 -> 5.2 LTS, Django 4.2 LTS)

상태: 미착수

#### 단계 3 (Python 3.12)

상태: 미착수

#### 단계 4 (Wagtail 6.3 LTS, Django 5.2 LTS)

상태: 미착수

#### 단계 5 (Wagtail 8.1, Django 6)

상태: 미착수

#### 최종 검증과 리뷰

상태: 미착수

## 11. 사용자 결정이 필요한 사항

| 번호 | 결정 | 권장 | 이유와 영향 |
|---|---|---|---|
| D1 | 체크리스트 6.1절의 의심 동작 12건(화요일/목요일 영업 판정, 공백 검색 500, 문의 오류 문구 등)을 "고친다"로 할지 "현재 동작 유지"로 할지 | 올리는 동안은 "현재 동작 유지", 버그 수정은 현대화가 끝난 뒤 별도 작업 | 올리면서 동작까지 바꾸면 차이의 원인을 분리할 수 없다. 단계 0 의 테스트 기대값이 이 결정에 달려 있다 (AGENTS.md 5.3절) |
| D2 | 신규 DOMAIN `HOME`, `PAGE`, `ADMIN` 승인 | 승인 | 승인 전에는 해당 기능의 테스트 ID 를 만들 수 없다 (체크리스트 7.1절) |
| D3 | `modeladmin` 대체 방식 (스니펫 뷰셋 / 외부 패키지) 과 `wagtailfontawesome` 처리 | 스니펫 뷰셋, wagtailfontawesome 는 대체 또는 제거 | 외부 패키지는 Wagtail 8.1 호환이 확인되지 않았다 (U1, U2) |
| D4 | Django 6.0 또는 6.1 | 6.0 | request.md 의 "Django 6". Wagtail 8.1 은 6.0과 6.1 을 모두 지원한다 [문서]. 6.1 메일 설정 변경(MAILERS)이 추가로 걸린다 |
| D5 | hop 축약 여부 (LTS 만 건너뛰기 vs 모든 feature 릴리스) | 모든 feature 릴리스 | 공식 권고는 한 번에 하나다 [문서]. 축약하면 hop 수는 줄지만(기본 설계 24개) 실패 원인 분리가 어려워진다 |
| D6 | 범위: 운영 전용 파일(`Dockerfile`, `Procfile`, `.travis.yml`, `production.py`, `requirements/production.txt`), 데모 fixture(`bakerydemo.json`) 재생성 | 운영 전용은 호환에 필요한 최소 변경만, fixture 는 이번 범위에서 제외 | 이 환경에서 실행 검증할 수 없다. fixture 는 새 버전 `loaddata` 가 실패할 수 있다 (U8) |
| D7 | 관리자 화면 주소 변경 허용 여부 (modeladmin 대체 시 `/admin/breads/country/` 같은 주소가 바뀐다) | 허용 (기능과 메뉴 항목 보존 기준) | 주소를 유지하려면 별도 리디렉트 설정이 필요하다 |

## 12. 이 문서를 쓰면서 확인하지 못한 것과 가정

- 위 계획은 공식 문서와 이 프로젝트의 코드를 근거로 했지만 실제 업그레이드를 실행해 보지는 않았다. 각 hop 에서 새 사실이 나오면 10절에 기록하고 3.3절 표를 갱신한다 (6.2절 H2).
- 단계 5 의 hop 수 9개와 총 24개 hop 은 호환 표의 릴리스를 모두 지나는 기본 설계이며 결정 D5 로 줄일 수 있다.
- 시간 추정은 하지 않았다. 각 hop 의 소요는 실패 횟수에 따라 달라지고 근거가 없기 때문이다.
