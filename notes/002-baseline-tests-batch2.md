# 002 baseline tests batch 2: 남은 기능의 기준 테스트 (ROADMAP 단계 0, W0-2)

## 결과

- 레거시(Wagtail 2.16, Django 4.0)에서 전체 269개 통과, `check_ids.py` OK. 이전 133개에서 136개 늘었다.
- 기능 53개에 테스트가 있다. 체크리스트의 54개 중 F-PAGE-009(개발 모드 전용 경로, 우선순위 낮음)만 테스트가 없다.
- 앱 코드, 설정, 기존 테스트의 기대값, `tests/golden/`은 바꾸지 않았다.

## 추가한 부품 (재사용 가능한 것이 없어 새로 만들었다)

| 부품 | 사유 |
|---|---|
| `tests/factories/`: `blog.py`, `bread.py`, `location.py`, `media.py`, `base.py`(표준 페이지, 푸터, 보기 제한), `sequence.py`, `_common.py` | 경계값, 누락, 상태 변경 케이스는 L1만으로 만들 수 없다 (AGENTS.md 5.2). 일련번호는 테스트마다 0에서 시작한다 (conftest의 autouse fixture) |
| `tests/helpers/pages.py` 확장: `update_page`, `keep_live_children`, `get_people`, `delete_row`, `move_image` | L1 데이터의 상태를 테스트 안에서만 바꾼다 (롤백) |
| `tests/helpers/search.py`: `result_rows`, `query_model` | 검색 결과 파싱, 검색어 기록 모델의 앱 라벨이 버전에 따라 달라질 수 있어 두 라벨을 시도한다 (추측, 올릴 때 확인) |
| `tests/helpers/db.py`: `migrate_empty_db` | 빈 DB 마이그레이션을 별도 프로세스에서 검증한다 |

factory 시그니처의 예외: `make_view_restriction(page=)`, `make_collection(name=)`, `make_footer_text(body=)`는 부모 페이지가 아닌 대상을 받는다. `make_location_page(lat_long=)`는 형식 검증을 거치지 않고 값을 넣을 수 있다 (의심-4 재현용).

## 결정 D1 적용 (의심 동작은 현재 동작 유지)

관측값을 정상 기대로 쓰고 케이스 이름에 `suspect-N`을 붙였다.

| 의심 | 테스트 | 고정한 현재 동작 |
|---|---|---|
| 3 | T-LOCATION-004-FUNC-001 | 화요일, 목요일 낮은 영업시간 안인데도 closed |
| 4 | T-LOCATION-003-FUNC-002 | 쉼표 없는 좌표는 500 |
| 5 | T-LOCATION-004-FUNC-002 | 휴무 표시가 있어도 시간이 맞으면 open |
| 7 | T-SEARCH-001-FUNC-003 | `yeast bread` 두 단어 검색은 0건 |
| 8 | T-SEARCH-002-FUNC-001 | 공백만 입력하면 500 |
| 9 | T-SEARCH-002-FUNC-001 | `query` 파라미터는 검색어로 인식되지 않음 |
| 11 | T-INQUIRY-002-INT-001 | 이름과 본문의 오류 문구는 화면에 나오지 않음 |
| 12 | T-PAGE-004-FUNC-001 | 이미지 설명, 출처가 없으면 ` - `만 남음 |

쓰지 않은 의심: 의심-2(빵 목록 쪽 이동 영역의 표시 조건과 링크 형식), 의심-6(영업시간 표기의 UTC 문구). 다음 묶음에서 다룰지 정한다.

## 새로 알게 된 것

- 모델과 마이그레이션이 레거시 환경에서 일치하지 않는다. `makemigrations --dry-run`이 `blog 0004_alter_blogpagetag_tag`(django-taggit 2.1.0의 `tag` 필드 변경)를 만든다. 체크리스트 F-DATA-003의 "모델 변경 없음은 새 마이그레이션이 없다"는 추측이었고 틀렸다. 그래서 이 행은 쓰지 않았다. 사용자 판단이 필요하다: 이 불일치는 레거시의 기존 상태이므로 그대로 두고 업그레이드 hop 마다 "새 마이그레이션 목록"으로 기록하는 것을 권장한다.
- 검색 입력 이름은 `q`다 (`query`가 아님). 체크리스트 F-PAGE-008의 검색 화면 제목 행(`Search results`/`Search`)은 잘못된 파라미터로 확인한 값이라 쓰지 않았다.
- 빵 상세의 재료 순서는 정해져 있지 않다 (id 순). 테스트는 이름 집합으로 비교한다.
- 푸터 문구는 서식 때문에 태그를 지운 텍스트로 비교한다 (`Copyright <b>The Wagtail Bakery</b>, 2019. ...`).

## 쓰지 않은 행 (이유)

| 기능 | 행 | 이유 |
|---|---|---|
| F-DATA-002 | 빈 DB에 1회 실행 | 테스트 DB가 이미 적재된 스냅샷이라 재실행(경계)만 검증했다. `load_initial_data`는 `wagtail.core`를 가져오므로 업그레이드 때 코드 수정이 필요하다 (이 테스트가 잡는다) |
| F-DATA-003 | 모델과 마이그레이션 일치 | 위 새로 알게 된 것 |
| F-PAGE-005 | 다시 게시 후 메뉴, 홈 추천 연계 | 메뉴와 홈 추천에서의 비게시는 T-MENU-003, T-HOME-003으로 따로 검증 |
| F-PAGE-007 | 비게시 페이지의 사이트맵 제외 | 미확인 [추측] |
| F-PAGE-008 | 검색 화면 제목 | 위 새로 알게 된 것 |
| F-PAGE-009 | 개발 모드 전용 경로 | 우선순위 낮음, 운영 기능 아님 |
| F-ADMIN-001 | 그룹 권한 사용자, 틀린 비밀번호 | `login_as`와 사용자 factory(accounts) 필요 |
| F-API-004 | 문서 1건 추가 후 항목 이름 | 문서 factory 필요 |
| F-ADMIN-005, 007 | 이미지 업로드, 리디렉트 등록 후 이동 | 쓰기 동작, 리디렉트 factory 필요 |
| F-HOME-001, 003 | 링크 대상 비게시, 섹션 대상이 자식 없는 유형 | 미확인 [추측] |
| F-LOCATION-003 | 주소 비움 | 미확인 [추측] |
| F-BREAD-001 | 원산지 줄바꿈 값의 화면 표시 | 미확인 [추측] |
| F-INQUIRY-002 | 항목 최대 길이 | 미확인 [추측] |
| F-INQUIRY-004 | 양식 항목 1개 제거 | 양식 필드 factory 필요 |

## 변조 확인

돌리지 않았다. 별표 후보와 잡아야 할 테스트: 영업시간 비교 `lte`/`gte`를 `lt`/`gt`로 바꾸기(T-LOCATION-004-FUNC-001의 edge 행), 빵 쪽 크기 12를 바꾸기(T-BREAD-002-FUNC-002), 검색 쪽 크기 10을 바꾸기(T-SEARCH-003-FUNC-001), 블로그 소개 단어 수 15를 바꾸기(T-BLOG-006-FUNC-001), 홈 추천 섹션 슬라이스 4를 바꾸기(T-HOME-003-FUNC-001). 승인 후 스크래치 사본에서만 돌린다.

## 후속: 사용자 결정 반영 (D8, D9, D10)

- D8: 마이그레이션 불일치는 그대로 두었다. ROADMAP H6에 "기준선에서 이미 필요한 마이그레이션은 blog 0004 하나"라고 적었다.
- D9: 의심-2는 T-BREAD-002-FUNC-003, 004, 의심-6은 T-LOCATION-004-FUNC-003으로 현재 동작을 고정했다.
- D10: 그룹 권한 사용자(`make_user(groups=...)`, L1 그룹 Editors), 문서(`make_document`), 리디렉트(`make_redirect`) factory를 추가하고 T-ADMIN-001-FUNC-002/003, T-ADMIN-007-FUNC-002, T-API-004-FUNC-002를 만들었다. 로그인은 `client.force_login(user)`로 하므로 `login_as` fixture는 만들지 않았다 (사용자 factory와 `force_login`으로 충분하다).
- 전체 281개 통과. 쓰지 않은 행 표에서 위 항목은 해결됐다. 남은 쓰지 않은 행은 미확인 [추측]이거나 쓰기 동작(이미지 업로드), 양식 필드 factory가 필요한 행이다.
