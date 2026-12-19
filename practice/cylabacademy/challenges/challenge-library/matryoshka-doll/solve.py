"""Matryoshka doll: unzip each hidden layer until the file is no longer a ZIP."""

import zipfile
from pathlib import Path

current = Path("download/dolls.jpg")
layer = 1

# A ZIP is read from its end, so the PNG in front of each one is no problem.
while zipfile.is_zipfile(current):
    out = Path(f"download/layer{layer}")
    with zipfile.ZipFile(current) as z:
        z.extractall(out)
        inner = z.namelist()[0]  # every layer here holds exactly one file
    current = out / inner
    print(layer, current)
    layer += 1

print("last file:", current)
