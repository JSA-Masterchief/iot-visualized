"""Fetch the pinned Adafruit Eagle files, then re-run every generator that reads them.

    python tools/gen/regen_eagle.py                  fetch + verify + run all generators
    python tools/gen/regen_eagle.py --only batch_samd_1
    python tools/gen/regen_eagle.py --fetch-only

Order mirrors the old scratchpad recipe (regen_ada.sh), then adadev/samd/nrf. The generators rewrite
components/<id>/build.py and component.json; with the pinned inputs the result is byte-identical to the
committed files (check with `git status` / `git diff --stat components`).
batch_adafruit_1.py is deliberately not run: it is a superseded first batch that aborts on the current
Eagle files (its parts are produced by the later batches).
"""
import argparse
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fetch_eagle  # noqa: E402

ORDER = ["batch_adaboards_1", "batch_adafruit_2", "batch_adafruit_3", "batch_adafruit_4", "batch_adafruit_5",
         "batch_adaretry_1", "batch_adaretry_2", "batch_breakouts", "batch_adadev_1", "batch_samd_1", "batch_nrf_1"]

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--fetch-only", action="store_true")
    a = ap.parse_args()
    gens = [g for g in ORDER if not a.only or g in a.only]
    if fetch_eagle.run(only=gens):
        sys.exit("fetch failed; not running generators")
    if a.fetch_only:
        sys.exit(0)
    man = fetch_eagle.load()
    for gen in gens:
        argv = [sys.executable, f"{gen}.py"] + fetch_eagle.arg_paths(man, gen)
        print("running", gen, flush=True)
        r = subprocess.run(argv, cwd=HERE, stdout=subprocess.DEVNULL)
        if r.returncode:
            sys.exit(f"{gen} failed with exit code {r.returncode}")
    print("done")
