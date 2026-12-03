#!/usr/bin/env python3
"""Entrypoint for news-image-20261203: copy the shipped front page to
the output directory as entry.png (stdlib only)."""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
SRC = os.path.join(HERE, "entry.png")

if not os.path.isfile(SRC):
    raise SystemExit("entry.png missing next to main.py")
os.makedirs(OUT, exist_ok=True)
shutil.copyfile(SRC, os.path.join(OUT, "entry.png"))
print(f"wrote entry.png ({os.path.getsize(SRC)} bytes)")
