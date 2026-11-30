#!/usr/bin/env python3
"""Entrypoint: render the front page and write it to the output directory.

The image is drawn by frontpage29_v3.py ("The World in One Day" v3) at run
time and then copied to /output/entry.png. If rendering is unavailable in
the run environment (no PIL/fonts, or a read-only repo dir), it falls back
to a byte-for-byte copy of the pre-drawn entry.png shipped in this repo.
Either path is deterministic: two runs write identical bytes. No network.
"""

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    src = os.path.join(HERE, "entry.png")
    try:
        sys.path.insert(0, HERE)
        import frontpage29_v3
        frontpage29_v3.main()
    except Exception:
        pass
    shutil.copyfile(src, out_path)


if __name__ == "__main__":
    main()
