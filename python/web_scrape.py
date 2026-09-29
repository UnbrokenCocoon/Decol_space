import os
import pickle
from pathlib import Path

import nltk
import requests
from bs4 import BeautifulSoup  # Imported to match the original notebook dependency set.
from nltk.tokenize import sent_tokenize


PROJECT_DIR = Path(__file__).resolve().parent
PICKLE_DIR = PROJECT_DIR / "pickles"

TEXTS = {
    "self_help": {
        "label": "Self-Help",
        "url": "https://www.gutenberg.org/files/935/935-0.txt",
        "pickle_name": "self_help.pkl"
    },
    "thrift": {
        "label": "Thrift",
        "url": "https://www.gutenberg.org/cache/epub/14418/pg14418.txt",
        "pickle_name": "thrift.pkl"
    }
}


def ensure_nltk_data():
    try:
        nltk.data.find("tokenizers/punkt")
    except LookupError:
        nltk.download("punkt")

    try:
        nltk.data.find("tokenizers/punkt_tab")
    except LookupError:
        nltk.download("punkt_tab")


def fetch_and_process_gutenberg_text(url):
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    raw_text = response.text

    start_marker = "*** START OF"
    end_marker = "*** END OF"
    start_idx = raw_text.find(start_marker)
    end_idx = raw_text.find(end_marker)

    if start_idx != -1 and end_idx != -1:
        clean_text = raw_text[start_idx:end_idx]
    else:
        clean_text = raw_text

    clean_text = clean_text.replace("\r\n", " ").replace("\n", " ")
    clean_text = " ".join(clean_text.split())

    return sent_tokenize(clean_text), clean_text


def save_pickle(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as file:
        pickle.dump(data, file)


def main():
    ensure_nltk_data()
    PICKLE_DIR.mkdir(parents=True, exist_ok=True)

    for text_config in TEXTS.values():
        sentences, full_text = fetch_and_process_gutenberg_text(text_config["url"])
        save_pickle(PICKLE_DIR / text_config["pickle_name"], sentences)

        print(f"{text_config['label']} - Total sentences: {len(sentences)}")
        print(f"{text_config['label']} - Full text length: {len(full_text)}")
        print(f"{text_config['label']} - Saved to: {PICKLE_DIR / text_config['pickle_name']}")


if __name__ == "__main__":
    main()
