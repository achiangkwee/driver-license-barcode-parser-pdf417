import pathlib
import sys

# lets `python examples/example.py` run from a fresh clone, no install needed
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from aamva import parse_aamva

text = open("examples/sample-barcode.txt", encoding="utf-8", newline="").read()
result = parse_aamva(text)
print(result)
