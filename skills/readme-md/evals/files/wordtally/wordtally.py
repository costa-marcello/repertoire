"""Count the words in a text file. Usage: python wordtally.py <file> [--top <n>]"""

import argparse
import re
from collections import Counter
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(prog="wordtally")
    parser.add_argument("file")
    parser.add_argument("--top", type=int, metavar="N", help="also list the N most common words")
    args = parser.parse_args()
    words = re.findall(r"[a-z']+", Path(args.file).read_text(encoding="utf-8").lower())
    print(f"{len(words)} words")
    for word, count in Counter(words).most_common(args.top or 0):
        print(f"{word} {count}")


if __name__ == "__main__":
    main()
