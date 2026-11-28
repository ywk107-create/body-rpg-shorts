# 몸속 RPG — 픽셀 인체 과학 쇼츠 제작 시스템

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
- `python make.py specs.json` 전체 렌더 / `python make.py specs.json E06 E07` 일부만
- 업로드 확정 후 `--commit` 붙여 다시 실행 → 이력·P1 시트 반영 (렌더만 할 땐 붙이지 않음)
- 결과: `out/<ID>/<ID>.mp4`, `contact.png`(확인은 이것 1장만), `upload.txt`(제목·캡션·해시태그·고정댓글)
- 명세서 예시는 `specs_sample.json` (E01 감기, E02 스쿼트, E03 마그네슘, E04 발목 1/2, E05 종이베임)

## 폴더
- `library.py` 연출·카테고리·BGM·효과음 태그 (데이터만)
- `selector.py` 명세서 → 진입 연출/전환/BGM 자동 선택, P1 시트 누적, 고정댓글 생성
- `engine/` 그림: `lib`(폰트·UI), `anim`(감기 장면·전환), `entry`(터널 3경로), `entries2`(진입 7종), `extras`(비교분할·아이템카드·P1시트·2부작엔딩·루프)
- `audio/synth.py` 칩튠 BGM 8곡·효과음 10종 합성 (자체 저작권) / `audio/mix.py` 교차페이드·덕킹
- `state_*.json` 업로드 이력·P1 능력치 (지우지 말 것)

## 명세서 규칙
- 필수: id, hero(virus|rod|cluster|pill|none), hook{banner,q1,q2,q3,dmg|pop,count}, category, title_ko, title_en, struct, events, cuts[{role, change}], stat_delta, sfx, reality_note, sources
- role: hook / entry / conflict / recovery / result / cliff — **BGM은 role로 자동 결정, 직접 지정 금지**
- 컷 선택 필드: time("DAY 3"), log([영문 1줄, 영문 2줄])
- 선택: status, next_en(2부작 다음편), item{name, en, evidence S|A|B|C, effects[[문구, ±1]], time}, compare[A, B], series{part, of}
- 화면 UI 텍스트는 영어(비트맵 폰트), 한국어는 캡션·고정댓글로
- reality_note·sources는 사람이 검수한 뒤에만 렌더

## 금지
- 8bit_sciences 프레임/스타일 프롬프트 사용, 실존 게임 UI 모방, 세포 인간형 의인화
- 치료·복용량 조언, 근거 등급 상향 과장
