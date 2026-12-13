#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""校验 game-minimal 首页与全部 6 款单文件禅意游戏的 JS 语法及 PWA 预缓存清单"""
import os
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GAMES = ["一笔禅", "墨涌", "字坠", "弹墨", "棋影", "碎镜"]


def check_html(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    scripts = re.findall(r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>", text, flags=re.S | re.I)
    assert scripts, f"No inline script in {path}"
    with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as tf:
        tf.write("\n;\n".join(scripts))
        tmp = tf.name
    try:
        r = subprocess.run(["node", "--check", tmp], capture_output=True, text=True)
        assert r.returncode == 0, f"JS syntax error in {path}: {r.stderr}"
    finally:
        os.remove(tmp)


def main():
    check_html(ROOT / "index.html")
    for g in GAMES:
        gp = ROOT / g / "index.html"
        assert gp.is_file(), f"Missing game file: {gp}"
        check_html(gp)

    sw = (ROOT / "sw.js").read_text(encoding="utf-8")
    for g in GAMES:
        assert f"./{g}/index.html" in sw, f"Game {g} missing from sw.js offline cache"

    print(f"PASS: game-minimal index + all {len(GAMES)} games passed JS syntax and offline SW check.")


if __name__ == "__main__":
    main()
