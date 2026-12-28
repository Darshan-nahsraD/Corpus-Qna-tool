# Corpus Q&A tool

Search the collected works of Mahatma Gandhi for paragraphs relevant to a
question. The repository contains numbered text volumes, a C++ word dictionary
and a legacy Python script for sending retrieved paragraphs to an OpenAI model.

## Rank paragraphs

Python 3.9 or later is sufficient for retrieval. From the repository root run

```sh
python3 rank.py "education and reform" mahatma-gandhi-collected-works-volume-1.txt -k 5
```

Pass additional volume paths to search them together. Results are JSON lines
with a score, a (book, page, paragraph) location and the paragraph text.
Rows with the same location are joined when adjacent in the input. Supply each
volume once, in its original order. The tokenizer lowercases text and extracts
ASCII letter sequences. Query terms in `unwanted_words.txt` are ignored.

To write the ranked text for the legacy answer script, add
`--export results`. The directory must not already exist. It will contain
`paragraph_0.txt`, `paragraph_1.txt`, and so on. The existing
`api_call.py` reads these files from its current working directory and uses
the older OpenAI Python SDK interface. It requires an API key and a query
file. Review that script and its SDK compatibility before using it. Sending
paragraphs to the API shares their contents with the service.

## Scoring and cost

Each contiguous paragraph is one document. For N paragraphs and a term present
in df paragraphs, IDF is `log((N + 1) / (df + 1)) + 1`. A matching term with
count c contributes `(1 + log(c)) * IDF`. Scores sum contributions over
distinct non-stopword query terms. Ties retain input order. Paragraphs with
no matching terms are omitted.

The first pass counts document frequencies for query terms. The second scores
paragraphs and keeps the best k in a heap. For n paragraphs and f distinct
query terms, scoring takes O(n × f), in addition to tokenizing the input on
both passes and O(n log k) worst-case heap work. Memory includes the current
paragraph, query statistics and up to k result paragraphs.

## Dictionary data

`dict.cpp` and `dict.h` provide the legacy C++ dictionary. Its trie reads
`unigram_freq.csv` and `unwanted_words.txt` relative to the working directory.
The checked-in CSV contains word counts from the text rows of volume 1.
It supplies the legacy dictionary's external counts. The Python ranker computes
document frequencies from the volumes selected for each search.

Regenerate counts for a different selection with

```sh
python3 build_unigrams.py mahatma-gandhi-collected-works-volume-1.txt -o unigram_freq.csv
```

The CSV has a `word,count` header. The stopword file contains one word per
line and can be edited or overridden with `rank.py --stopwords PATH`.

## Verify

```sh
python3 -m unittest -v
```

The tests cover paragraph grouping, IDF scoring, stopword filtering, result
limits and malformed input. The repository does not require a checked-in
executable.
