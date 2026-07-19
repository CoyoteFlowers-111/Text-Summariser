# 📝 AI Text Summarizer

A full-stack extractive summarizer: paste in a long article or any
text, choose how many sentences you want back, and it identifies and
returns the most important ones — using the same core algorithm
behind the classic **TextRank** method. No calls to an external AI
API, no model downloads, runs instantly and entirely offline.

**Stack:** Flask (backend + API) · scikit-learn (TF-IDF + cosine similarity) · numpy (PageRank-style ranking) · vanilla HTML/CSS/JS (frontend)

## How it works

1. The input text is split into sentences.
2. Each sentence is vectorized with TF-IDF, and a similarity matrix
   is built from pairwise cosine similarity between all sentences.
3. That similarity matrix is treated as a graph, and the same
   PageRank algorithm Google used for ranking web pages is run over
   it — sentences that are "central" (similar to many other
   important sentences) get higher scores. This is the essence of
   the TextRank algorithm.
4. The top-N highest scoring sentences are picked and returned **in
   their original order**, so the summary still reads coherently.

## Install & run

```bash
git clone https://github.com/<your-username>/text-summarizer.git
cd text-summarizer
pip install -r requirements.txt
python app.py
```

Open **http://127.0.0.1:5000**, paste in some text, hit Summarize.

## Project structure

```
text-summarizer/
├── app.py              # sentence splitting, TF-IDF, TextRank scoring, API
├── requirements.txt
├── templates/
│   └── index.html
└── static/
    ├── app.js
    └── style.css
```

## Notes

- This is **extractive** summarization (it selects real sentences
  from the source text), not **abstractive** summarization (which
  would generate new sentences, the way a large language model
  does). Extractive summaries are guaranteed to be factually
  accurate to the source, since every sentence is copied verbatim.
- Works best on well-structured text (articles, essays, reports)
  with at least ~8-10 sentences — shorter inputs are returned as-is
  since there's nothing meaningful to compress.

## License

MIT — see [LICENSE](LICENSE).
