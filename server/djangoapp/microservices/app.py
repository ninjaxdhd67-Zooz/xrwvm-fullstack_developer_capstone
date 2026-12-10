from pathlib import Path

import nltk
from flask import Flask, jsonify
from nltk.sentiment import SentimentIntensityAnalyzer

app = Flask(__name__)
nltk.data.path.insert(0, str(Path(__file__).resolve().parent))
analyzer = SentimentIntensityAnalyzer(
    lexicon_file="sentiment/vader_lexicon.zip/vader_lexicon/vader_lexicon.txt"
)


@app.get("/")
def home():
    return jsonify(status="ready")


@app.get("/analyze/<path:text>")
def analyze_sentiment(text):
    compound = analyzer.polarity_scores(text)["compound"]
    sentiment = "positive" if compound >= 0.05 else "negative" if compound <= -0.05 else "neutral"
    return jsonify(sentiment=sentiment)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5050)
