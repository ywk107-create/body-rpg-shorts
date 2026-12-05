# 인스타(@mili__dot) 릴스 자동 업로드·예약

공식 API(Instagram API with Instagram Login)를 쓴다. 인스타 API엔 예약 발행 기능이 없어서
`mil/insta.py`가 예약표를 보고 시각이 되면 올린다 → **예약 시각에 PC가 켜져 있어야 함**.

## 처음 한 번 (사용자가 직접)
1. 인스타 앱 → 설정 → 계정 유형 → **프로페셔널 계정**(크리에이터 또는 비즈니스)으로 전환. 페이스북 페이지 연결은 필요 없음
2. https://developers.facebook.com → 앱 만들기 → 사용 사례에서 **Instagram API** (Instagram 로그인 방식) 선택
3. 앱의 Instagram API 설정 → 역할에 `mili__dot`를 **Instagram 테스터**로 추가 → 인스타(웹: 설정 → 앱 및 웹사이트 → 테스터 초대)에서 수락
4. 같은 화면의 **액세스 토큰 생성** → mili__dot로 로그인 → 권한 `instagram_business_basic`, `instagram_business_content_publish` 허용 → 토큰 복사
5. `C:\Users\ywk10\Desktop\Insta\milidot_out\insta.json` 파일을 만들고 `{"access_token": "복사한 토큰"}` 저장 (채팅에 붙여넣지 말 것, GitHub에 안 올라감)
6. `python mil/insta.py setup` → "✓ @mili__dot 연결됨"이 나오면 끝

앱은 '개발 모드' 그대로 둬도 됨(내 계정에만 올리므로). 토큰은 60일짜리이고 스크립트가 50일마다 자동 갱신.
60일 넘게 한 번도 실행 안 하면 만료 → 4~5번 다시.

## 사용
- 지금 올리기: `python mil/insta.py post MD08`
- 예약: `python mil/insta.py plan 2026-12-08 19:00 MD08 MD01 MD12` → 12/8부터 하루 1편, 매일 19:00
- 예약표 보기: `python mil/insta.py list` (파일: `milidot_out/insta_schedule.csv`, 엑셀로 시각 수정 가능)
- 자동 실행(작업 스케줄러에 30분마다 `due` 등록, 한 번만):
  `schtasks /Create /SC MINUTE /MO 30 /TN milidot-insta /TR "C:\Users\ywk10\AppData\Local\Python\pythoncore-3.14-64\python.exe C:\Users\ywk10\Desktop\Insta\body-rpg-shorts\mil\insta.py due"`

## 동작
- 캡션 = `upload.txt`의 [인스타 캡션] (#shorts → #reels), 커버 = `thumb.png`
- 영상은 공개 URL이 필요해서 올리는 순간 GitHub `ywk107-create/insta-cards`의 `posts/milidot_<ID>/`에 push (그 전엔 공개 안 됨)
- 한 번 실행에 1편만, 실패하면 예약표 link 칸에 사유가 남고 30분 뒤 다시 시도
- 한도: 24시간에 API 게시 50~100건(문서마다 다름) — 하루 1편이면 무관
- 고정댓글(`note`)은 API로 고정 못 함 → 필요하면 앱에서 직접
