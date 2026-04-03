import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scanner.prod.stream import runlive


if __name__ == "__main__":
    print("======================================")
    print(" PAPER SCANNER")
    print("======================================")
    runlive()
