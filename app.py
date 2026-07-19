#!/usr/bin/env python3
"""
AI Text Summarizer — Flask + scikit-learn backend
-------------------------------------------------------
A full-stack extractive text summarizer: paste in an article or any
long text, and it picks out the most important sentences using
TF-IDF sentence scoring plus a TextRank-style graph ranking
algorithm. No pretrained language models, no internet required —
pure classic NLP, runs instantly.

Run:
    pip install -r requirements.txt
    python app.py
Then open http://127.0.0.1:5000
"""

import re

import numpy as np
from flask import Flask, jsonify, render_template, request
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

app = Flask(__name__)


def split_sentences(text: str):
    # Simple sentence splitter: splits on ., !, ? followed by whitespace/capital,
    # while trying to avoid breaking on common abbreviations.
    text = re.sub(r"\s+", " ", text.strip())
    raw_sentences = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])", text)
    return [s.strip() for s in raw_sentences if len(s.strip()) > 0]


def textrank_scores(sentences, damping=0.85, max_iter=50, tol=1e-4):
    """Google's PageRank algorithm applied to sentence similarity — the core idea behind TextRank."""
    vectorizer = TfidfVectorizer(stop_words="english")
    tfidf = vectorizer.fit_transform(sentences)
    similarity_matrix = cosine_similarity(tfidf)

    np.fill_diagonal(similarity_matrix, 0)
    row_sums = similarity_matrix.sum(axis=1, keepdims=True)
    row_sums[row_sums == 0] = 1  # avoid divide-by-zero for isolated sentences
    transition_matrix = similarity_matrix / row_sums

    n = len(sentences)
    scores = np.ones(n) / n

    for _ in range(max_iter):
        new_scores = (1 - damping) / n + damping * transition_matrix.T.dot(scores)
        if np.abs(new_scores - scores).sum() < tol:
            scores = new_scores
            break
        scores = new_scores

    return scores


def summarize(text: str, num_sentences: int = 3):
    sentences = split_sentences(text)

    if len(sentences) <= num_sentences:
        return {
            "summary": " ".join(sentences),
            "original_sentence_count": len(sentences),
            "summary_sentence_count": len(sentences),
            "compression_ratio": 100.0,
        }

    scores = textrank_scores(sentences)

    ranked_indices = np.argsort(-scores)[:num_sentences]
    ranked_indices = sorted(ranked_indices)  # restore original reading order

    summary_sentences = [sentences[i] for i in ranked_indices]
    summary = " ".join(summary_sentences)

    original_len = len(text)
    summary_len = len(summary)

    return {
        "summary": summary,
        "original_sentence_count": len(sentences),
        "summary_sentence_count": len(summary_sentences),
        "compression_ratio": round((1 - summary_len / original_len) * 100, 1) if original_len else 0,
    }


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/summarize", methods=["POST"])
def api_summarize():
    data = request.get_json(force=True)
    text = (data.get("text") or "").strip()
    num_sentences = int(data.get("num_sentences") or 3)
    num_sentences = max(1, min(num_sentences, 15))

    if len(text) < 50:
        return jsonify({"error": "Please paste in a longer piece of text (at least a few sentences)."}), 400

    try:
        result = summarize(text, num_sentences)
    except Exception as exc:
        return jsonify({"error": f"Could not summarize: {exc}"}), 400

    return jsonify(result)


if __name__ == "__main__":
    app.run(debug=True)
