"""Rank contiguous paragraphs in the repository's volume files."""
import argparse
import heapq
import json
import math
import re
from collections import Counter
from itertools import groupby
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WORDS = re.compile(r"[a-z]+")
ROW = re.compile(r"^\('([^']+)',\s*(\d+),\s*(\d+),\s*\d+,\s*\d+\)\s*(.*)$")


def tokens(text):
    return WORDS.findall(text.lower())


def paragraphs(paths):
    """Yield (book, page, paragraph), text for each contiguous group."""
    def rows():
        for path in paths:
            with Path(path).open(encoding="utf-8-sig") as source:
                for line_no, line in enumerate(source, 1):
                    if not line.strip():
                        continue
                    match = ROW.match(line.rstrip("\r\n"))
                    if not match:
                        raise ValueError(f"{path}:{line_no}: invalid corpus row")
                    book, page, paragraph, text = match.groups()
                    yield (book, int(page), int(paragraph)), text
    for key, group in groupby(rows(), key=lambda row: row[0]):
        yield key, " ".join(text for _, text in group)


def rank(paths, query, stopwords, limit):
    if limit < 1:
        raise ValueError("limit must be positive")
    terms = sorted(set(tokens(query)) - stopwords)
    if not terms:
        return []
    wanted = set(terms)
    df = Counter()
    total = 0
    for _, text in paragraphs(paths):
        total += 1
        df.update(wanted.intersection(tokens(text)))
    idf = {term: math.log((total + 1) / (df[term] + 1)) + 1
           for term in terms}
    heap = []
    for index, (key, text) in enumerate(paragraphs(paths)):
        counts = Counter(tokens(text))
        score = sum((1 + math.log(counts[t])) * idf[t]
                    for t in terms if counts[t])
        if score:
            item = (score, -index, key, text)
            if len(heap) < limit:
                heapq.heappush(heap, item)
            elif item > heap[0]:
                heapq.heapreplace(heap, item)
    return [(score, key, text) for score, _, key, text
            in sorted(heap, reverse=True)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", help="query text")
    parser.add_argument("volumes", nargs="+", type=Path)
    parser.add_argument("-k", type=int, default=5)
    parser.add_argument("--stopwords", type=Path, default=ROOT / "unwanted_words.txt")
    parser.add_argument("--export", type=Path, help="new directory for paragraph_N.txt files")
    args = parser.parse_args()
    try:
        stopwords = set(tokens(args.stopwords.read_text(encoding="utf-8")))
        results = rank(args.volumes, args.query, stopwords, args.k)
        if args.export:
            args.export.mkdir(parents=True, exist_ok=False)
            for i, (_, _, text) in enumerate(results):
                (args.export / f"paragraph_{i}.txt").write_text(text, encoding="utf-8")
        for score, key, text in results:
            print(json.dumps({"score": round(score, 6), "location": key, "text": text},
                             ensure_ascii=False))
    except (OSError, ValueError) as exc:
        parser.exit(1, f"error: {exc}\n")


if __name__ == "__main__":
    main()
