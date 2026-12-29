#!/usr/bin/env python3
"""규격 정본 로더 — packaging/ 아래에서 가장 높은 판의 spec_vNN.json을 찾는다.

회차 스크립트는 자기 폴더의 사본을 읽어 재현성을 지키지만, 도구가 낡은 값을 읽지 않도록
기본값은 최신 판이다. env PACKAGING_SPEC 으로 특정 판을 고정할 수 있다.
"""
import glob
import json
import os
import re

ROOT = os.path.dirname(os.path.abspath(__file__))

# 정본 하한 — 규격을 올리는 회차에서 이 값을 함께 올린다.
# 091: v1.9(판정어 창 C30)를 정본으로 확정. 반영 회차 = 091.
# 094: v1.10(렌더 p50 C31, 한글 고정폭 C32)를 정본으로 확정. 반영 회차 = 094.
# 098: v1.11(얼굴 기하 C33, 얼굴 목표 크기 C34, 해석 규칙 C35)를 정본으로 확정. 반영 회차 = 098.
# 100: v1.12(색 신호 면적 C36, 렌더 ΔE00 C37, 겹침 짝 거리 C38)를 정본으로 확정. 반영 회차 = 100.
# 103: v1.13(판정 지표 C39, 썸네일 장면 위치 C40, 변형 설계 C41)를 정본으로 확정. 반영 회차 = 103.
# 105: v1.14(px 하한 스케일 C42, 5% 지위 C43)를 정본으로 확정. 반영 회차 = 105.
# 107: v1.15(썸네일 음절 예산 C44, 제목 첫 고정 위치 C45)를 정본으로 확정. 반영 회차 = 107.
# 109: v1.16(판정어 먼저·제목 음절 C46, 16em의 지위 C47)를 정본으로 확정. 반영 회차 = 109.
# 111: v1.17(음절 계산 방식 C48, 숫자 표기 규칙 C49)를 정본으로 확정. 반영 회차 = 111.
# 113: v1.18(판정어 길이 예산 C50)을 정본으로 확정. 반영 회차 = 113.
# 115: v1.19(폰트 범위 C51, 숫자 범위 C52, QC 순서 C53)를 정본으로 확정. 반영 회차 = 115.
# 117: v1.20(두 줄 정렬 C54, 테두리 색 C55, 테두리 최악값 C56)을 정본으로 확정. 반영 회차 = 117.
# 119: v1.21(em_formula 문자열 C57, 재유도 불가 2건 기록 전용 C58·C59)을 정본으로 확정. 반영 회차 = 119.
# 121: v1.22(라운딩 C60, 세로 4:5 크롭 C61, 업로드 한도 C62, 감사 3종 C63)을 정본으로 확정. 반영 회차 = 121.
# 123: v1.23(조사 규칙 C64, 감사 정본 결속 C65)을 정본으로 확정. 반영 회차 = 123.
# 125: v1.24(판정 화면비 범위 C66, 조사 임계 출처 C67, 확장 쌍 감사 C68)을 정본으로 확정. 반영 회차 = 125.
# 127: v1.25(판정어 겹침 예외 C69, 판정어 포함 겹침 기록 C70)를 정본으로 확정. 반영 회차 = 127.
# 129: v1.26(계보 시각값 정정 C71, 계보 규약 절 C72)을 정본으로 확정. 반영 회차 = 129.
# 131: v1.27(숫자 단위 C73, 숫자 지표 C74)를 정본으로 확정. 반영 회차 = 131.
# 134: v1.28(변형 상한 근거 C75, 검출 하한 지위 C76, 조사 범위 C77, 실험 해상도 C78)를 정본으로 확정. 반영 회차 = 134.
# 137: v1.29(음절 목록 적용 크기 C79, 13px 목록 C80, 두 크기 획 규칙 C81)를 정본으로 확정. 반영 회차 = 137.
# 139: v1.30(일치 절 C82, 숫자 반복 금지 C83, payload 하한 C84)를 정본으로 확정. 반영 회차 = 139.
# 141: v1.31(표면 3종 C85, 세로 안전 띠 C86, 정사각 안전 띠 C87)를 정본으로 확정. 반영 회차 = 141.
#   spec_loader.load()는 폴더에서 가장 높은 판을 자동으로 집으므로, 094 커밋 이후로는
#   v1.10이 정본이다. 이 상수는 "지금 어떤 판이 정본이어야 하는가"를 코드에 못박아
#   옛 판을 집었을 때 검사기가 바로 알 수 있게 한다.
EXPECTED_MIN_VERSION = "1.31"


def _ver_tuple(v):
    return tuple(int(x) for x in str(v).split("."))


def newest_spec_path(root=None):
    """가장 높은 판의 spec_v*.json 경로. 판 번호는 파일 안의 spec_version으로 비교한다.

    파일명(spec_v110.json)으로는 1.10과 11.0을 구별할 수 없다. 094에서 v1.10을 집지 못한
    원인이 이것이었다(파일명 '19'를 (1,9), '110'을 (1,1,0)으로 읽어 1.9가 이겼다).
    """
    root = root or ROOT
    if os.environ.get("PACKAGING_SPEC"):
        return os.environ["PACKAGING_SPEC"]
    best, best_ver = None, None
    for p in glob.glob(os.path.join(root, "*", "spec_v*.json")):
        if not re.search(r"spec_v[0-9]+\.json$", os.path.basename(p)):
            continue
        try:
            ver = _ver_tuple(json.load(open(p)).get("spec_version", "0"))
        except (ValueError, json.JSONDecodeError):
            continue
        if best_ver is None or ver > best_ver:
            best, best_ver = p, ver
    return best


def load(local_fallback=None):
    p = newest_spec_path()
    if p and os.path.exists(p):
        return json.load(open(p)), p
    if local_fallback and os.path.exists(local_fallback):
        return json.load(open(local_fallback)), local_fallback
    raise FileNotFoundError("spec 파일을 찾지 못했습니다")


def version_of(spec):
    return spec.get("spec_version", "?")


def check_floor(spec):
    """정본이 EXPECTED_MIN_VERSION 이상인가. (통과 여부, 메시지)를 돌려준다."""
    def _t(v):
        return tuple(int(x) for x in str(v).split("."))
    try:
        ok = _t(version_of(spec)) >= _t(EXPECTED_MIN_VERSION)
    except ValueError:
        return False, f"판 번호를 읽지 못했습니다: {version_of(spec)}"
    return ok, f"정본 v{version_of(spec)} · 하한 v{EXPECTED_MIN_VERSION} {'이상' if ok else '미달 — 규격을 다시 확인하세요'}"


def ring_mask(spec, box, shape, grow=None):
    """현행 정의의 판정 링 마스크 — 글자 상자 + 외곽선 두께 + 2px를 뺀 띠.

    C11(v1.4) 이후 α와 대비는 같은 링을 쓴다. grow를 주면 그 값을 쓰고,
    없으면 정본의 outline_pct_of_font에서 폰트 크기를 곱해 계산한다.
    """
    ring = spec["contrast"]["ring_definition"]["ring_px_master_min"]
    x0, y0, x1, y1 = box
    g = 0 if grow is None else grow
    gx0, gy0, gx1, gy1 = x0 - g, y0 - g, x1 + g, y1 + g
    import numpy as np
    m = np.zeros(shape, dtype=bool)
    m[max(0, gy0 - ring):min(shape[0], gy1 + ring + 1), max(0, gx0 - ring):min(shape[1], gx1 + ring + 1)] = True
    m[max(0, gy0):max(0, gy1 + 1), max(0, gx0):max(0, gx1 + 1)] = False
    return m


def alpha_of(spec, lum, box, grow=None, target=4.5):
    """링 최대 휘도로 스크림 불투명도 α를 계산한다(031 식)."""
    lmax = float(lum[ring_mask(spec, box, lum.shape, grow)].max())
    thr = 1.05 / target - 0.05
    a = 0.0 if lmax <= thr else 1 - thr / lmax
    return lmax, a


# ---- 제목 폭 계수 (C24·C25, v1.7) -------------------------------------------
# 판정 순서: 글자별 표 → 기호 표 → 숫자 → 클래스 평균 → 기본값.
# 062·080·081이 각자 계수를 들고 있던 것을 여기 한 곳으로 모은다(083).
def em_width(spec, text, tables=True):
    """제목 폭을 em으로 센다. tables=False면 글자별 표를 건너뛰고 클래스 평균만 쓴다(C24 단독)."""
    T = spec.get("title", {})
    C = T.get("em_coefficients") or {}
    LT = (T.get("em_latin_table") or {}) if tables else {}
    SY = (T.get("em_symbol_table") or {}) if tables else {}
    DIG = T.get("em_digit") if tables else None
    hangul = C.get("hangul", 0.922)
    total, src = 0.0, {}
    for ch in text:
        if ch in LT:
            v, k = LT[ch], "latin_table"
        elif ch in SY:
            v, k = SY[ch], "symbol_table"
        elif ch.isdigit() and DIG is not None:
            v, k = DIG, "digit"
        elif ch == " ":
            v, k = C.get("space", 0.229), "space"
        elif ch.isdigit():
            v, k = C.get("digit", 0.578), "digit_class"
        elif ch == "%":
            v, k = C.get("pct", 0.953), "pct"
        elif ch in ",.:":
            v, k = C.get("punct", 0.312), "punct"
        elif ch.isupper():
            v, k = C.get("upper", 0.641), "upper"
        elif "\uac00" <= ch <= "\ud7a3":
            v, k = hangul, "hangul"
        elif "\u3131" <= ch <= "\u318e":
            v, k = hangul, "hangul_jamo"
        else:
            v, k = C.get("latin", 0.583), "latin"
        total += v
        src[k] = src.get(k, 0) + 1
    return total, src


# ---- 폰트 경로 (095) -------------------------------------------------------
# 095 감사: 스크립트 56개가 /workspace/fonts/NotoSansKR.ttf를 직접 적어 두어
# 저장소를 다른 곳에서 받으면 하나도 돌지 않는다. 새 스크립트는 이 함수를 쓴다.
FONT_CANDIDATES = [
    os.path.join(ROOT, "fonts", "NotoSansKR.ttf"),
    os.path.join(ROOT, "fonts", "NotoSansKR-Regular.ttf"),
    "/workspace/fonts/NotoSansKR.ttf",
]


def font_path():
    """한글 측정용 폰트 경로. env PACKAGING_FONT > 저장소 fonts/ > 작업 환경 순."""
    if os.environ.get("PACKAGING_FONT"):
        p = os.environ["PACKAGING_FONT"]
        if os.path.exists(p):
            return p
        raise FileNotFoundError("PACKAGING_FONT가 가리키는 폰트가 없습니다: " + p)
    for p in FONT_CANDIDATES:
        if os.path.exists(p):
            return p
    raise FileNotFoundError("NotoSansKR.ttf를 찾지 못했습니다. env PACKAGING_FONT로 지정하거나 저장소 fonts/에 넣으세요.")
