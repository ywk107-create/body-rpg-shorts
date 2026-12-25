# 픽셀 v3 제작 안내서

새 편은 이 문서와 기본 틀만 보고 만든다. 공용 코드(`px.py` `px_look.py` `px_kit3.py` `px_tone.py` `px_finish.py` `assets_px_lib/scene/people/doll.py`)는 열지 않는다. 여기에 없는 것만 `grep -n -A12 "^def 이름" 파일`로 그 함수만 본다. 공용 코드는 고치지 않는다. 주제·톤·사실 확인 규칙은 `CLAUDE.md`.

## 1. 순서와 명령

1. 자리 맡기: topics.csv 자기 줄을 'MDnn 제작 중'으로(9절) → 커밋·push
2. 대본: `planning/scripts_24.md`에서 자기 구간만, 근거는 `planning/sources_24.md`, 겉모습은 `planning/visual_refs.md`에서 grep
3. 복사: `mil/px_template.py`→`mil/px_mdNN.py`, `mil/assets_px_template.py`→`mil/assets_px_<주제>.py`(이름이 이미 있는지 확인), `mil/specs/TEMPLATE.json`→`mil/specs/MDNN.json`(id·script·dur도 바꾼다). 편 번호와 3D 폴더 `out/MDNN/px3`은 파일 이름에서 저절로 정해진다
4. 3D 시험: 샷마다 1~3장만
   `MIL_GPU=OPTIX .venv-bpy/Scripts/python mil/assets_px_<주제>.py a,b out/MDNN/px3 0,12`
5. **정지 그림 관문**: 핵심 장면 4장을 한 장으로 뽑는다
   `python -X utf8 mil/px_mdNN.py --look 0.5 6 14 25` → `out/MDNN/look.png`(안 뽑은 장은 가장 가까운 장으로 대신 보여 준다)
   아래 점검표를 **모두** 통과해야 6으로 간다. 하나라도 걸리면 그 샷만 고쳐 4부터
6. 3D 전체(장 번호를 빼고 같은 명령, 백그라운드). 끊겼으면 `MIL_RESUME=1`을 앞에 붙여 남은 장만. 모양을 고친 뒤에는 붙이지 않는다(옛 장이 남는다)
7. `--labels`(글자 자리 전 구간) → `--look`으로 모든 장면 → `--preview 0.5 …`(무음·멈춤 검사). `⚠`가 나오면 고친다
8. 본 렌더(백그라운드, 2~5분, `out/MDNN` 폴더가 없으면 바로 실패하니 먼저 `mkdir -p out/MDNN`): `python -X utf8 mil/px_finish.py MDNN` → 렌더·업로드 글·썸네일·검사·폴더 정리까지 한다. '합격'이 나와야 끝. 다시 검사만은 `--check MDNN`. `--help`는 붙이지 않는다(편으로 알아듣는다)
9. `--video 초 …`로 완성 mp4에서 장면마다 한 장씩 보고 깜빡임·끝줄 결과 확인 → `thumb.png` 확인
10. post 글 다듬기 → topics.csv·HANDOFF.md → 자기 파일만 커밋 → `git pull --rebase --autostash` → push

3D는 컴퓨터 전체에서 2개, 미리보기 2개, 본 렌더 2편까지만 돈다. '차례 기다리는 중'은 고장이 아니니 끄지 않는다. 샷은 쉼표로 묶어 한두 프로세스로 돌린다(샷마다 따로 띄우면 매번 줄을 다시 선다). 기다리는 동안 대본·글자층을 쓴다.

### 정지 그림 점검표
- [ ] **라벨을 가려도 라벨이 말하는 물건이 그림에 또렷이 보이나**(MD141은 "파고드는 어깨끈"인데 끈이 없어 다시 만듦). 자막이 말하는 동작도 그림에서 실제로 일어나야 한다
- [ ] **후킹(최우선)**: 첫 1초 그림만 보고도 "어? 왜?"가 생기나. 정지 그림을 순서대로 놓고 장면마다 "여기서 넘길 이유가 있나?". 답이 다 나온 뒤 설명만 남는 구간이 없나
- [ ] 주인공이 한눈에 무엇인지 보인다. 뭉툭하거나 다른 물건으로 오해되지 않는다. 화면 너비 70~90%
- [ ] 얼굴·눈·핵심이 간판(y 104~188)·자막(y 486~512)·화면 끝에 잘리지 않는다
- [ ] 빛 번짐이 네모나게 잘리지 않는다
- [ ] 화면 끝에 빈틈이 없다(카메라가 가장 많이 움직인 순간도)
- [ ] 간판 글자가 카드 안에 있다. 라벨끼리, 라벨과 얼굴이 겹치지 않는다
- [ ] 땅 그림자·3단 명암·재질 결이 있다. 크고 매끈한 덩어리나 빈 단색 배경이 없다
- [ ] 색 깜빡임: 이어진 두 장(예 5.0과 5.034초)을 나란히 봐서 색이 바뀌지 않는다

## 2. 화면 규격
- 격자 360x640을 3배로 키운다. 글자·라벨 허용 범위 x 16~344, y 84~512, y 290부터는 x 296까지. 벗어나면 렌더가 멈춘다
- 간판 상자 `[34,104,326,188]`. 22px 글자로 윗줄 11자, 아랫줄 10자쯤이 한계. 번호 탭 자리(왼쪽 위)를 비운다. 동그라미 숫자(①)는 깨져 보이니 '설 1 :'처럼 쓴다
- 라벨 자리는 보통 y 206~240(간판 바로 아래)이나 y 340~450. 글자는 전부 글자 함수(`o1(h,t)`)에만. 장면 그림에 직접 쓰지 않는다
- 자막은 대본 `beats[].caption`에서 자동. `hl`은 자막 안에 그대로 있는 말

## 3. 편 파일(px_mdNN.py)
`ep.scenes = [(시작초, 그림 f(t), 카메라 f(t)→(cx,cy,배율), 글자 o(h,t)), …]`, `ep.shakes=[(초, 흔들 장 수 1~3)]`(4 이상이면 렌더가 멈춘다)

| 이름 | 하는 일 |
|---|---|
| `lay(n,i)` | 하늘·산 + 3D 한 장(정지는 i 없이) |
| `fr(t,t0,n,fps)` / `int(t*12)%n` | 한 번 재생 / 되풀이 장 번호 |
| `A(이름)["앵커"]`, `ep.at(t,x,y)` | 3D 점의 그림 좌표, 카메라를 거친 화면 좌표. 연속 장면은 `A(K0("a",i))` |
| `card(h,t,번호,t0,작은줄,큰줄,색)` | 간판. 번호는 장면 순서대로 1, 2, 3…을 직접 적는다(같은 간판이 이어지면 같은 번호). 강조색 `L.RED`·`GOLD[0]` |
| `tag(h,점,(x,y),글)` | 지시선+명판. (x,y)=명판 왼쪽 위 |
| `seg(t,a,b)` | a~b초를 0~1로. `in_out` `out_cubic` `in_cubic` `out_back`에 넣어 쓴다 |
| `px.dissolve(a,b,u)` | 두 화면을 점으로 섞기 |
| `np.where((X < e)[...,None], 새, 옛)` | 쓸어 넘기는 전환. `e`를 움직이고 경계에 `BT*30`을 더한다 |

그림 효과(`im`을 받아 새 `im`을 돌려준다)

| 함수 | 쓰임 |
|---|---|
| `L.dust(im,t,n,seed,y0,y1,wind,cols)` | 떠다니는 먼지. 모든 장면에 깔면 멈춤 검사를 피한다 |
| `L.debris(im,t-맞은초,n,x,y,seed)` | 튀는 파편. `spd` `ang` `g` `life` `cols` |
| `L.streaks(im,x,y,각도,퍼짐,n,r0,r1,seed)` | 충격 순간 짧은 선 |
| `L.fire(im,[(x,y,rx,ry,각)],t=,heat=)`, `L.smoke(im,[(x,y,r)],t=)` | 불·연기 |
| `L.light_splash(im,마스크,x,y,r)` | 가까운 면이 물드는 빛. 마스크는 물체 모양으로 |
| `L.ocean(im,hz,t,dx)`, `L.foam(im,점,t)`, `L.spray(im,x,y,w,h,u,t)` | 바다·거품·물기둥 |
| `L.under(im,hy,t)`, `L.bubbles(im,t,x,y0,y1)` | 물속 |
| `L.meadow(im,t,y0)`, `L.contrail(…)`, `L.cloudsea(im,hz,dx)`, `L.shock(…)` | 앞 풀숲·비행운·구름바다·충격파 |
| `L.title(im,x,y,글,색,배율)` | 큰 외곽선 숫자(글자층 h에) |
| `L.put(im,색,마스크)`, `L.steps(v,색들,soft)`, `L.fbm(x,y,seed)` | 칠하기·단계 색·무늬. 좌표는 `XS` `YS`, 점무늬 문턱은 `BT` |

톤: `px_tone.day()`는 px를 부른 바로 다음. 밤·노을·그날의 기록이면 그 줄을 지운다. 3D 재질 색은 `L.RAMP["water"]`처럼 3단으로 꺼낼 수 있어 그 색만 골라 물결·뜨개 결을 얹을 수 있다(`px_md138.py`의 `wet` `knit`).

## 4. 3D 파일
샷 함수가 `dict(cam=((위치),(바라볼 점),렌즈), a={앵커})`를 돌려준다. 연속 장면은 둘 중 하나
- `loop(n, build, cam, a=…)`: `build(p,i)`가 장마다 새로 만든다. 사람이 움직일 때
- `dict(cam=…, n=장수, anim=fn(i), a={})`: 한 번 만든 `Grp`을 행렬로 옮긴다. 훨씬 빠르다. 물건·장비는 이쪽
- 장마다 바뀌는 앵커는 두 방식 모두 **`dict(a=dict(이름=점))`** 으로 돌려준다. `hz=HZ(cam)`은 실외 장면에 꼭 넣는다

| 부품(`from assets_px_people import *`) | 뜻 |
|---|---|
| `T3(x,y,z)` `E(rx,ry,rz도)` `Matrix.Scale(k,4)` `V(…)` | 자리·회전·크기·점. `@`로 잇는다 |
| `rod(이름,a,b,r,색,r2,verts)` | 막대·원뿔 |
| `bx(이름,M,(반x,반y,반z),색,bevel)` | 상자 |
| `mesh(이름,점들,면들,색,smooth)` | 직접 만든 판·돌림체 |
| `nets(이름,f,lo,hi,색,res)` | f(p)<0인 덩어리. f 재료: `cone(p,a,b,r0,r1)` `ell(p,M,r)` `rbox(p,M,반,둥글기)` `smin(a,b,k)` `vn(p/크기)` 주름 |
| `S.terrain(flat,seed)` `S.rock(x,y,r,seed,z)` | 울퉁불퉁한 흙땅·바위 |
| `LD.ground(h,x,y,c)` `LD.tufts(이름,점들,h,c)` `LD.pine(x,y,z,h,seed)` `LD.stone(x,y,z,r,seed)` | 높이 함수 땅·풀·소나무·돌(`assets_px_land`) |
| `ease(u)` | 0~1 부드럽게 |

`nets`의 res가 작을수록 느리다(가까운 물건 .01, 배경 .05 이상). 비어 있는 넓은 상자를 잡지 않는다.

색 이름: uni uni2(군복) khaki cream paper wood boot web gun steel red blue teal denim mustard skind(장갑손) snow glass water ice wall brickw asph rust blanket canopy canopy2 bone screen soil rock sec(단면) secb expl copper

카메라·빛: 렌즈 62~74, 사람은 거리 7~8에 렌즈 64~66이면 가로 약 2.4m. 간판이 위를 덮으므로 바라볼 점을 높여 주인공을 화면 가운데보다 아래(y 210~480)에 둔다. 해는 자동으로 화면 오른쪽 위. 바꾸려면 샷 dict에 `sun=(x,y,z)` `amb=.17` `pow=3`.

## 5. 사람
`q = person(이름, pose(…), 옷 dict, 장구, M=자리행렬)`. 캐릭터형으로 자동 생성. 앞=+X, 왼쪽=+Y. 카메라가 +X에 있으면 병사의 오른손이 화면 왼쪽.
- `pose`: `hip` `chest` `head`=(앞뒤°,옆°,비틀기°), `hl hr`=손 자리(기본 `(.05,±.27,.84)`), `el er`=팔꿈치 방향, `fl fr`=발목, `kl kr`=무릎 방향, `gl gr`=손 방향, `pel`=골반. 앉기는 `pel=(0,0,.6)`과 옷에 `anchor="pel"`. 걷기는 `walk(φ, load=)` φ 0~1
- 옷: `top bot boot hand hat hatc`에 색 이름. `hat`: cap helm bucket beanie bun hair jump. 추가 키 `size` `headk` `nape`(뒷모습 -.19) `face="none"`(그날의 기록) `cargo=False`
- 장구: belt vest pack daypack harness goggle scarf chute reserve
- 반환값: `hl hr head top chest pel kneL ankL elbL …`(점), `Mc Mh`(몸통·머리 행렬), `U`(크기). 손에 든 물건은 `hl hr`에, 모자는 `Mh`에, 옷 장식은 `Mc`에 붙인다. 절대 좌표로 놓으면 손과 어긋난다
- 정해진 점을 잡게: `assets_px_doll.reach(pose(…), M, hl=점, hr=점)`. 소총: `assets_px_doll.arm(q,"aim"|"up"|"back")`
- 편 손·긴 팔·경례: `assets_px_salute`의 `palm` `arm`(기본 손은 `HID`로 숨기고 `cut=("hand0","hand1")`), 옷 위 덧옷은 `wear`

## 6. 소리
- 긴 음악: march recon hangar horizon ocean lab briefing / 그날의 기록 requiem heal2 heal3. 바로 앞 편과 다른 곡: `tail -n 3 mil/px_md<앞번호>.py | grep -o '"[a-z0-9]*")$'`, 또는 앞 편의 `bgm=`·`BGM`을 grep
- 효과음 `SFX=[(초,이름)]`: whoosh_soft whoosh_rise pop_low pop_8bit blip blip_soft tick clank hit_crunch boom zap coin_get buzz_down launch_roar lock_beep radar_ping alarm_2tone jingle_up fanfare_short. 장면 전환마다 whoosh_soft, 1초에 하나 안팎, 그림 동작에 맞춘다

## 7. 다시 쓸 수 있는 3D 부품
먼저 `grep -n "^def " mil/assets_px_X.py`로 인자를 본다. `out/MDNN/px3`에 이미 렌더된 층이 있으면 그대로 읽어도 된다.
- 사람·옷: salute(18세기 군복·기사·말·로마인·거수경례), chute(강하병·낙하산), hill(행군·근육), zero(엎드려쏴·표적), range(반동)
- 신발·생활: boots(군화 5종·단면·정글·참호·상자), room(생활관·시계), phone, hotpack, exting, quake(교실), compass
- 총·탄: rifle(3종), rounds(전차포탄), clay(크레모아), glass(방탄유리), lgb(유도폭탄)
- 전차·차량: tank3(3종), loader(자동장전), field(들판 주행), lrad·radar_v3(레이더 차량), shield(발사 차량), kaav_v3, balloon(풍선 전차)
- 하늘: fa50_v3, awacs, liner(여객기), boom(초음속기), sky(극초음속), notch(전투기 2대), contrail
- 바다: fleet(군함 5종), sea·shark, navy, boat, ieodo, fish
- 땅·마을: land(산길·소나무), city(밤 도시), dsd(논 마을), dmz(습지·동물), coast(해안 철책), snow(겨울 막사), 1950·jangjin·jipyeong·nak·truce(6·25)
- 지도: map(실제 해안선 입체판), edge(한반도 위 비행), odu

## 8. 겪은 실수와 해결
- 앵커 KeyError: `build`가 점을 그냥 돌려줌 → `dict(a=…)`로 감싼다
- 간판 번호가 모두 01: `px`는 상자의 x 자리로 번호를 매겨 늘 같은 자리면 01이 된다 → `card()`가 그리기 직전에 `px._NUM["34,326"] = 번호`를 넣는다. 나눠 렌더해도 같다. 상자 x를 바꾸면 이 열쇠도 `"x0,x1"`로 맞춘다
- 색이 프레임마다 바뀜: `Ep(…, colors=56)`을 줄이지 않는다
- 간판이 얼굴·신발 윗부분을 가림: 카메라 바라볼 점을 .2~.3 올린다. 2D 카메라 배율은 1 이상이고 가장자리에서 멈추므로 1.0에서는 옆으로 밀리지 않는다
- 도장·라벨이 커질 때 잠깐 범위를 넘어 본 렌더가 멈춤 → 본 렌더 전에 `--labels`
- 전환이 두 번 겹쳐 번쩍임: `Ep`이 장면 사이 .15초를 이미 섞는다. 장면 안에서 앞 장면을 또 섞지 않는다
- 큰 면 전체를 BT로 반반 섞으면 얼룩져 보임 → 위아래나 옆으로 쓸어 넘긴다
- 되풀이 장면에서 물이 차오르는 등 되돌아가면 튀는 변화 → 장수를 늘려 한 번만 재생
- 투명한 면·물이 단색으로 납작함 → 그 색만 골라 2D 결을 얹는다
- 상자·바닥과 주인공이 같은 갈색이라 묻힘 → 뒤판을 paper·teal로
- 단면 속 빈 곳이 이상하게 솟음: 부피 함수 안쪽 이음새 → 안에 타원체를 하나 더 채운다
- 손만 떠 있음 → 소매(`cone` 덩이)를 화면 밖까지 잇는다
- `_tn*.png`는 도트 변환 캐시다. 색표를 바꾼 게 아니면 지우지 않는다

## 9. topics.csv·HANDOFF.md(자기 줄만)
topics.csv는 LF, HANDOFF.md는 CRLF다. 편집기로 저장하지 말고 바이트로 바꾼다.
```bash
python - 290 "MD137 제작 중" "MD137 렌더 완료" <<'P'
import sys; n,a,b=sys.argv[1:]; p="planning/topics.csv"; L=open(p,"rb").read().split(b"\n")
i=[k for k,l in enumerate(L) if l.startswith(n.encode()+b",")]; assert len(i)==1 and a.encode() in L[i[0]]
L[i[0]]=L[i[0]].replace(a.encode(),b.encode()); open(p,"wb").write(b"\n".join(L))
P
git diff --stat -- planning/topics.csv   # 1줄만 바뀌어야 한다. 전체 diff는 출력하지 않는다
```
처음 맡을 때는 끝의 `대기`를 `MDnn 제작 중`으로. HANDOFF.md는 같은 방법으로 `b"\r\n"`으로 나눠 표에 한 줄, 완료 기록에 한 줄을 끼워 넣는다. 커밋은 `git commit -m "…" -- 파일들`로 자기 파일만. `out/` `_workspace/`는 넣지 않는다. `git add -A`·stash·reset 금지.
