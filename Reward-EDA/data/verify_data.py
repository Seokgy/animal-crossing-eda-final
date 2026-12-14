import argparse
import csv
import hashlib
from pathlib import Path

root = Path(__file__).resolve().parent.parent
folder = root / "data"
parser = argparse.ArgumentParser()
parser.add_argument("--install-map", action="store_true")
args = parser.parse_args()
with (folder / "metadata/PUBLIC_FILES.csv").open(encoding="utf-8-sig", newline="") as stream:
    rows = list(csv.DictReader(stream))
for row in rows:
    path = (root / row["제출 경로"]).resolve()
    if not path.is_relative_to(folder) or hashlib.sha256(path.read_bytes()).hexdigest() != row["sha256"]:
        raise ValueError(row["제출 경로"])
print("Verified files:", len(rows))
if args.install_map:
    import json
    name = "data/raw/brain/map_790566.nii.gz"
    source = (folder / "neuroscience/map_790566.nii.gz").read_bytes()
    expected = json.loads((root / "code/inputs.json").read_text(encoding="utf-8"))["hashes"][name]
    target = root / "_private" / name
    if hashlib.sha256(source).hexdigest() != expected or not target.resolve().is_relative_to(root):
        raise ValueError(name)
    if not target.exists():
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as stream:
            stream.write(source)
    if target.read_bytes() != source:
        raise FileExistsError(name)
    print("Verified group map in local inputs")
