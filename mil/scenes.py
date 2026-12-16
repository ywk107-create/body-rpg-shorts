"""장면 등록부 — 대본의 "scene" 이름 → 그림 함수.
python mil/scenes.py   → 장면 목록 출력 (대본 작성 시 코드 대신 이것만 본다)

등록 항목: 이름: (함수, 필요한 3D 샷 목록, 태그, 설명)
  - 함수는 t(초) → 270x480 RGB 이미지
  - 샷이 필요한 장면은 out/shots/<샷>/ 이 있어야 렌더 가능 (assets_bpy.py로 먼저 생성)
  - 태그 "game": 게임식 연출(LOCK·HIT·점수 등) → "그날의 기록"에서 사용 금지
새 장면은 아래 SCENES에 한 줄 추가."""
import os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import episodes as EP

SCENES = {
    # --- 예시편 M01 (미사일 방어) ---
    "m_hook": (EP.m_hook, ["tel"], set(), "이동식발사대 야간 발사 + '미사일이 날아오면?'"),
    "m_map":  (EP.m_map, [], set(), "한반도 지도: 발사 지점·위성 감지·레이더 부채꼴·궤적"),
    "m_side": (EP.m_side, [], set(), "탄도 궤적 측면도: 상승·중간·종말 단계"),
    "m_calc": (EP.m_calc, [], {"game"}, "낙하 예상 지역 + 요격 수단 선택 메뉴 + LOCK"),
    "m_vls":  (EP.m_vls, ["vls"], set(), "수직발사대 콜드런치 → 공중 점화"),
    "m_hit":  (EP.m_hit, [], {"game"}, "탄두 vs 요격탄 충돌, HIT-TO-KILL"),
    "m_sum":  (EP.m_sum, [], set(), "5단계 요약 카드가 차례로 들어옴"),
    # --- 예시편 W01 (K9) ---
    "k_hook":  (EP.k_hook, ["k9_hook"], set(), "K9 새벽 3연사 + 탄 카운터·스톱워치"),
    "k_cut":   (EP.k_cut, ["k9_cut"], set(), "K9 포탑 절개도 + 번호 콜아웃 4개"),
    "k_load":  (EP.k_load, ["k9_load"], set(), "장전 트레이 동작 + 장전 게이지"),
    "k_fcs":   (EP.k_fcs, [], set(), "사격통제 녹색 화면: 좌표 수신→계산→준비 완료"),
    "k_mrsi":  (EP.k_mrsi, [], set(), "측면도: 각도 다른 3발이 동시 탄착"),
    "k_scoot": (EP.k_scoot, ["k9_scoot"], set(), "사격 후 이동, 빈 자리에 반격탄"),
    "k_spec":  (EP.k_spec, [], set(), "제원 카드 + 막대 게이지"),
}

import kit
SCENES.update(kit.KIT)  # 범용 장면: 대본 "args"로 내용 지정
import kit_record
SCENES.update(kit_record.KIT)  # 그날의 기록용: 조수·시계·밤 해안·산 수색·국화
import kit_science
SCENES.update(kit_science.KIT)  # 원리 과학: 사출좌석·강선 전용 그림
import kit_3_4; SCENES.update(kit_3_4.KIT)  # 3편 플레어·4편 공습경보
import kit_9_10; SCENES.update(kit_9_10.KIT)  # 9편 발열팩·10편 인식표
import kit_arms; SCENES.update(kit_arms.KIT)  # 병기 해부 범용: 3D 샷·현수장치·단계·제원
import kit_15_16; SCENES.update(kit_15_16.KIT)  # 16편 제2연평해전 고속정

import kit_17_18; SCENES.update(kit_17_18.KIT)  # 17편 K21 수상도하·18편 잠수함 밸러스트
import kit_19_20; SCENES.update(kit_19_20.KIT)  # 19편 성형작약탄·20편 탄도 vs 순항 원리 그림
import kit_21_22; SCENES.update(kit_21_22.KIT)  # 21편 긴급발진·22편 다층 방어
import kit_25_26; SCENES.update(kit_25_26.KIT)  # 25편 K9 vs PzH2000·26편 수출 지도
import kit_23_24; SCENES.update(kit_23_24.KIT)  # 23편 디지털 위장무늬·24편 음성문자
import kit_27_28; SCENES.update(kit_27_28.KIT)  # 27편 판문점 JSA 건물·회의실·경계석
import kit_29_30; SCENES.update(kit_29_30.KIT)  # 29편 아덴만 여명작전 상선·30편 흥남 철수 부두
import kit_31_32; SCENES.update(kit_31_32.KIT)  # 31편 CS가스 가스실·TRPA1·정화통, 32편 깔깔이 단면·누빔
import kit_33_34; SCENES.update(kit_33_34.KIT)  # 33편 레이더 원리·34편 스텔스 원리
import kit_35_36; SCENES.update(kit_35_36.KIT)  # 35편 야간투시경·36편 방탄헬멧
import kit_37_38; SCENES.update(kit_37_38.KIT)  # 37편 화생방 대피·38편 대피소 찾기
import kit_39_40; SCENES.update(kit_39_40.KIT)  # 39편 천무 포드·교체·유도, 40편 G-포스 몸·시야·원심분리기
import kit_41_42; SCENES.update(kit_41_42.KIT)  # 41편 땅굴 단면·크기·깊이, 42편 계급장 도형
import kit_43_44; SCENES.update(kit_43_44.KIT)  # 43편 날개안정분리철갑탄·44편 연평도 포격전
import kit_45_46; SCENES.update(kit_45_46.KIT)  # 45편 KF-21 연표·공중급유, 46편 소음기 총소리·단면·충격파
import kit_47_48; SCENES.update(kit_47_48.KIT)  # 47편 헬기 원리(airfoil·heli·topview·swash), 48편 공중급유기(mrtt·boomop)
import kit_49_50; SCENES.update(kit_49_50.KIT)  # 49편 소나 단면·물속 전파 vs 소리, 50편 6·25 첫날 새벽 능선·라디오
import kit_53_54; SCENES.update(kit_53_54.KIT)  # 53편 예광탄(tracer·tcut·chem·belt), 54편 자유의 다리(bridge·loco·altar)
import kit_55_56; SCENES.update(kit_55_56.KIT)  # 55편 채프(chaffsky·chaffscope·dipole·cart·window55), 56편 백마고지(hill395)
import kit_59_60; SCENES.update(kit_59_60.KIT)  # 59편 빨간 불빛·밤눈(nightcamp·retina·spectrum·adapt·redroom), 60편 GPS 교란(gpssky·navscreen·gpsfix·pntback)
import kit_63_64; SCENES.update(kit_63_64.KIT)  # 63편 레드닷(dotview·dotcut·moonride)
import kit_65_66; SCENES.update(kit_65_66.KIT)  # 65편 재난문자(alertpop·cellcast), 66편 민통선(ccl)
import kit_67_68; SCENES.update(kit_67_68.KIT)  # 67편 애프터버너(jetcut·tradeoff), 68편 물집(blister)
import kit_69_70; SCENES.update(kit_69_70.KIT)  # 69편 근접신관(vtsky·vtcut·vtsignal), 70편 현충일(graves·halfmast·memline)
import kit_71_72; SCENES.update(kit_71_72.KIT)  # 71편 동서남북 끝(geowide: 넓은 해안선·독도)
import kit_73_74; SCENES.update(kit_73_74.KIT)  # 73편 C-130 공중투하(holdcut·dropzone), 74편 건빵(kanpan)
import kit_75_76; SCENES.update(kit_75_76.KIT)  # 75편 무한궤도(mud·pressbox·trackloop·oldtrack), 76편 미라클 작전(buses·cabin·arrive)
import kit_77_78; SCENES.update(kit_77_78.KIT)  # 77편 평화의 댐(dam·rivchain), 78편 105mm vs 155mm(shells·cubes·howitzer)
import kit_79_80; SCENES.update(kit_79_80.KIT)  # 79편 저체온증(coldman·thermo·core·aid), 80편 아파트 화재(apt·icons10·unit)
import kit_81_82; SCENES.update(kit_81_82.KIT)  # 81편 군견 후각(sniff·nosecut·nosefront·pies), 82편 KT-1(turboprop·tandem)
import kit_85_86; SCENES.update(kit_85_86.KIT)  # 85편 지진 대피(quake·quakebld·quakeout·quakecoast), 86편 가장 빠른 전투기(speedrank·soundjet·foxbat)
import kit_83_84; SCENES.update(kit_83_84.KIT)  # 83편 사격장 귀마개(shooter·cochlea·headtop·plugroll·earcut·cupcheck), 84편 오두산 통일전망대(oduview·oduhill)
import kit_87_88; SCENES.update(kit_87_88.KIT)  # 87편 새벽 전화벨(bunk·reflexpath·flinch·bodytime·fogmind·hypno), 88편 휴가와 전역(leavesplit·twoclock·felt·gate·xcal·routine·memdots)
import kit_91; SCENES.update(kit_91.KIT)  # 91편 포 안정장치(stab·hen)
import kit_89_90; SCENES.update(kit_89_90.KIT)  # 89편 점착유탄(heshhit·heshcut·cradle), 90편 전차포탄 3종 비교(tri3)
import kit_97_98; SCENES.update(kit_97_98.KIT)  # 97편 전차 3종 비교(tank3), 98편 소닉붐(boomsky·nwave·boomalt·card)
import kit_95_96; SCENES.update(kit_95_96.KIT)  # 95편 소화기(extgauge·extuse·extfront·oilpan), 96편 핫팩(packhold·packcut·grain·skinpack)

def takes_args(name): return SCENES[name][0].__code__.co_argcount >= 2

def frame_fn(name, args=None, title=None, num=1):
    """장면 함수 → t만 받는 함수. args 전달 + (title 있으면) 챕터 카드를 UI층에 얹음"""
    f = SCENES[name][0]; base = (lambda t: f(t, args or {})) if takes_args(name) else f
    if not title: return base
    return lambda t: ui_title(base(t), num, title, t)

def ui_title(im, num, s, t):
    import ui; return ui.title_card(im, num, s, EP.eout(t / 0.3))

def shots_dir(): return f"{EP.ROOT}/out/shots"
def missing_shots(name):
    return [s for s in SCENES[name][1] if not os.path.isfile(f"{shots_dir()}/{s}/anchors.json")]

if __name__ == "__main__":
    print("※ m_·k_ 장면은 예시편 전용(챕터 제목이 그림에 고정). 새 편은 범용 장면 + beat의 title 사용\n")
    for k, (_, shots, tags, desc) in SCENES.items():
        extra = (f"  [샷: {', '.join(shots)}]" if shots else "") + ("  [게임연출]" if "game" in tags else "")
        print(f"{k:10s} {desc}{extra}")
