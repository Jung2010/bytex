#!/usr/bin/env python3
"""Round 141 - consistency check for the surface rules (C85-C87).

Recomputes both safe bands from the aspect ratios instead of trusting the stored
numbers, checks that the Shorts floor is a height and not a width, that Shorts
carries no A/B path, that the crop anchor is recorded as an assumption, and that
140's fixture still produces the same geometry. Writes spec_consistency_141.*
"""
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import spec_loader as SL

SPEC = json.load(open(SL.newest_spec_path(), encoding="utf-8"))
SF = SPEC.get("surfaces", {})
VER = SPEC["spec_version"]
CHECKS = []


def chk(name, ok, got, want):
    CHECKS.append({"check": name, "ok": bool(ok), "got": got, "want": want})


chk("loader_expected_min_version", SL.EXPECTED_MIN_VERSION == VER, SL.EXPECTED_MIN_VERSION, VER)
first = next((l for l in open(os.path.join(ROOT, "README.md"), encoding="utf-8") if "현행 정본" in l), "")
chk("readme_current_canon_line", ("(v%s)" % VER) in first, first.strip(), "(v%s)" % VER)
chk("supersedes_points_to_v130", SPEC["supersedes"] == "1.30"
    and os.path.exists(os.path.join(ROOT, "139-spec-v130", "spec_v130.json")), SPEC["supersedes"], "1.30")

band_v = round(100 * (1 - (5 / 4) / (16 / 9)) / 2, 2)
band_s = round(100 * (1 - 720 / 1280) / 2, 2)
chk("vertical band recomputes", abs(SF.get("vertical_safe_band_pct", 0) - band_v) < 0.01,
    SF.get("vertical_safe_band_pct"), band_v)
chk("square band recomputes", abs(SF.get("square_safe_band_pct", 0) - band_s) < 0.01,
    SF.get("square_safe_band_pct"), band_s)

chk("video floor is a width", SF.get("video_16x9", {}).get("min_width_px") == 640,
    SF.get("video_16x9", {}).get("min_width_px"), 640)
chk("shorts floor is a height", SF.get("shorts_9x16", {}).get("min_height_px") == 640,
    SF.get("shorts_9x16", {}).get("min_height_px"), 640)
chk("shorts has no width floor", "min_width_px" not in SF.get("shorts_9x16", {}),
    "min_width_px" in SF.get("shorts_9x16", {}), False)
chk("shorts aspect", SF.get("shorts_9x16", {}).get("aspect") == "9:16", SF.get("shorts_9x16", {}).get("aspect"), "9:16")
chk("shorts carries no A/B", SF.get("shorts_9x16", {}).get("ab_test") is False,
    SF.get("shorts_9x16", {}).get("ab_test"), False)
chk("podcast aspect", SF.get("podcast_1x1", {}).get("aspect") == "1:1", SF.get("podcast_1x1", {}).get("aspect"), "1:1")
chk("podcast has no invented resolution", SF.get("podcast_1x1", {}).get("target_px") is None,
    SF.get("podcast_1x1", {}).get("target_px"), None)
chk("crop anchor recorded as an assumption", SF.get("crop_anchor_assumed") == "center",
    SF.get("crop_anchor_assumed"), "center")

chk("upload note scopes 640 to video", "영상" in SPEC["upload"]["min_width_px_note"]
    and "Shorts" in SPEC["upload"]["min_width_px_note"], SPEC["upload"]["min_width_px_note"][:40], "mentions both")
chk("judge stays 16:9 scoped", SPEC["judge"]["aspect_scope"] == "16:9_only", SPEC["judge"]["aspect_scope"], "16:9_only")

subprocess.run([sys.executable, os.path.join(ROOT, "fixtures", "shorts_crop_140.py")], capture_output=True)
G = json.load(open(os.path.join(ROOT, "fixtures", "shorts_crop_140.json"), encoding="utf-8"))
chk("140 loss share reproduces (exact 29.6875)", abs(G["rows"][0]["lost_pct"] - 29.6875) < 0.01,
    G["rows"][0]["lost_pct"], 29.69)
chk("140 per-side band matches canon", round(G["rows"][0]["safe_pct_each"], 2) == SF["vertical_safe_band_pct"],
    round(G["rows"][0]["safe_pct_each"], 2), SF["vertical_safe_band_pct"])
chk("140 square band matches canon", round(G["rows"][2]["safe_pct_each"], 2) == SF["square_safe_band_pct"],
    round(G["rows"][2]["safe_pct_each"], 2), SF["square_safe_band_pct"])

ids = [c["id"] for c in SPEC["change_log"]]
for cid in ("C85", "C86", "C87"):
    chk("change_log has %s" % cid, cid in ids, cid in ids, True)
chk("change_log round 141 entries",
    all(c.get("round") == "141" for c in SPEC["change_log"] if c["id"] in ("C85", "C86", "C87")),
    [c.get("round") for c in SPEC["change_log"] if c["id"] in ("C85", "C86", "C87")], "141")
chk("pending_proposals empty", SPEC.get("pending_proposals") == [], SPEC.get("pending_proposals"), [])

bad = [c for c in CHECKS if not c["ok"]]
lines = ["Round 141 - surface rules consistency check", "",
         "canon v%s · checks %d · failed %d" % (VER, len(CHECKS), len(bad)), ""]
for c in CHECKS:
    lines.append("%-4s %-44s got=%s want=%s" % ("OK" if c["ok"] else "FAIL", c["check"],
                                                json.dumps(c["got"], ensure_ascii=False), json.dumps(c["want"], ensure_ascii=False)))
out = "\n".join(lines)
print(out)
open(os.path.join(ROOT, "fixtures", "spec_consistency_141.txt"), "w").write(out + "\n")
json.dump({"round": 141, "canon_version": VER, "checks": len(CHECKS), "failed": len(bad), "items": CHECKS},
          open(os.path.join(ROOT, "fixtures", "spec_consistency_141.json"), "w"), ensure_ascii=False, indent=1)
sys.exit(1 if bad else 0)
