"""고화질 룩 — 대본 최상위에 "look": "hq" 를 넣으면 켜짐 (없으면 예전 그대로)
픽셀 컨셉 유지 + 빛(글로우)·깊이(세로 그라데이션)·색보정·외곽선·디더를 270x480 단계에서 처리 → 확대해도 픽셀 그대로.
자막·제목·화면 글자(최종 해상도 갈무리14)와 하단 패널은 이 처리 뒤에 그려지므로 영향 없음."""
import numpy as np
from PIL import Image, ImageFilter
from ui import BAYER, W, H

ON = False
_Y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
_TH = np.tile(BAYER, (H // 4 + 1, W // 4 + 1))[:H, :W][..., None].astype(np.float32)
_LUM = np.array([0.299, 0.587, 0.114], np.float32)
LV = 8  # 채널당 단계 수 (낮을수록 픽셀아트 색 띠가 굵어짐)

def grade(im):
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    # 1) 글로우: 밝은 부분(불꽃·섬광·계기 숫자)이 주변으로 번짐
    m = np.clip((a @ _LUM - 150) / 90, 0, 1)[..., None] * a
    m = np.clip(m - np.asarray(Image.fromarray(m.astype(np.uint8)).filter(ImageFilter.BoxBlur(10)), np.float32), 0, 255)  # 큰 밝은 면(구름·하늘)은 빼고 작은 광원만
    a = a + np.asarray(Image.fromarray(m.astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)), np.float32) * 1.6
    # 2) 깊이: 위는 살짝 어둡게, 아래는 살짝 밝게 → 단색 하늘·바닥에 디더 그라데이션이 생김
    x = np.clip(a * (0.76 + 0.3 * _Y) / 255, 0, 1)
    # 3) 색보정: 약한 S커브 대비 + 채도 + 그림자 청록 / 밝은 곳 따뜻하게
    x = x * x * (3 - 2 * x) * 0.4 + x * 0.6
    l = x.mean(-1, keepdims=True); x = l + (x - l) * 1.2
    x += (1 - l) ** 2 * np.array([-0.025, 0.01, 0.045], np.float32) + l ** 2 * np.array([0.035, 0.012, -0.03], np.float32)
    # 4) 외곽선: 이웃보다 확 어두운 경계 픽셀을 더 어둡게 → 단색 도형에 픽셀아트식 테두리
    L = x.mean(-1); e = np.zeros(L.shape, bool)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): e |= np.roll(np.roll(L, dy, 0), dx, 1) - L > 0.12
    x[e] *= 0.55
    # 5) 디더 포스터라이즈: 그라데이션·글로우를 픽셀 색 띠로
    return Image.fromarray((np.round(np.clip(x, 0, 1) * LV + _TH) / LV * 255).clip(0, 255).astype(np.uint8))

def shot(rgba):
    """3D 샷 보강: 대비↑ + 위·왼쪽 가장자리 하이라이트(역광 테두리) + 아래 가장자리 그늘"""
    a = np.asarray(rgba).astype(np.float32); al = a[..., 3] > 127; rgb = a[..., :3]
    l = rgb.mean(-1, keepdims=True); rgb = np.clip(l + (rgb - l) * 1.15, 0, 255)  # 채도 조금
    rgb = 255 * (rgb / 255) ** 1.35  # 중간 밝기를 눌러 면마다 명암 차이를 키움(흰 기체가 하얗게 뜨지 않게)
    edge = lambda dy, dx: al & ~np.roll(np.roll(al, dy, 0), dx, 1)
    rim = edge(1, 0) | edge(0, 1) | (edge(2, 0) & ~edge(1, 0) & al)
    rgb[rim] = rgb[rim] + (255 - rgb[rim]) * 0.45  # 남은 밝기의 45%만큼 → 이미 밝은 곳은 덜 밝아짐
    rgb[edge(-1, 0)] *= 0.7
    out = a.copy(); out[..., :3] = np.clip(rgb, 0, 255)
    return Image.fromarray(out.astype(np.uint8))
