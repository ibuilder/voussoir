#!/bin/sh
# Everything in order. Takes a few minutes.
set -e
./run.sh build.py > /tmp/build.log 2>&1; ./run.sh tests/clash_systems.py docs/ifc/voussoir-cathedral.ifc --write || true; ./run.sh build.py > /tmp/build.log 2>&1
./run.sh -m voussoir.statics > /dev/null
for f in cathedral:model bay:bay-model temporary-works:works-model; do ./run.sh tools/export.py docs/ifc/voussoir-${f%%:*}.ifc docs/${f##*:}.json; done
./run.sh schedule.py | sed -n 1,2p; ./run.sh proforma.py | tail -3
python3 tools/views.py; python3 tools/pics.py; ./run.sh draw.py
python3 - <<'P'
import fitz, json, pathlib
for n, _ in json.load(open("docs/drawings/index.json")): fitz.open(f"docs/drawings/{n}.pdf")[0].get_pixmap(matrix=fitz.Matrix(1.55, 1.55)).pil_save(f"docs/sheets/{n}.jpg", quality=80)
P
python3 tools/site.py
