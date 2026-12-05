# 인수인계 — 현재 상태 (2026-12-05)

새 세션은 이 파일 + `CLAUDE.md`만 읽고 시작. 지난 결정·설치 기록 전문은 `planning/history.md`(필요할 때만).
사용자는 작업마다 새 대화를 열고 "HANDOFF.md 읽고 ○편부터"로 시작한다. 끝나면 이 파일 갱신 → 커밋·푸시.

## 결정된 것 (요약)
- 채널 밀리도트, 유튜브 쇼츠 + 인스타 릴스. 편당 **40~80초**, 자막 1줄(약 22자), 마지막에 **댓글 참여 질문**
- 대본 `post`(유튜브 제목·설명·인스타 캡션·질문) 필수 → 작성 후 `humanize-korean`으로 한 번 다듬기
- 시리즈 7종: 병기 해부 / 원리 과학 / 그날의 기록 / 군대 공감 원리 / 방어망 시뮬레이션 / 최전방 지도 / 비교·랭킹
- 효과(파티클·카메라·색보정·날씨·슬로모)는 필요한 비트에만. 픽셀 실루엣 투박 OK, 조명·디테일은 중요
- **1차 10편 = 반응 테스트**(시리즈 고루 섞음) → 조회·좋아요·댓글·지속률 비교 후 잘 되는 시리즈 비중↑. 병기 해부가 1차에 없음 → 3D 준비 끝났으니 1편 추가할지 사용자와 결정
- 백령도 NLL은 개략선으로 표시(국방부 지도와 대조 필요)

## 1차 10편 (대본 `mil/specs/MD01~MD10.json`, 구성표 `planning/storyboards_01.md`)
| 편 | 주제 | 상태 |
|---|---|---|
| 1 | 사출좌석 (원리 과학) | 렌더 완료 — 장면 `kit_science` |
| 2 | 강선 (원리 과학) | 렌더 완료 — 장면 `kit_science` |
| 3 | 플레어 (방어망) | 렌더·사실 확인 완료 — 장면 `kit_3_4` |
| 4 | 공습경보 (방어망) | 렌더·사실 확인 완료 — 장면 `kit_3_4` (출처의 "2023년 개정"은 확인 안 돼 삭제) |
| 5 | 인천상륙작전 (그날의 기록) | 렌더 완료 — 장면 `kit_record` |
| 6 | 강릉 무장공비 (그날의 기록) | 렌더 완료 — 장면 `kit_record` |
| 7 | 백령도 (최전방 지도) | 렌더 완료 — `kit` geomap |
| 8 | 복무기간 (비교·랭킹) | 렌더 완료 — `kit` bars |
| 9 | 발열팩 (군대 공감 원리) | **다음** — 전용 그림 필요 |
| 10 | 인식표 (군대 공감 원리) | **다음** — 전용 그림 필요 |

업로드 전 재확인할 사실은 각 대본 `sources`·`note`에 있음.

## 다음 할 일
1. 9·10편 대본 + 전용 장면(`mil/kit_9_10.py` 등) → 렌더
2. 병기 해부 1편 추가 여부 결정 (K9 예시 W01 또는 K2 — 3D 샷 있음)
3. 채널 인트로, 썸네일/커버 생성기

## 3D 장비 샷 (완료, `out/shots` + `../milidot_out/shots`)
- 기존 `assets_bpy.py`: k9_hook·k9_cut·k9_load·k9_scoot, tel, vls
- 지상 `assets_ground.py`: k2_hook·k2_front·k2_drive, k1_hook·k1_drive, k21_hook·k21_ramp, chunmoo_hook·chunmoo_fire, k808_hook·k808_drive, radar_hook·radar_scan
- 해상 `assets_sea.py`: ddg_sail·ddg_hook·ddg_vls, sub_hook·sub_dive·sub_surface, lph_hook·lph_heli
- 항공 `assets_air.py`: fa50_hook·fa50_fly·fa50_takeoff, kf21_hook·kf21_front, surion_hook·surion_land, msl_fly·msl_launch·msl_cut
- 대본에서 쓰려면 그 샷을 그리는 장면이 `mil/scenes.py`에 등록돼 있어야 함(현재 K9·TEL·VLS만). 새 장비 장면은 편 만들 때 추가
- GPU RTX 2060 → `MIL_GPU=OPTIX`, 10샷 약 5분. 렌더 로그는 `<출력폴더>/bpy.log`
