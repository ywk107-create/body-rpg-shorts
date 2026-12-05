# 밀리도트 — 픽셀아트 군사 쇼츠 (한국어, 목소리 없음, 자막 1줄)

새 세션은 `HANDOFF.md`(현재 상태·다음 할 일)부터. 사용자 설명은 한국어로 쉽게.

## 제작
- 편 하나 = 대본 `mil/specs/<ID>.json` (형식: `mil/check.py` 맨 위, 예시 `MD08.json`)
- `python mil/make.py --check` 검수만 / `python mil/make.py <대본>` 검수 후 렌더 → `out/<ID>/`(mp4·contact.png·upload.txt), `../milidot_out/episodes/<ID>/`에 자동 복사
- 장면 목록: `python mil/scenes.py` (장면 코드는 읽지 말 것). 새 장면은 별도 `mil/kit_*.py` + scenes.py에 import 한 줄
- 3D 장비 샷: `.venv-bpy\Scripts\python mil/assets_bpy.py <샷> out/shots` (+`MIL_GPU=OPTIX`). 새 장비 추가법은 assets_bpy.py 맨 위 주석
- 결과 확인은 contact.png 1장만. 영상 프레임 여러 장 금지

## 시청 유지 (대본 쓸 때)
- 첫 비트 = 후킹: 자막에 큰 숫자나 질문, 강조어(hl)를 자막 앞쪽에. 설명보다 가장 강한 장면(발사·충돌·이륙)부터 (검수기 경고)
- 6초 넘는 비트는 labels·camera로 화면 변화를 주거나 둘로 나눈다 (검수기 경고)
- 중간에 열린 고리 1개("진짜 문제는 세 번째"), 마지막 비트는 첫 장면과 이어지거나 댓글 질문으로 끝
- 자동 연출(make.py `auto_fx`): 첫 비트 강조어 순간 펀치 줌, boom·hit_crunch 순간 흔들림+번쩍, 강조어 팝. 그날의 기록은 자동 제외

## 토큰 절약
- 큰 파일은 필요한 부분만: `planning/storyboards_01.md`는 `grep -n "^## "`로 해당 편 위치 찾아 그 구간만, `planning/topics.csv`는 grep으로 해당 줄만
- 렌더·Blender 출력은 `| tail` 로 끝만 보기
- 한 세션 = 한 작업(편 1~2개 또는 장비 묶음 1개). 끝나면 HANDOFF 갱신 → 자기 파일만 커밋 → `git pull --rebase` → push
- 모델: 새 장면·3D 장비 코드는 Opus, 기존 장면으로 대본·렌더·글은 Sonnet

## 원칙
- 공개 자료만(국방백서·국방부/합참·방사청·제조사·언론). 작전계획·부대배치·비공개 제원 금지. 정치 논평 금지, 논쟁 사건은 공식 발표+출처만. 공식 채널 오인 표현·군 상징 금지
- 그날의 기록(실제 사건): 추모 톤, 게임 요소 금지(검수기가 막음)
- GitHub엔 코드·대본·문서·지도 데이터만. `out/`·`.venv-bpy`·원본 다운로드 금지
- `engine/`·루트 `make.py`·`check.py`·`selector.py`는 구 인체 채널 엔진(참고용, 수정·사용 안 함)
