# Code and rebuilding

[Massing](https://github.com/ibuilder/massing) supplies the IFC scaffold, the section cuts and the model checks. You also need Python 3.13, LibreOffice and Chrome.

```sh
git clone https://github.com/ibuilder/voussoir && cd voussoir
git clone https://github.com/ibuilder/massing
export MASSING=$PWD/massing
pip install -r requirements.txt
./rebuild.sh                     # models, workbooks, pictures, sheets, pages: about fifteen minutes
./run.sh -m pytest tests         # geometry, statics, files
python3 tests/browser.py         # every page, desktop and phone
```

| Path | Job |
| --- | --- |
| `voussoir/program.py` | Every main size. Change this first |
| `voussoir/geo.py` | Pointed arches, stones, vault webs, the IFC writer |
| `voussoir/model.py`, `build.py` | Walls, piers, vaults, flyers, towers |
| `voussoir/systems.py`, `loads.py` | Services and the sums that size them |
| `voussoir/support.py` | Support building, rooms and services |
| `voussoir/chapel.py` | Parish chapel from the aisle stones |
| `voussoir/scribe.py` | Trims stones to fit their neighbors |
| `voussoir/grounds.py` | Site levels, paving, mains, pond |
| `voussoir/works.py` | Cranes, scaffold, yard |
| `voussoir/statics.py` | Line-of-push checks |
| `proforma.py`, `schedule.py`, `draw.py` | Workbooks and sheets |
| `tests/clash_systems.py` | Finds collisions and records the openings |
| `tools/` | Pictures, 3D export and the web pages |

Guide pages are written in `tools/guide`. Numbers in them are filled in from the results, so edit there and not in `docs/`.
