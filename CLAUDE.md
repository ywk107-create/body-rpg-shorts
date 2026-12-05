# 픽셀 밀리터리 쇼츠 제작 시스템 — 채널명 "밀리도트" (구 몸속 RPG)

> **새 세션은 `HANDOFF.md`부터 읽는다.** 1차 10편 장면 구성표: `planning/storyboards_01.md`. 목소리/TTS 없음, 자막 1줄.

> **2026-11 방향 전환: 한국인 대상 군사 채널.** 신규 작업은 `mil/` 기준. 인체(몸속 RPG) 엔진은 참고용으로만 유지.
> - `mil/assets_bpy.py`: Blender(bpy)로 장비 3D 샷 렌더 → `out/shots/<샷>/` + anchors.json
>   - 집 PC: `pip install bpy` 된 파이썬으로 실행. 그래픽카드 쓰려면 `MIL_GPU=OPTIX`(엔비디아 RTX) / `CUDA` / `HIP`(AMD) / `METAL`(맥). 빠른 미리보기는 `MIL_ENGINE=WORKBENCH`
> - `mil/ui.py`: 270x480 픽셀 그래픽(고정 팔레트 픽셀화, 지도, 궤적, 콜아웃, 게이지, 챕터 카드, 한글 자막) → 4배 출력
> - `mil/episodes.py`: 예시 M01(미사일 방어 시뮬레이션), W01(K9 해부). `python mil/episodes.py all`
> - **군사 편 제작**: 명세서 `mil/specs/<ID>.json` (형식: `mil/check.py` 맨 위) → `python mil/make.py --check` 검수만 / `python mil/make.py [파일…]` 검수 후 렌더. 장면 목록은 `python mil/scenes.py`. 아래 "제작 명령"·"명세서 규칙"은 구 인체 채널용
> - 시리즈: 병기 해부 / 방어망 시뮬레이션 / 그날의 기록(실제 사건, 추모 톤·게임요소 금지) / 최전방 지도
> - **보안·중립 원칙**: 공개 자료(국방백서·국방부/합참·방사청·제조사·언론)만. 작전계획·대응절차·부대배치·비공개 제원 금지. 정치 논평 금지, 논쟁 사건은 공식 발표+출처만. 공식 채널 오인 표현·군 상징 사용 금지.

## 원칙 (토큰 절약의 핵심)
- **에피소드 = JSON 명세서 1개.** 그림·음악·전환·BGM은 엔진이 결정론적으로 생성한다. 에피소드 작업 중 엔진 코드를 읽거나 고치지 않는다.
- 연출 목록이 필요하면 코드 대신 `python selector.py --catalog` 또는 `library.py`만 본다 (짧음).
- 렌더 결과 확인은 **콘택트시트 PNG 1장**만 본다. 영상 프레임을 여러 장 읽지 않는다 (이미지는 토큰이 크다).
- 에피소드는 **10개 단위로 명세서를 한 번에** 작성 → 일괄 렌더. 편마다 세션을 새로 열지 않는다.
- 편 사이에 `/clear`. 이 파일은 짧게 유지한다.

## 모델 분업
| 작업 | 모델 |
|---|---|
| 주제 목록 → 명세서 JSON 작성, 렌더 실행, 고정댓글·캡션 확인 | **Sonnet** |
| 새 진입 연출/장면 코드 추가, 엔진 버그 수정, 새 카테고리 과학 검수, 2~3부작 기획 | **Opus** |
| (선택) 한/영 캡션 번역, 해시태그 | Haiku |

## 제작 명령
- `python check.py specs.json` 검수만 / `python make.py specs.json [E06 E07]` 검수 후 렌더 (오류 있으면 렌더 안 함)
- 업로드 확정 후 `--commit` 붙여 다시 실행 → 이력·P1 시트 반영
- 결과: `out/<ID>/<ID>.mp4`, `contact.png`(확인은 이것 1장만), `upload.txt`(영어 제목·캡션·고정댓글·스크립트 + 한국어 참고), `check.txt`
- 예시: `specs.json` (E01 감기, E02 스쿼트, E04 발목 1/2, E06 4시간 수면)

## 폴더
- `library.py` 연출·카테고리·BGM·효과음 태그 (데이터만)
- `selector.py` 명세서 → 진입 연출/전환/BGM 자동 선택, P1 시트 누적, 고정댓글 생성
- `engine/` 그림: `scenes`(도입·본문 장면), `hudx`(HP·상태이상·한글 자막, Galmuri 폰트 OFL), `lib`(폰트·UI), `anim`(감기 장면·전환), `entry`(터널 3경로), `entries2`(진입 7종), `extras`(비교분할·아이템카드·P1시트·2부작엔딩·루프)
- `audio/synth.py` 칩튠 BGM 8곡·효과음 10종 합성 (자체 저작권) / `audio/mix.py` 교차페이드·덕킹
- `state_*.json` 업로드 이력·P1 능력치 (지우지 말 것)

## 명세서 규칙 (비트 구조)
- 필수: id, category, region(leg|arm|ankle|nose|brain|skin…), hero(virus|rod|cluster|none), title_ko, title_en, struct, events, stat_delta, beats[], reality_note, reality_note_en, sources
- **대상: 영어권.** beats[]: {scene, say(영어 설명 ≤3줄), hl(강조어), hp, status[], time} + 선택 say_ko/hl_ko(한국어 참고용)
  - 첫 비트 = 도입(hook_*), 두 번째 = "entry"(진입 연출 자동 선택), 마지막 = sheet 또는 cliff
  - say는 "무엇이 → 왜 → 그래서" 인과 설명. 길이는 읽기 시간(영어 3.2단어/초)으로 자동 계산
  - hp가 깎이면 반드시 status 표시 (SORE, FATIGUE, INFECTED, FEVER, SPRAIN, SWELL, FOCUS-, REGEN, PUMP)
- 장면 목록: `engine/scenes.py`의 SCENES 마지막 블록만 본다 (장면별 허용 부위 포함)
- 선택: banner, compare[A,B], series{part,of}, next_en, item{...}, regen_base(tissue|fascicle|leg)
- BGM·효과음·전환은 자동. 직접 지정 금지
- 검수기가 막는 것: 제목 키워드↔부위 불일치(스쿼트인데 팔 등), 장면↔부위 불일치, 20~30초 밖, 자막 3줄 초과, 출처 없음
- reality_note·sources는 사람이 검수한 뒤에만 렌더

## 금지
- 8bit_sciences 프레임/스타일 프롬프트 사용, 실존 게임 UI 모방, 세포 인간형 의인화
- 치료·복용량 조언, 근거 등급 상향 과장
