"""Rebuild the original folder layout in ./build_tree from the flat files."""
import json, os, shutil

with open("flat_manifest.json") as fh:
    manifest = json.load(fh)
for flat, path in manifest.items():
    target = os.path.join("build_tree", path)
    os.makedirs(os.path.dirname(target), exist_ok=True)
    shutil.copy(flat, target)
# setup.py reads README.rst
shutil.copy("README.md", os.path.join("build_tree", "README.rst"))
print("Done. Next: cd build_tree && pip install .")
