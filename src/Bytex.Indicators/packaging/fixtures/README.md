# packaging 재현 파일 — 회차 001

이 폴더는 회차 리포트의 측정을 다시 돌릴 수 있게 스크립트와 결과를 남긴다.

## 001 — 피드 크기에서의 썸네일 글자 판독

- 스크립트: `feed_size_text_fixture.py` (Pillow만 필요, 글꼴 `/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf`)
- 하는 일: 3840×2160과 1280×720 두 마스터에 굵은 헤드라인 "SAVINGS RATE"를 어두운 배경(#101820)에 그려 210×118로 LANCZOS 축소한 뒤, 글자 영역 최대 휘도 대비(WCAG 공식)·중앙값 가로 획 길이(px)·글자 블록 높이(px)를 잰다. 글자 크기는 프레임 폭의 2.5 / 3.5 / 5 / 7 / 10%, 색은 흰색과 노랑(#FFD400).
- 실행: `python3 feed_size_text_fixture.py`
- 산출물: `feed-size-text-results.txt`, `feed-size-text-results.json`, `feed-size-text-check.png`(20개 조합 전체), `feed-size-text-grid.png`(흰색 10개 조합 4배 확대)
- 해석은 [001 회차 리포트](../001-feed-size-legibility.md)에 있다.

## 결과 (원시 출력)

```

master      color   frac  font_px  peak_CR  text_h_px  stroke_px  glyph_rows
3840x2160  white   0.025       96     2.26          4          1           4
3840x2160  white   0.035      134     8.58          6          1           6
3840x2160  white   0.050      192    16.67          8          2           8
3840x2160  white   0.070      269    17.89         10          3          10
3840x2160  white   0.100      384    17.89         16          4          16
3840x2160  yellow  0.025       96     1.92          4          1           4
3840x2160  yellow  0.035      134     6.40          6          1           6
3840x2160  yellow  0.050      192    11.80          8          2           8
3840x2160  yellow  0.070      269    13.84         10          3          10
3840x2160  yellow  0.100      384    13.65         16          4          16
1280x720  white   0.025       32     2.26          4          1           4
1280x720  white   0.035       45     8.00          6          1           6
1280x720  white   0.050       64    16.70          8          2           8
1280x720  white   0.070       90    17.89         10          3          10
1280x720  white   0.100      128    17.89         16          4          16
1280x720  yellow  0.025       32     1.89          4          1           4
1280x720  yellow  0.035       45     5.92          6          1           6
1280x720  yellow  0.050       64    12.00          8          2           8
1280x720  yellow  0.070       90    13.81         10          3          10
1280x720  yellow  0.100      128    13.65         16          4          16
```

## 스크립트

```python

#!/usr/bin/env python3
"""Feed-size text legibility fixture (packaging round 001).

Renders a one-line bold headline on a dark thumbnail at several text heights
(as a fraction of frame width), at two master resolutions, then downsamples the
result to the feed size we check by hand (210x118) and measures what survives:

  - peak contrast ratio between glyph pixels and background (WCAG 2.x formula)
  - median horizontal stroke run length in feed pixels
  - text block height in feed pixels

Nothing here models a viewer. It is pixel arithmetic on synthetic material.
"""

import json
import os

from PIL import Image, ImageDraw, ImageFont

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
TEXT = "SAVINGS RATE"
BG = (16, 24, 32)
COLORS = {"white": (255, 255, 255), "yellow": (255, 212, 0)}
MASTERS = {"3840x2160": (3840, 2160), "1280x720": (1280, 720)}
FEED = (210, 118)
WIDTH_FRACTIONS = [0.025, 0.035, 0.05, 0.07, 0.10]
OUT = os.path.dirname(os.path.abspath(__file__))


def rel_lum(rgb):
    def ch(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = (ch(v) for v in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


BG_LUM = rel_lum(BG)


def contrast(l1, l2):
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def render(master_wh, color, frac):
    w, h = master_wh
    img = Image.new("RGB", (w, h), BG)
    size = int(round(w * frac))
    font = ImageFont.truetype(FONT_BOLD, size)
    d = ImageDraw.Draw(img)
    box = d.textbbox((0, 0), TEXT, font=font)
    tw, th = box[2] - box[0], box[3] - box[1]
    d.text(((w - tw) / 2 - box[0], (h - th) / 2 - box[1]), TEXT, font=font, fill=color)
    return img, size


def measure(feed_img, color):
    px = feed_img.load()
    w, h = feed_img.size
    color_lum = rel_lum(color)
    lums = [[rel_lum(px[x, y]) for x in range(w)] for y in range(h)]
    flat = sorted(v for row in lums for v in row)
    bg_est = flat[len(flat) // 2]
    peak = flat[int(len(flat) * 0.995)]
    # rows that contain glyph pixels (>= 40% of the way from bg to full text tone)
    thr = bg_est + 0.40 * (color_lum - bg_est)
    rows = [y for y in range(h) if any(lums[y][x] >= thr for x in range(w))]
    text_h = (max(rows) - min(rows) + 1) if rows else 0
    # median horizontal bright-run length inside the text band
    runs = []
    if rows:
        for y in range(min(rows), max(rows) + 1):
            run = 0
            for x in range(w):
                if lums[y][x] >= thr:
                    run += 1
                elif run:
                    runs.append(run)
                    run = 0
            if run:
                runs.append(run)
    runs.sort()
    stroke = runs[len(runs) // 2] if runs else 0
    return {
        "peak_contrast_ratio": round(contrast(peak, bg_est), 2),
        "text_height_px": text_h,
        "median_stroke_px": stroke,
        "glyph_rows": len(rows),
    }


def main():
    rows = []
    thumbs = []
    for mname, mwh in MASTERS.items():
        for cname, color in COLORS.items():
            for frac in WIDTH_FRACTIONS:
                img, size = render(mwh, color, frac)
                feed = img.resize(FEED, Image.LANCZOS)
                m = measure(feed, color)
                rows.append(
                    {
                        "master": mname,
                        "color": cname,
                        "width_fraction": frac,
                        "font_px_at_master": size,
                        "cap_pct_of_width": round(frac * 0.72 * 100, 2),
                        **m,
                    }
                )
                thumbs.append((mname, cname, frac, feed))

    with open(os.path.join(OUT, "feed-size-text-results.json"), "w") as f:
        json.dump(rows, f, indent=2, ensure_ascii=False)

    lines = [
        "master      color   frac  font_px  peak_CR  text_h_px  stroke_px  glyph_rows",
    ]
    for r in rows:
        lines.append(
            "{master}  {color:<6}  {f:>5.3f}  {px:>7d}  {cr:>7.2f}  {th:>9d}  {st:>9d}  {gr:>10d}".format(
                master=r["master"],
                color=r["color"],
                f=r["width_fraction"],
                px=r["font_px_at_master"],
                cr=r["peak_contrast_ratio"],
                th=r["text_height_px"],
                st=r["median_stroke_px"],
                gr=r["glyph_rows"],
            )
        )
    with open(os.path.join(OUT, "feed-size-text-results.txt"), "w") as f:
        f.write("\n".join(lines) + "\n")

    # contact sheet: every feed-size crop upscaled 4x, labelled
    scale = 4
    pad = 8
    cell_w = FEED[0] * scale
    cell_h = FEED[1] * scale + 16
    sheet = Image.new("RGB", (cell_w + 2 * pad, len(thumbs) * (cell_h + pad) + pad), (40, 40, 40))
    from PIL import ImageDraw as ID

    d = ID.Draw(sheet)
    for i, (mname, cname, frac, feed) in enumerate(thumbs):
        big = feed.resize((cell_w, FEED[1] * scale), Image.NEAREST)
        y = pad + i * (cell_h + pad)
        sheet.paste(big, (pad, y + 16))
        d.text((pad, y), f"{mname} {cname} frac={frac:.3f}", fill=(230, 230, 230))
    sheet.save(os.path.join(OUT, "feed-size-text-check.png"))
    grid(rows)
    print("\n".join(lines))


def grid(rows):
    """Compact 2x5 grid (white text only) at 4x so a human can eyeball the crops."""
    from PIL import ImageDraw as ID

    cells = []
    for mname, mwh in MASTERS.items():
        for frac in WIDTH_FRACTIONS:
            img, size = render(mwh, COLORS["white"], frac)
            cells.append((mname, frac, size, img.resize(FEED, Image.LANCZOS)))
    s = 4
    cw, ch = FEED[0] * s, FEED[1] * s
    sheet = Image.new("RGB", (5 * (cw + 10) + 10, 2 * (ch + 22) + 10), (60, 60, 60))
    d = ID.Draw(sheet)
    small = ImageFont.load_default()
    for i, (mname, frac, size, feed) in enumerate(cells):
        r, c = divmod(i, 5)
        x, y = 10 + c * (cw + 10), 10 + r * (ch + 22)
        sheet.paste(feed.resize((cw, ch), Image.NEAREST), (x, y + 18))
        d.text((x, y + 2), "%s font=%dpx frac=%.3f" % (mname, size, frac), fill=(240, 240, 240), font=small)
    sheet.save(os.path.join(OUT, "feed-size-text-grid.png"))


if __name__ == "__main__":
    main()
```

## 확인 이미지

210×118에서 4배로 확대한 흰색 10개 조합이다. 2.5% 조합의 글자가 회색으로 뭉개지고 5% 이상이 또렷한 것을 눈으로 대조했다. 첨부 이미지는 아래 링크에 있다.<img width="4260" height="998" alt="feed-size-text-grid" src="https://github.com/user-attachments/assets/68acf624-d94a-4c0a-8e1e-1123aa497d75" />


## 003 — 사진 배경 위의 글자 (외곽선·스크림·전체 어둡게)

- 스크립트: `text_on_photo_fixture.py` (Pillow만 필요, 글꼴 `/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf`)
- 하는 일: 합성 사진 판 3종(어두운·밝은·반반) 위에 같은 헤드라인을 폰트 폭 5%로 얹고, 처리 4종(bare·outline·scrim·dim)을 적용해 210×118로 축소한다. 글자 마스크는 글자 없는 같은 판과의 차분으로 뽑고, 글자 블록을 6칸으로 나눠 칸별 최대·최소 휘도 대비의 중앙값과 5퍼센타일(p05)을 보고한다.
- 실행: `python3 text_on_photo_fixture.py`
- 산출물: `text-on-photo-results.txt`, `text-on-photo-results.json`, `text-on-photo-grid.png`
- 해석은 [003 회차 리포트](../003-photo-background-text.md)에 있다.

## 결과 (원시 출력, 003)

```

background  treatment  glyph_px  peak_lum  cells  CR_median  CR_p05  CR_min_cell
dark         bare            599       1.0      7      20.47   11.59        11.59
dark         outline         713       1.0      7       21.0   10.82        10.82
dark         scrim           489       1.0      6       21.0    21.0         21.0
dark         dim             605       1.0      7       21.0   12.05        12.05
bright       bare            561       1.0      6       1.53    1.52         1.52
bright       outline         696       1.0      7       21.0   10.08        10.08
bright       scrim           580       1.0      6      13.99   13.59        13.59
bright       dim             575       1.0      6       3.65    3.55         3.55
mixed        bare            609       1.0      7      18.26    1.26         1.26
mixed        outline         630       1.0      7       21.0   17.94        17.94
mixed        scrim           546       1.0      6       21.0   12.45        12.45
mixed        dim             544       1.0      6       21.0    2.96         2.96
```

## 스크립트 (003)

```python

#!/usr/bin/env python3
"""Text-on-photo legibility fixture (packaging round 003).

Round 001 measured white text on a flat dark background. Real thumbnails put
text on photographs, where the pixels right behind a glyph can be almost as
bright as the text. This fixture builds three synthetic "photo" plates (dark,
bright, mixed), applies four treatments to the same headline, downsamples each
to the feed size we check by hand (210x118), and measures contrast between the
glyph pixels and the background immediately around the text block.

The glyph mask comes from diffing the text render against the same plate
without text, so no colour thresholding is involved.

Nothing here models a viewer or a real photograph. It is pixel arithmetic on
synthetic material.
"""

import json
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
TEXT = "SAVINGS RATE"
FEED = (210, 118)
MASTER = (3840, 2160)
FONT_FRACTION = 0.05  # round 001 target: 5% of frame width
TREATMENTS = ["bare", "outline", "scrim", "dim"]
OUT = os.path.dirname(os.path.abspath(__file__))


def rel_lum(rgb):
    def ch(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = (ch(v) for v in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(l1, l2):
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def make_backgrounds(w, h):
    """Three synthetic photo-like plates: dark, bright, mixed."""
    random.seed(7)
    out = {}

    img = Image.new("RGB", (w, h))
    px = img.load()
    for y in range(h):
        t = y / h
        for x in range(w):
            v = int(22 + 18 * t + random.randint(0, 6))
            px[x, y] = (v, v + 4, v + 8)
    out["dark"] = img.filter(ImageFilter.GaussianBlur(2))

    img = Image.new("RGB", (w, h))
    px = img.load()
    for y in range(h):
        t = y / h
        for x in range(w):
            v = max(0, min(255, int(236 - 40 * t + random.randint(-6, 6))))
            px[x, y] = (v, v, max(0, v - 4))
    out["bright"] = img.filter(ImageFilter.GaussianBlur(2))

    img = Image.new("RGB", (w, h))
    px = img.load()
    for y in range(h):
        for x in range(w):
            v = 232 if x < w // 2 else 26
            v = max(0, min(255, v + random.randint(-8, 8)))
            px[x, y] = (v, v, v)
    out["mixed"] = img.filter(ImageFilter.GaussianBlur(2))
    return out


def geometry(w, h):
    size = int(round(w * FONT_FRACTION))
    font = ImageFont.truetype(FONT_BOLD, size)
    box = font.getbbox(TEXT)
    tw, th = box[2] - box[0], box[3] - box[1]
    x = (w - tw) / 2 - box[0]
    y = (h - th) / 2 - box[1]
    return size, box, x, y


def apply_treatment(plate, treatment, geom):
    """Apply scrim/dim to the plate only (no text)."""
    w, h = plate.size
    size, box, x, y = geom
    if treatment == "dim":
        overlay = Image.new("RGB", (w, h), (0, 0, 0))
        return Image.blend(plate, overlay, 0.30)
    if treatment == "scrim":
        pad_x, pad_y = int(size * 0.45), int(size * 0.28)
        mask = Image.new("L", (w, h), 0)
        md = ImageDraw.Draw(mask)
        md.rectangle(
            [x + box[0] - pad_x, y + box[1] - pad_y, x + box[2] + pad_x, y + box[3] + pad_y],
            fill=170,
        )
        return Image.composite(Image.new("RGB", (w, h), (0, 0, 0)), plate, mask)
    return plate


def draw_text(plate, treatment, geom, color=(255, 255, 255)):
    w, h = plate.size
    size, box, x, y = geom
    img = apply_treatment(plate, treatment, geom).copy()
    d = ImageDraw.Draw(img)
    font = ImageFont.truetype(FONT_BOLD, size)
    if treatment == "outline":
        stroke = max(2, int(round(size * 0.07)))
        d.text((x, y), TEXT, font=font, fill=color, stroke_width=stroke, stroke_fill=(0, 0, 0))
    else:
        d.text((x, y), TEXT, font=font, fill=color)
    return img, size


def measure(bg_feed, text_feed, cells=6):
    """Cell-level tonal separation inside the text block.

    The block's bounding box is cut into `cells` columns. Every cell that holds
    glyph pixels gets one contrast value: brightest vs darkest luminance inside
    that cell. A cell where white text sits on a bright part of the photo keeps
    both values high and scores near 1; a scrim or an outline pulls the dark
    value down and the cell scores high. Reported as the median and the 5th
    percentile across cells, so a bright patch behind part of the word shows up.
    """
    w, h = bg_feed.size
    bgpx, txpx = bg_feed.load(), text_feed.load()
    lums = [[0.0] * w for _ in range(h)]
    diff = [[0.0] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            lums[y][x] = rel_lum(txpx[x, y])
            diff[y][x] = abs(rel_lum(bgpx[x, y]) - lums[y][x])
    flat = sorted(v for row in diff for v in row)
    thr = max(0.004, flat[int(len(flat) * 0.98)] * 0.5)
    mask = [[diff[y][x] > thr for x in range(w)] for y in range(h)]

    glyph = [lums[y][x] for y in range(h) for x in range(w) if mask[y][x]]
    if not glyph:
        return {"error": "no glyph pixels"}
    ys = [y for y in range(h) if any(mask[y])]
    xs = [x for x in range(w) if any(mask[y][x] for y in range(h))]
    y0, y1, x0, x1 = min(ys), max(ys), min(xs), max(xs)
    seg = max(1, (x1 - x0 + 1) // cells)

    vals = []
    for cx in range(x0, x1 + 1, seg):
        cx_end = min(x1, cx + seg - 1)
        cell_mask = [mask[y][x] for y in range(y0, y1 + 1) for x in range(cx, cx_end + 1)]
        if sum(cell_mask) < 10:  # ignore cells with only a sliver of a glyph
            continue
        block = [lums[y][x] for y in range(y0, y1 + 1) for x in range(cx, cx_end + 1)]
        vals.append(contrast(max(block), min(block)))
    vals.sort()
    return {
        "glyph_px": len(glyph),
        "glyph_peak_lum": round(sorted(glyph)[int(len(glyph) * 0.995)], 4),
        "cells": len(vals),
        "cr_median": round(vals[len(vals) // 2], 2),
        "cr_p05": round(vals[max(0, int(len(vals) * 0.05))], 2),
        "cr_min_cell": round(vals[0], 2),
    }


def main():
    rows, thumbs = [], []
    w, h = MASTER
    geom = geometry(w, h)
    for bname, plate in make_backgrounds(w, h).items():
        for treatment in TREATMENTS:
            text_img, size = draw_text(plate, treatment, geom)
            bg_img = apply_treatment(plate, treatment, geom)
            text_feed = text_img.resize(FEED, Image.LANCZOS)
            bg_feed = bg_img.resize(FEED, Image.LANCZOS)
            rows.append(
                {
                    "background": bname,
                    "treatment": treatment,
                    "font_px_at_master": size,
                    "feed_size": list(FEED),
                    **measure(bg_feed, text_feed),
                }
            )
            thumbs.append((bname, treatment, text_feed))

    with open(os.path.join(OUT, "text-on-photo-results.json"), "w") as f:
        json.dump(rows, f, indent=2, ensure_ascii=False)

    lines = ["background  treatment  glyph_px  peak_lum  cells  CR_median  CR_p05  CR_min_cell"]
    for r in rows:
        lines.append(
            "{:<11}  {:<9}  {:>8}  {:>8}  {:>5}  {:>9}  {:>6}  {:>11}".format(
                r["background"], r["treatment"], r["glyph_px"], r["glyph_peak_lum"],
                r["cells"], r["cr_median"], r["cr_p05"], r["cr_min_cell"],
            )
        )
    with open(os.path.join(OUT, "text-on-photo-results.txt"), "w") as f:
        f.write("\n".join(lines) + "\n")

    s = 4
    cw, ch = FEED[0] * s, FEED[1] * s
    sheet = Image.new("RGB", (4 * (cw + 10) + 10, 3 * (ch + 22) + 10), (60, 60, 60))
    d = ImageDraw.Draw(sheet)
    small = ImageFont.load_default()
    for i, (bname, treatment, feed) in enumerate(thumbs):
        r, c = divmod(i, 4)
        x, y = 10 + c * (cw + 10), 10 + r * (ch + 22)
        sheet.paste(feed.resize((cw, ch), Image.NEAREST), (x, y + 18))
        d.text((x, y + 2), "%s / %s" % (bname, treatment), fill=(240, 240, 240), font=small)
    sheet.save(os.path.join(OUT, "text-on-photo-grid.png"))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
```

## 확인 이미지 (003)

210×118에서 4배로 확대한 12칸이다. 밝은 판의 bare에서 글자가 사라지고, 같은 판의 outline에서 살아나는 것을 눈으로 대조했다.

![text on photo grid](text-on-photo-grid.png)


## 004 — 제목 길이 예산 (한글·영문 글자 폭)

- 스크립트: `title_length_fixture.py` (Pillow만 필요)
- 글꼴: 한글은 Noto Sans KR이 필요하다. `https://github.com/google/fonts/raw/main/ofl/notosanskr/NotoSansKR%5Bwght%5D.ttf` 에서 받아 `/workspace/fonts/NotoSansKR.ttf`에 두면 된다(약 10MB, 저장소에는 넣지 않았다). 라틴은 시스템 DejaVu Sans.
- 하는 일: 14·16·18px와 320~430px 상자에서 한 줄에 들어가는 글자 수를 재고, 우리 제목 템플릿 9개의 줄 수를 390px·360px에서 센다.
- 실행: `python3 title_length_fixture.py`
- 산출물: `title-length-results.txt`, `title-length-results.json`
- 해석은 [004 회차 리포트](../004-title-length-budget.md)에 있다.

## 결과 (원시 출력, 004)

```

script  size  width  chars_per_line
ko        14    320              30
ko        14    360              34
ko        14    390              37
ko        14    430              41
ko        16    320              27
ko        16    360              30
ko        16    390              32
ko        16    430              36
ko        18    320              23
ko        18    360              27
ko        18    390              28
ko        18    430              32
en        14    320              45
en        14    360              51
en        14    390              55
en        14    430              60
en        16    320              39
en        16    360              45
en        16    390              48
en        16    430              53
en        18    320              35
en        18    360              39
en        18    390              43
en        18    430              48

script  chars  width@16  lines@390  lines@360  title
ko         12     154.2          1          1  수수료가 수익을 먹는다
ko         13     157.7          1          1  이 전투가 왕조를 끝냈다
ko         10     124.8          1          1  명은 조선을 버렸다
ko         17     194.4          1          1  세계가 인정한 야구공, 그 이유
ko         29     322.9          1          1  이 수수료 하나가 10년 수익의 3분의 1을 가져간다
en         29     241.1          1          1  The Fee That Eats Your Return
en         31     265.0          1          1  The Battle That Ended a Dynasty
en         39     312.9          1          1  One Fee, a Third of Your 10-Year Return
en         50     429.1          2          2  Why This Fund's 0.9% Fee Costs More Than You Think
```

## 스크립트 (004)

```python

#!/usr/bin/env python3
"""Title length budget fixture (packaging round 004).

YouTube documents a 100-character limit on titles but says nothing about where
a title is cut on screen. Google's search documentation does say title links are
"truncated ... typically to fit the device width", i.e. truncation is a pixel
budget, not a character count. This fixture measures that budget for the two
scripts we publish in: how many characters fit on one line of a phone-width
title box, and how many lines our own title templates need.

Fonts: Noto Sans KR (variable, default instance) for Korean, DejaVu Sans for
Latin. Sizes 14/16/18 px stand in for a feed title at default text size; the
absolute numbers depend on the app, the ratios do not.
"""

import json
import os

from PIL import ImageFont

KR = "/workspace/fonts/NotoSansKR.ttf"
LAT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
OUT = os.path.dirname(os.path.abspath(__file__))

SIZES = [14, 16, 18]
WIDTHS = [320, 360, 390, 430]

KR_SAMPLE = "수수료가 수익을 먹는다 조선을 버린 명의 결정 세계가 인정한 야구공 오늘의 선택이 십 년 뒤를 바꾼다"
LAT_SAMPLE = "The fee that eats your return and the decision that ended a dynasty today"

TITLES = [
    ("ko", "수수료가 수익을 먹는다"),
    ("ko", "이 전투가 왕조를 끝냈다"),
    ("ko", "명은 조선을 버렸다"),
    ("ko", "세계가 인정한 야구공, 그 이유"),
    ("ko", "이 수수료 하나가 10년 수익의 3분의 1을 가져간다"),
    ("en", "The Fee That Eats Your Return"),
    ("en", "The Battle That Ended a Dynasty"),
    ("en", "One Fee, a Third of Your 10-Year Return"),
    ("en", "Why This Fund's 0.9% Fee Costs More Than You Think"),
]


def font(script, size):
    return ImageFont.truetype(KR if script == "ko" else LAT, size)


def chars_fit(script, size, width):
    f = font(script, size)
    sample = KR_SAMPLE if script == "ko" else LAT_SAMPLE
    n = 0
    while n < len(sample) and f.getlength(sample[: n + 1]) <= width:
        n += 1
    return n


def wrap_lines(script, size, width, text):
    f = font(script, size)
    lines, cur = 1, ""
    for ch in text:
        if f.getlength(cur + ch) > width and cur:
            lines += 1
            cur = ch
        else:
            cur += ch
    return lines


def main():
    rows = {"chars_per_line": [], "titles": []}
    for script in ("ko", "en"):
        for size in SIZES:
            for width in WIDTHS:
                rows["chars_per_line"].append(
                    {
                        "script": script,
                        "size_px": size,
                        "box_width_px": width,
                        "chars_fit_one_line": chars_fit(script, size, width),
                    }
                )
    for script, text in TITLES:
        f16 = font(script, 16)
        rows["titles"].append(
            {
                "script": script,
                "title": text,
                "chars": len(text),
                "width_px_at_16": round(f16.getlength(text), 1),
                "lines_at_390_16px": wrap_lines(script, 16, 390, text),
                "lines_at_360_16px": wrap_lines(script, 16, 360, text),
            }
        )

    with open(os.path.join(OUT, "title-length-results.json"), "w") as f:
        json.dump(rows, f, indent=2, ensure_ascii=False)

    lines = ["script  size  width  chars_per_line"]
    for r in rows["chars_per_line"]:
        lines.append(
            "{:<6}  {:>4}  {:>5}  {:>14}".format(
                r["script"], r["size_px"], r["box_width_px"], r["chars_fit_one_line"]
            )
        )
    lines.append("")
    lines.append("script  chars  width@16  lines@390  lines@360  title")
    for r in rows["titles"]:
        lines.append(
            "{:<6}  {:>5}  {:>8}  {:>9}  {:>9}  {}".format(
                r["script"], r["chars"], r["width_px_at_16"], r["lines_at_390_16px"],
                r["lines_at_360_16px"], r["title"],
            )
        )
    with open(os.path.join(OUT, "title-length-results.txt"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
```

## 116 — 두 줄 썸네일 정렬의 시작점 이동

- `alignment_116.py` — 210×118·폰트 7%(한글 1자 7.62px) 기준 줄 배분 6종의 둘째 줄 시작점 이동을 계산한다.
- `alignment_116.txt` · `alignment_116.json` — 표와 계산값(`balance_min_for_center_12ch` = 0.825).
- 재현: `python3 fixtures/alignment_116.py`

## 117 — 테두리 대비를 두 테마 표면에서 재다

- `edge_theme_117.py` — 회색 스윕의 WCAG 대비를 `#FFFFFF`·`#0F0F0F`에 대해 계산하고, 단일 회색의 최악값 상한(임의 배경 4.58 · 두 표면 4.38)을 구한다. 이어서 210×118 타일을 테두리 폭 0·2·4px로 렌더해 JPEG q80으로 다시 저장한 뒤 경계 대비를 잰다.
- `edge_theme_117.txt` · `edge_theme_117.json` — 45조합 측정값(`candidates`·`ceiling`·`measured`).
- `edge-theme-117-check.png` — 렌더 결과 확인 이미지(2배 확대, 45칸).
- 재현: `python3 fixtures/edge_theme_117.py`

## 118 — 둥근 모서리와 2px 테두리

- `rounding_118.py` — 210×118 카드에 둥근 마스크(반지름 0·4·8·12·16px)를 씌우고, 테두리를 ① 사각 링 ② 라운드 경로 두 방식으로 그려 경계 1px 안쪽 1,452개 지점에서 테두리 색 비율을 잰다. 8px 여백 상자가 둥근 모서리 안에 남는지(`m ≥ 0.293r`)도 함께 계산한다.
- `rounding_118.txt` · `rounding_118.json` — 10조합 측정값과 여백 필요치.
- `rounding-118-check.png` — 사각/경로 두 줄 × 반지름 5단 확인 이미지.
- 재현: `python3 fixtures/rounding_118.py`

## 119 — 정본 값 재유도 감사

- `rederive_119.py` — v1.20 정본의 값 25개를 규격이 적어 둔 식(`font_pct_required_formula`·`min_width_for_1px_stroke_at_7pct`·`ctr_avd_break_even`·`em_coefficients` 등)으로 다시 계산해 값과 대조한다. 비교 종류는 `equal`·`ge`·`le`·`none`.
- `rederive_119.txt` · `rederive_119.json` — 25건 표(일치 19 · 불일치 3 · 해당없음 3).
- 재현: `python3 fixtures/rederive_119.py`

## 120 — 세로 영상의 4:5 피드 크롭과 파일 크기

- `crop45_120.py` — 3840×2160 16:9 레이아웃(블록 폭 상한 89%)을 4:5 가운데 크롭(1728×2160)에 넣고, 잉크 픽셀과 온전한 글자 수를 센다. 블록 폭 17.4/37.9/46.0/55.5% 네 케이스.
- `crop45_120.txt` · `crop45_120.json` — 케이스 표와 210 환산 폭(94.5px).
- `crop45-120-check.png` — 실패 케이스(블록 55.5%)의 16:9 원본과 4:5 크롭 나란히.
- `filesize_120.py` — 3840×2160·1280×720에서 단색·사진형·디테일형 3콘텐츠를 PNG와 JPEG q95/90/85/80/70으로 인코딩해 바이트를 잰다(30조합).
- `filesize_120.txt` · `filesize_120.json` · `filesize-120-check.png`
- 재현: `python3 fixtures/crop45_120.py` · `python3 fixtures/filesize_120.py`

## 122 — 조사가 먹는 음절·폭

- `particles_122.py` — 090의 실제 제목 24건과 판정어 24건에서 어절 끝 조사를 떼고, v1.22 계수(한글 0.922em·공백 0.229em·숫자 0.578em)로 음절·폭 변화를 계산한다. 조사 목록 32개, 긴 것부터 매칭.
- `particles_122.txt` · `particles_122.json` — 행별 조사 목록·음절·em·절감률, 판정어 분석.
- 재현: `python3 fixtures/particles_122.py`

## 123 — 재유도 감사를 현행 정본에 묶다

- `rederive_119.py`(갱신) — 정본 경로 고정을 없애고 `spec_loader.newest_spec_path()`로 현행 판을 읽는다. 결과 JSON에 `audited_spec`·`spec_version`을 남긴다. `em_formula` 항목은 옛 계수 하드코딩 대신 **문자열에서 계수를 파싱**해 계수 표와 비교한다(그 결과 불일치 3 → 2).
- 재현: `python3 fixtures/rederive_119.py`

## 124 — 감사 스크립트의 정본 결속 점검

- `specref_124.py` — packaging의 모든 `.py`에서 `spec_vNN.json` 참조를 뽑아, 감사(audit·consistency·rederive·specref)가 현행 정본을 읽는지 분류한다. `canon_at_round`(그 회차 시점의 정본)와 비교해 고정 경로를 찾는다.
- `specref_124.txt` · `specref_124.json` — 46개 스크립트 분류표.
- `spec_consistency_114.py`(갱신) — 고정 경로(v1.18)를 없애고 현행 정본을 읽는다. `font_pct_min_scope`·`num_h_px_scope`를 읽어 범위로 해소된 쌍을 양립으로 판정한다.
- `spec_consistency_114.txt` · `.json`(재실행) — 감사 대상 v1.23 · 모순 0건 · 한쪽 우선 3건 · 양립 7건.
- 재현: `python3 fixtures/specref_124.py` · `python3 fixtures/spec_consistency_114.py`

## 125 — 확장 쌍 감사 (새 절 포함)

- `spec_consistency_125.py` — 114의 10쌍이 다루지 않은 v1.19~v1.23 절(라운딩·세로 크롭·업로드·조사·판정 화면비)을 9쌍으로 감사한다. 현행 정본을 읽고(`newest_spec_path`), `judge.aspect_scope` 같은 범위 필드를 스스로 읽는다.
- `spec_consistency_125.txt` · `spec_consistency_125.json` — 9쌍 판정(모순 0 · 한쪽 우선 1 · 양립 8).
- 재현: `python3 fixtures/spec_consistency_125.py`

## 126 — 판정어와 겹침 예산

- `overlap_budget_126.py` — 090의 판정어 24건을 7음절 첫 고정(106)과 20% 겹침 상한(085)에 대입해, 판정어가 차지하는 음절·폭 비중과 남는 새 정보량을 계산한다.
- `overlap_budget_126.txt` · `overlap_budget_126.json` — 24건 표(평균 2.71음절 · 20% 초과 20건 · 새 정보 4.3음절).
- 재현: `python3 fixtures/overlap_budget_126.py`

## 127 — 판정어 겹침 예외 반영

- `spec_consistency_125.py`(갱신) — 10번째 쌍(겹침 20% vs 판정어를 썸네일에)을 추가했다. `overlap_exempt_verdict`가 있으면 양립(판정어 예외)으로 판정한다.
- `spec_consistency_125.txt` · `.json`(재실행) — v1.25 · 10쌍 · 모순 0 · 한쪽 우선 1 · 양립 9.
- 재현: `python3 fixtures/spec_consistency_125.py`

## 128 — 정본 계보 감사

- `guide_128.py` — change_log 70항목의 `field_covers` 경로를 정본에서 하나씩 해소하고, 18개 절마다 계보 표기(change_log / source / 둘 다 / 없음)를 분류한다.
- `guide_128.txt` · `guide_128.json` — 미해소 0건 · 절 지도(최초 회차·키 수) · malformed source 목록.
- 재현: `python3 fixtures/guide_128.py`

## 129 — 계보 형식 검사 추가

- `guide_128.py`(갱신) — `source` 배열 값이 3자리 회차인지 검사하는 항목을 추가했다(128에서는 사람이 눈으로 찾았다).
- `guide_128.txt` · `.json`(재실행) — v1.26 · change_log 72 · 미해소 0 · malformed 0.
- 재현: `python3 fixtures/guide_128.py`

## 130 — 제목 숫자 사용 실태

- `numbers_130.py` — 090의 제목 24건에서 숫자를 뽑아 종류(개수·금액·기간·퍼센트·무단위)·정밀도(소수 여부)·둥근 수 여부를 분류한다.
- `numbers_130.txt` · `numbers_130.json` — 24건 행별 숫자 목록(숫자 있는 제목 18 · 2개 이상 8 · 소수 0 · 둥근 수 29/30).
- 재현: `python3 fixtures/numbers_130.py`

## 131 — 숫자 지표 승격

- 새 픽스처 없음. `numbers_130.py`(130)와 `guide_128.py`·`spec_consistency_125.py`를 v1.27 기준으로 재실행해 확인했다.
- 재현: `python3 fixtures/numbers_130.py` · `python3 fixtures/guide_128.py` · `python3 fixtures/spec_consistency_125.py`

## 132 — 정본 회귀 검사 (제목 24건 전체)

- `audit_titles_132.py` — v1.27 정본의 제목 규칙 9개(음절·폭·판정어 창·판정어 음절·숫자 단위·소수·금지 문장부호·?/!·조사)를 090의 제목 24건에 한꺼번에 적용해 규칙별·제목별 위반을 센다.
- `audit_titles_132.txt` · `audit_titles_132.json` — 24건 표(무위반 17 · 음절 초과 6 · 조사 6 · 판정어 1).
- 재현: `python3 fixtures/audit_titles_132.py`

## 133 — A/B 테스트 노출 검정력

- `ab_power_133.py` — 두 비율 검정(양측 α=0.05, 검정력 0.80)으로 기준 CTR 2·4·6·10%에서 +0.5·+1·+2pp와 정본 검출 하한 10% 상대 차이를 잡는 데 필요한 arm당·총 노출과 일수(하루 500·1,000·3,000노출)를 계산한다. 3변형은 α/2 보정.
- `ab_power_133.txt` · `ab_power_133.json` — 표와 원시 값.
- 재현: `python3 fixtures/ab_power_133.py`

## 134 — v1.28 정합 검사

- `spec_consistency_134.py` — v1.28의 새 `experiment` 절 값 10건, `operations`와의 표류 0(변형 수·기간), `variant_detect_floor_role`, `title.particle_strip_scope`, 640/1280 두 해상도 하한의 분리, change_log C75~C78, 로더 `EXPECTED_MIN_VERSION`과 README 첫 줄, 그리고 132 감사 재실행 결과 불변까지 29개를 검사한다. 고정 경로·하드코딩 기대값 없이 `newest_spec_path()`로 현행 정본을 읽는다.
- `spec_consistency_134.txt` · `spec_consistency_134.json` — 29/29 통과 기록.
- 재현: `python3 fixtures/spec_consistency_134.py`

## 135 — 음절 블랙리스트 크기 재검증

- `blacklist_size_135.py` — 087 목록의 sha256·크기를 정본과 대조하고, 090 제목 24건의 고유 음절 97자를 10·11·13·14px SemiBold로 렌더해 침식 기반 최소 획과 잉크 비율을 잰다. 10px 미달 집합과 목록의 대칭차, 13px에서 살아나는 음절 수를 낸다.
- `blacklist_size_135.txt` · `blacklist_size_135.json` — 표와 행별 값.
- `blacklist_size_135_img.py` · `blacklist_size_135_check.png` — 같은 음절을 10px과 13px로 8배 확대해 나란히 놓은 확인 이미지(계·으·승·기·예·서·협·절).
- 재현: `python3 fixtures/blacklist_size_135.py && python3 fixtures/blacklist_size_135_img.py`

## 136 — 13px 음절 목록 전수 스윕

- `syllable_13px_136.py` — 가~힣 11,172자를 13px SemiBold로 재고, 2px 미달 후보만 14px로 다시 재서 두 크기 모두 미달인 46자만 목록으로 남긴다(135 P0-3 규칙). 목록은 `syllable_risk_13px.json`.
- `syllable_13px_136.txt` · `syllable_13px_136.json` — 단계별 수치, 초성 분포, 옛 목록과의 대칭차, 목록 sha256.
- `old_list_confirm_136.py` · `.txt` · `.json` — 087 목록 1,263자를 11px로 재검해 두 크기 일치분(528자)과 잡음(735자)을 가른다.
- `syllable_13px_136_img.py` · `syllable_13px_136_check.png` — 목록 앞 8자를 13px·14px로 8배 확대한 확인 이미지.
- 재현: `python3 fixtures/syllable_13px_136.py && python3 fixtures/old_list_confirm_136.py && python3 fixtures/syllable_13px_136_img.py`

## 137 — v1.29 정합 검사

- `spec_consistency_137.py` — 세 목록(옛 1,263 · 확인분 528 · 13px 46)의 sha256과 크기를 실제 파일에서 다시 계산해 정본 기재값과 대조하고, 부분집합 관계, 크기 범위 필드, 두 크기 획 규칙, 136의 11px 확인 결과(528+735=1,263), change_log C79~C81, 로더·README 표기를 21개 검사로 확인한다.
- `spec_consistency_137.txt` · `spec_consistency_137.json` — 21/21 통과 기록.
- `syllable_risk_10px_confirmed.json` — 옛 목록 1,263자 중 11px에서도 미달인 528자(정본 `risk_syllable_list_path_trimmed`).
- 재현: `python3 fixtures/spec_consistency_137.py`

## 132 정정 — 숫자 규칙 위반 수의 계산 기준

- `count_basis_132corr.py` — 090 제목 24건에서 같은 규칙을 여섯 가지 기준(제목/판정어 × 숫자 토큰/숫자 문자/수량 표현)으로 세어, 131 §3의 8건과 §2의 5건이 각각 어떤 기준인지 재현한다.
- `count_basis_132corr.txt` · `.json` — 8(제목 숫자 토큰) · 9(제목 숫자 문자) · 5(제목 수량 표현) · 판정어만 0/2/4.
- 재현: `python3 fixtures/count_basis_132corr.py`

## 138 — 썸네일-제목 조합의 예산

- `payload_138.py` — 090 제목 24건에서 판정어 음절과 남는 새 정보(payload = 7 − 판정어), 제목의 숫자 보유 여부를 계산한다.
- `payload_138.txt` · `payload_138.json` — 행별 값과 집계(판정어 평균 2.71 · payload 평균 4.29 · 4.3 이상 12/24 · 숫자 보유 18/24).
- 재현: `python3 fixtures/payload_138.py`

## 139 — v1.30 정합 검사

- `spec_consistency_139.py` — v1.30의 `congruence` 절 6항목, 썸네일 숫자 반복 0, 그림-제목 일치 필드, **payload 하한 = 7 − 판정어 상한 4 = 3.0** 유도, 하한 미달 집합 = 판정어 초과 집합(1건) 일치, payload 평균 4.29 재현, change_log C82~C84, 로더·README 표기를 22개 검사로 확인한다.
- `spec_consistency_139.txt` · `spec_consistency_139.json` — 22/22 통과 기록.
- 재현: `python3 fixtures/spec_consistency_139.py`

## 140 — 세로·정사각 크롭 기하

- `shorts_crop_140.py` — 9:16(1080×1920·2160×3840)을 4:5로, 16:9(1280×720)를 1:1로 자를 때 보이는 영역·손실 비율·안전 띠를 계산하고, 4:5 판정 크기(94.5×118)에서 결정적 텍스트 6.3%의 px를 낸다.
- `shorts_crop_140.txt` · `shorts_crop_140.json` — 표와 값(4:5 손실 29.7%·위아래 각 14.8%, 1:1 손실 43.8%·좌우 각 21.9%, 7.43px).
- `shorts_crop_140_check.png` — 9:16 프레임에 4:5 창과 잘리는 띠를 그린 확인 이미지.
- 재현: `python3 fixtures/shorts_crop_140.py`

## 141 — 표면 규칙 정합 검사

- `spec_consistency_141.py` — 저장값을 믿지 않고 종횡비에서 두 안전 띠를 다시 계산해(14.84·21.88) 정본과 대조하고, Shorts가 높이 하한만 갖고 폭 하한이 없으며 A/B 대상이 아닌지, 팟캐스트 해상도를 지어내지 않았는지, 크롭 기준이 가정으로 기록됐는지, 140 픽스처가 같은 손실(29.6875%)을 내는지 23개 검사로 확인한다.
- `spec_consistency_141.txt` · `spec_consistency_141.json` — 23/23 통과 기록.
- 재현: `python3 fixtures/spec_consistency_141.py`
