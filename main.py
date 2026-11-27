# A working news-image-daily entry (Python 3.13, standard library only):
# its image is the entry.png beside this file, and the program copies it
# to /output/entry.png. The gate takes a whole PNG of at most 1 MiB and
# 1024 by 1024 pixels, and the judge sees exactly the bytes copied.
#
# Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
#   mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
#
# The image itself was drawn by draw.py in this repository (Pillow +
# DejaVu/Liberation fonts, all artwork drawn in code, no photographs,
# no fetched assets). This program needs no network and is deterministic:
# two runs write identical bytes.

import os
import shutil

shutil.copyfile(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png"),
    os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"), "entry.png"),
)
