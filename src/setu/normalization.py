"""Conservative training-vocabulary spelling repair; never transliterates English."""

import re

from setu.schemas import clean_text

SPELLINGS = {"kb": "kab", "kese": "kaise", "ktne": "kitne", "kru": "karu"}


def normalize_query(text: str) -> str:
    text = clean_text(text)

    def repair(match):
        token = match[0]
        if token.lower() == "kb" and (
            token != "kb" or re.search(r"\d+(?:[.,]\d+)?\s*$", text[: match.start()])
        ):
            return token
        return SPELLINGS.get(token.lower(), token)

    return re.sub(r"\b[a-zA-Z]+\b", repair, text)
