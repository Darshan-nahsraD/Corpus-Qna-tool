"""Build the legacy dictionary's word,count CSV from corpus volumes."""
import argparse
import csv
from collections import Counter
from pathlib import Path
from rank import paragraphs, tokens


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("volumes", nargs="+", type=Path)
    parser.add_argument("-o", "--output", required=True, type=Path)
    args = parser.parse_args()
    counts = Counter()
    for _, text in paragraphs(args.volumes):
        counts.update(tokens(text))
    with args.output.open("w", encoding="utf-8", newline="") as target:
        writer = csv.writer(target, lineterminator="\n")
        writer.writerow(("word", "count"))
        writer.writerows(sorted(counts.items()))


if __name__ == "__main__":
    main()
