#!/usr/bin/env python3
"""Local gate checks for the rain-laundry entry (must be 10/10).

Run: python3 test_entry.py
Checks the make.fun gate (PNG, 1024x1024, <=1 MiB), determinism, the
grader's exact flags (python3 -P -s main.py), stdlib-only entrypoint,
wordlessness (no text-drawing code), README badges, LICENSE, the picture's
key subject pixels, and the 60 s runtime budget.
"""
import hashlib
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, ok, detail))
    print(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(33)
    assert head[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    return (int.from_bytes(head[16:20], "big"),
            int.from_bytes(head[20:24], "big"))


# 1. generator runs and produces a valid 1024x1024 PNG
t0 = time.time()
r = subprocess.run([sys.executable, "gen_image.py"], cwd=HERE,
                   capture_output=True, text=True)
gen_time = time.time() - t0
ok = r.returncode == 0 and (HERE / "entry.png").exists()
size = png_size(HERE / "entry.png") if ok else (0, 0)
check("gen_image.py runs, entry.png is a PNG 1024x1024", ok and size == (1024, 1024),
      f"rc={r.returncode} size={size} {gen_time:.1f}s {r.stderr.strip()[-120:]}")

# 2. gate: at most 1 MiB
nbytes = (HERE / "entry.png").stat().st_size
check("entry.png <= 1 MiB (gate)", nbytes <= 1_048_576, f"{nbytes} bytes")

# 3. entrypoint runs under the grader's exact flags, writes /output/entry.png
with tempfile.TemporaryDirectory() as tmp:
    env = dict(os.environ, MAKEFUN_OUTPUT_DIR=tmp)
    t0 = time.time()
    r = subprocess.run([sys.executable, "-P", "-s", "main.py"], cwd=HERE,
                       capture_output=True, text=True, env=env)
    main_time = time.time() - t0
    out = Path(tmp) / "entry.png"
    ok = r.returncode == 0 and out.exists() and png_size(out) == (1024, 1024)
    check("main.py runs with python3 -P -s, writes valid entry.png",
          ok, f"rc={r.returncode} {main_time:.2f}s {r.stderr.strip()[-120:]}")
    first = sha(out) if out.exists() else ""
    r2 = subprocess.run([sys.executable, "-P", "-s", "main.py"], cwd=HERE,
                        capture_output=True, text=True, env=env)
    second = sha(out) if out.exists() else ""
    # 4. determinism: two runs, byte-identical
    check("main.py deterministic (2 runs byte-identical)",
          r2.returncode == 0 and first == second and first != "",
          f"sha256 {first[:16]}…")

# 5. entrypoint is stdlib-only (no PIL / network / env secrets)
main_src = (HERE / "main.py").read_text()
imports = [ln.strip() for ln in main_src.splitlines()
           if ln.strip().startswith(("import ", "from "))]
bad = [t for t in imports if "PIL" in t or "socket" in t or "urllib" in t
       or "requests" in t or "subprocess" in t]
bad += [t for t in ("os.system", "eval(", "exec(") if t in main_src]
check("main.py stdlib-only, no network, no eval", not bad,
      f"flagged: {bad}" if bad else f"imports: {imports}")

# 6. wordless: no text-drawing code anywhere in the generator
gen_src = (HERE / "gen_image.py").read_text()
bad = [t for t in ("ImageFont", "truetype", ".text(", "load_default", "draw.text")
       if t in gen_src]
check("picture is wordless (no text-drawing code)", not bad,
      f"flagged: {bad}" if bad else "no fonts, no .text() calls")

# 7. README carries the 3 live make.fun badges + bounty link, no placeholder
readme = (HERE / "README.md").read_text()
slug = "u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11"
need = [f"https://make.fun/badge/{slug}.svg",
        f"https://make.fun/badge/{slug}/kertsada-cyber-crime/rain-starts-laundry-image/rank.svg",
        f"https://make.fun/badge/{slug}/kertsada-cyber-crime/rain-starts-laundry-image/reward.svg",
        f"https://make.fun/bounty/{slug}"]
missing = [u for u in need if u not in readme]
check("README has 3 make.fun badges + bounty link, no placeholder",
      not missing and "{owner}" not in readme and "{repo}" not in readme,
      f"missing: {missing}" if missing else "all 4 URLs present")

# 8. OSI license present
lic = (HERE / "LICENSE").read_text()
check("LICENSE is MIT (OSI-approved)", "MIT License" in lic and "Permission is hereby granted" in lic, "")

# 9. key subject pixels are where the gag needs them
from PIL import Image
im = Image.open(HERE / "entry.png").convert("RGB")
px = im.load()


def near(x, y, rgb, tol=60):
    p = px[x, y]
    return all(abs(p[i] - rgb[i]) <= tol for i in range(3))


subjects = [
    ("sun yellow at (155,145)", near(155, 145, (255, 214, 64))),
    ("white shirt at (520,600)", near(520, 600, (250, 250, 248))),
    ("dark cloud at (770,150)", near(770, 150, (64, 70, 84))),
    ("giant drop at (520,420)", near(520, 420, (70, 160, 225))),
    ("puddle at (740,895)", near(740, 895, (150, 190, 215))),
    ("dry grass at (200,900)", near(200, 900, (110, 190, 90))),
    ("owner dress at (940,800)", near(940, 800, (214, 74, 92))),
    ("cat orange at (974,940)", near(974, 940, (232, 138, 60))),
]
bad_subjects = [n for n, okk in subjects if not okk]
check("subject pixels present (sun, shirt, cloud, drop, puddle, grass, dress, cat)",
      not bad_subjects, f"missing: {bad_subjects}" if bad_subjects else "8/8 regions ok")

# 10. runtime budget: both programs well under the grader's 60 s
check("runtime under 60 s (gen + main)", gen_time < 60 and main_time < 60,
      f"gen {gen_time:.1f}s, main {main_time:.2f}s")

passed = sum(1 for _, ok, _ in RESULTS if ok)
print(f"\n{passed}/{len(RESULTS)} checks passed")
sys.exit(0 if passed == len(RESULTS) else 1)
