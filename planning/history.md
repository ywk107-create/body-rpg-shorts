# 작업 기록 (2026-12-05 이전 HANDOFF 원문, 참고용 — 평소엔 읽지 않음)

# 인수인계 (2026-12-05, 폰 채팅 → 집 PC Claude Code)

새 세션은 이 파일 → `CLAUDE.md` → `planning/storyboards_01.md` 순서로 읽고 시작한다.
- **용어**: 편 하나의 JSON 파일(`mil/specs/<ID>.json`)은 "대본"이라 부른다 (구 "명세서"). 사용자에게 설명은 한국어로 쉽게.
- **세션 운영**: 사용자는 작업 단위마다 새 대화를 열고 "HANDOFF.md 읽고 ○편부터"로 시작한다. 작업이 끝나면 이 파일을 갱신하고 커밋·푸시까지 해 둘 것.
- **GitHub**: 코드·대본·문서·지도 데이터만 올린다. 영상·렌더 결과(`out/`)와 내려받은 원본 데이터는 올리지 않는다.

## 1. 지금까지 결정된 것
- **채널**: 밀리도트 (mil-dot 조준선 + 픽셀 도트). 한국인 대상 군사 쇼츠, 유튜브 쇼츠 + 인스타 릴스
  - 핸들 후보 순서: `@milidot` → `@milidot.kr` → `@milidot_pixel` (웹 검색상 중복 없음, 앱에서 최종 확인 필요)
- **방향**: "몸속 RPG"(인체, 영어)는 중단. 엔진만 참고용
- **목소리/TTS 없음.** 설명은 그림·라벨·숫자 애니메이션·화살표·번호 콜아웃으로. 자막은 장면당 1줄(약 22자)
- **길이**: 편당 40~80초 (2026-12-05 변경, 내용에 맞게 자연스럽게. 이전 기준 25~30초·6~7장면은 폐기)
- **참여 요소**: 마지막에 시청자 질문("당신은 몇 개월 했나요?" 류)을 넣는 방식 사용자 호평 → 가능한 편마다 넣기
- **업로드 글**: 대본 `post`(유튜브 설명·인스타 캡션·고정댓글)를 편마다 작성 → upload.txt에 들어감. 작성 후 `humanize-korean` 스킬로 한 번 다듬기 (MD08은 변경 0%, 그대로 통과)
- **제작 순서**: 장면 구성표 번호 순이 아니라 공통 부품을 재사용하는 순서로 (8 → 7·5·6 지도편 → 1·2·3·9 전용 그림편). 업로드 순서는 별개
- **모델**: 새 장면·장비 그림 코드는 Opus, 기존 장면으로 대본 작성·렌더·글 작성은 Sonnet
- **효과는 필요한 장면에만** (파티클·카메라·색보정·날씨·슬로모를 비트별 선택)
- 실루엣이 투박한 건 OK (픽셀이니까). 퀄리티(조명·디테일)는 중요
- **시리즈 7종**: 병기 해부 / 원리 과학 / 그날의 기록 / 군대 공감 원리 / 방어망 시뮬레이션 / 최전방 지도 / 비교·랭킹
- **그날의 기록**: 추모 톤, 아카이브 색보정, 게임 요소·점수 연출 금지
- **보안·중립**: 공개 자료만, 작전·배치·비공개 제원 금지, 정치 논평 금지, 공식 채널 오인 표현 금지 (보안 판단은 사용자가 직접 함)
- 대본은 10편 단위로 작성 → 일괄 렌더
- **1차 10편 = 반응 테스트**: 시리즈를 고루 섞은 10편(storyboards_01)을 올려 조회수·좋아요·댓글·시청 지속률을 비교 → 반응 좋은 시리즈 비중을 높인다. 10편 모두 2D라 3D 장비 제작과 무관하게 진행 가능. 단 "병기 해부"가 1차에 없음(1번 사출좌석은 원리 과학으로 분류) → 3D 장비가 준비되면 병기 해부 1편(K9 예시 W01 또는 K2)을 테스트에 추가할지 사용자와 결정

## 2. 저장소에 있는 것
| 경로 | 내용 |
|---|---|
| `mil/assets_bpy.py` | Blender(bpy) 장비 3D 샷 → 픽셀화 (K9, TEL, VLS) + 공용 도우미. `MIL_GPU=OPTIX` 등, 미리보기 `MIL_ENGINE=WORKBENCH`, 샷당 1장 확인 `MIL_PREVIEW=1`(지상 장비) |
| `mil/assets_ground.py` | 묶음 A 지상 장비 3D (K2·K1A1·K21·천무·차륜형 장갑차·레이더 차량, 샷 13개). assets_bpy 실행 시 자동 합류 |
| `mil/assets_sea.py` | 묶음 B 해상 장비 3D (이지스 구축함·잠수함·독도함급+헬기, 샷 8개). 물 평면은 `sea()`, 항해는 물결 무늬 흐름으로 표현. 조명 프리셋 `sea`(바래지 않게 낮춘 낮)·`dusk` 추가 |
| `mil/ui.py` | 270x480 픽셀 UI (지도, 궤적, 콜아웃, 게이지, 타이틀카드, 한글 자막) → ×4 출력 |
| `mil/fx.py` | 선택형 효과: grade / weather / particles / camera / slowmo |
| `mil/episodes.py` | 예시 2편 M01(미사일 방어), W01(K9 15초 3발). `python mil/episodes.py all` |
| `audio/` | 칩튠 BGM 8곡 + 효과음(폭발·발사·레이더·락온 포함) 자체 합성 |
| `planning/topics.csv` | 주제 313개 (시리즈·우선순위·공개 출처·주의 열) |
| `planning/storyboards_01.md` | **1차 10편 장면 구성표 (숫자 출처 재확인 완료)** |
| `engine/`, `make.py`, `check.py`, `selector.py` | 구 인체 엔진 (대본→검수→렌더 파이프라인 구조 참고용) |

`out/`은 .gitignore라 PC에서 새로 렌더해야 함. Blender는 `.venv-bpy`(파이썬 3.13 + bpy 5.3, 이 PC에 설치됨, git 제외)로 실행:
`$env:MIL_GPU="OPTIX"; .venv-bpy\Scripts\python mil/assets_bpy.py "k2_*,k21_ramp" out/shots` (샷 이름 쉼표 구분, `접두어*`, `all`)

## 3. 온라인 문서 (Claude 앱에서 열림)
- 장면 구성표 문서: https://claude.ai/artifact/3qzWevq97uUd6UtT6FKqLm (`planning/storyboards_01.md`와 같은 내용)
  - 백령도 NLL 선: 표시하기로 결정 (2026-12-05). 로컬 md에 반영, 온라인 문서는 아직 이전 내용
- 주제 목록 시트: "픽셀 밀리터리 쇼츠 주제 목록" (`planning/topics.csv`와 같은 내용)

## 4. 다음 할 일 (순서대로)
1. ~~밀리터리 대본 파이프라인~~ **완료 (2026-12-05)**: `mil/make.py`, `mil/check.py`, `mil/scenes.py`(장면 등록부), 대본은 `mil/specs/<ID>.json` (형식은 check.py 맨 위). 시험 대본 `mil/specs/_T00.json` 렌더 확인. 검수 항목 5번(자막 1줄·출처·그날의 기록 게임 요소)도 이미 포함
2. **장면 라이브러리** (진행 중): 범용 장면은 `mil/kit.py`(args로 내용 지정, beat의 `title`로 챕터 카드 자동). 완료: bars·calendar·stamp·bignum·geomap(실제 해안선 `mil/data/korea_land.json`, Natural Earth)·seascape → **8편 MD08(복무기간), 7편 MD07(백령도, NLL 개략선), 5편 MD05(인천상륙작전), 6편 MD06(강릉 무장공비) 렌더 완료**. '그날의 기록'용 장면은 `mil/kit_record.py`(tide 조수 단면·clock 시계+물높이·nightcoast 밤 해안 택시·ridges 산 수색 D+·memorial 국화), geomap에 areas(영역 칠하기)·scatter(점 퍼짐), calendar에 seq(여러 달 넘김), seascape에 fleet(함대) 추가. 5·6편 업로드 전 재확인할 사실은 각 대본 sources 참고. **1편 MD01(사출좌석)·2편 MD02(강선) 렌더 완료** — 원리 과학 전용 장면 `mil/kit_science.py`(cockpit 조종석 1인칭·eject 사출 단계 측면·alt_split 고공/저공·chute 낙하산, muzzle 총구·barrel 총열 단면·bullet 총알 회전·flight 회전 유무 비교·tops 팽이·target 표적지 탄착군). 1편은 '0.1초' 같은 초 단위 수치를 공개 출처마다 달라 넣지 않음('눈 깜짝할 사이'). **3편 MD03(플레어)·4편 MD04(공습경보) 렌더 완료** — 전용 장면 `mil/kit_3_4.py`(dogfight 측면 공중전: 추격·플레어·회피·하늘 꼬리, seeker 미사일 열화상 시점·조준 사각형·가짜 구분, flare_cut 플레어 단면·온도계 비교 / siren 거리+사이렌 탑, wave 파형 그래프, alert_split 경계 vs 공습, shelter 건물·지하철 단면 대피, road 탑뷰 우측 정차, phone 픽셀 폰 앱→대피소 지도). 항공기는 2D(묶음 C 3D 샷 불필요). 업로드 전 재확인 사실은 각 대본 sources + 4편: 경계경보=음성 방송·공습경보 파상음 1분(2023 개정), 운전 중 우측 정차 후 도보 대피, 안전디딤돌 대피소 메뉴. 다음은 전용 그림편 9·10. 대본 ID는 MD01~MD10(장면 구성표 번호). 3D 샷은 `../milidot_out/shots`에서 `out/shots`로 복사해 둠(bpy 없이 사용 가능).
   새 장면 함수는 `mil/scenes.py`의 SCENES에 등록. 기존 예시 장면은 챕터 카드 문구·번호가 코드에 박혀 있으므로, 새 장면은 제목·번호를 대본에서 받도록 만들 것. storyboards_01의 10편에 필요한 장면 함수 (사출좌석 단면, 강선 단면, 열화상 화면, 사이렌 파형 그래프, 서해 지도, 막대 그래프, 발열팩 단면, 인식표 클로즈업 등)
3. 10편 대본 JSON 작성 → 일괄 렌더 → 콘택트시트 PNG로 확인
4. 채널 인트로 모션그래픽, 썸네일/커버 생성기
5. 검수기에 추가: 자막 1줄 초과, 출처 없음, "그날의 기록"에 게임 요소 사용 차단

## 4-1. 장비 3D 일괄 제작 (2026-12-05 사용자 결정: 자주 나오는 장비만 미리, 나머지는 편 만들 때)
**Opus로 진행.** 카테고리별로 대화를 나눈다 (한 대화 = 한 묶음, 끝나면 이 표 갱신·커밋·푸시).
| 묶음 | 장비 (topics.csv 등장 횟수) | 상태 |
|---|---|---|
| 0. 준비 | Blender 모듈(bpy) 설치 + K9 샷 1개 재렌더로 GPU 동작 확인 | **완료** (2026-12-05) 3.13 venv, OPTIX 동작, 기존 K9와 동일 |
| A. 지상 | K2 전차(6) · K1 계열(3) · K21 장갑차(2) · 천무(2) · 차륜형 장갑차(2) · 레이더 차량(2) | **완료** (2026-12-05) `mil/assets_ground.py`. 샷: k2_hook(선회+사격)·k2_front(정면)·k2_drive(주행+자세제어), k1_hook·k1_drive(K1A1), k21_hook·k21_ramp(후방 램프 개방·내부), chunmoo_hook(발사대 전개)·chunmoo_fire(야간 3발), k808_hook·k808_drive(8륜), radar_hook(안테나 전개)·radar_scan(야간 회전) |
| B. 해상 | 이지스 구축함(3) · 잠수함(3) · 독도함(2) | **완료** (2026-12-05) `mil/assets_sea.py` (축척 1/10, 물결 평면+항적). 샷: ddg_sail(항해)·ddg_hook(선회+함포)·ddg_vls(야간 수직발사, anchors ign·tail·uptake), sub_hook(부상 상태+마스트 상승)·sub_dive(잠항)·sub_surface(석양 부상, anchors breach), lph_hook(독도함급 선회)·lph_heli(갑판 헬기 이륙) |
| C. 항공·미사일 | FA-50(3) · KF-21(2) · 수리온(2) · 미사일 범용(3) | **완료** (2026-12-05) `mil/assets_air.py` (1단위=1m, 비행 샷 배경 투명). 샷: fa50_hook(여명 선회)·fa50_fly(측면 통과)·fa50_takeoff(활주로 이륙), kf21_hook(후방 선회)·kf21_front(정면 접근), surion_hook(제자리 비행)·surion_land(착륙+하강풍 먼지), msl_fly(연기 궤적 비행)·msl_launch(야간 수직 발사, anchors ign·tail)·msl_cut(분해도: anchors seeker·guide·warhead·motor). 국가 표식 없음, 미사일은 일반형. 시트 `out/shots/contact_air.png`, 10샷 GPU 약 5분 |
| 이미 있음 | K9(5) · 수직발사대(3) · 이동식발사대 + 묶음 A 13샷 + 묶음 B 8샷 + 묶음 C 10샷 | `out/shots`, `../milidot_out/shots` |
- **bpy 설치 (완료됨, 다른 PC용 참고)**: 이 PC 파이썬은 3.14뿐(`py -0`). PyPI `bpy`가 지원하는 파이썬 버전을 먼저 확인(`pip index versions bpy` 또는 PyPI 페이지) → 맞는 버전 파이썬을 따로 설치하고 그 파이썬으로 venv(`.venv-bpy`, .gitignore에 추가) → `pip install bpy`. 기존 3.14는 2D 렌더용으로 그대로 둔다
- 그래픽카드: **NVIDIA RTX 2060 → `MIL_GPU=OPTIX`** (안 되면 `CUDA`, 장치 없으면 자동 CPU). 지상 13샷 전체 GPU 렌더 약 7분 (OPTIX). 확인용 시트 `out/shots/contact_ground.png`·`contact_sea.png`(해상 8샷 렌더 약 4분). 출력 폴더는 코드가 절대경로로 바꿈(예전엔 상대경로면 `C:out`에 저장되는 버그). 미리보기는 `MIL_ENGINE=WORKBENCH`
- 제작 방식: `mil/assets_ground.py` 패턴(공용 `run()`·`orbit()`·`tracked()`·`wheels()`)을 따라 묶음별 새 파일(`assets_sea.py`, `assets_air.py`)을 만들고 assets_bpy 맨 아래 `SHOTS.update`에 추가. 원형은 `build_k9`·`k9_shot`·`SHOTS` 패턴, `build_<장비>()` + 기본 샷 2~3개(측면 회전·정면 클로즈업·이동). 실루엣 투박 OK, 조명·디테일은 중요. 공개된 외형만, 내부는 개념도 수준
- 확인: 샷마다 프레임 1장씩 모은 콘택트시트 PNG 1장만 본다. 완성 샷은 `../milidot_out/shots/`에도 복사

## 5. 렌더 소요 참고
- 2D 위주 편: 수 분 / Blender 장비 샷 포함 편: CPU 기준 샷당 수 분~수십 분 (GPU면 크게 단축)
