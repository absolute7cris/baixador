import sys
from pathlib import Path

_PASTA = str(Path(__file__).resolve().parent)
if _PASTA not in sys.path:
    sys.path.insert(0, _PASTA)

from main import main

if __name__ == "__main__":
    main()
