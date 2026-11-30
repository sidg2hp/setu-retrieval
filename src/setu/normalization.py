"""Conservative training-vocabulary spelling repair; never transliterates English."""
import re

from setu.schemas import clean_text

SPELLINGS = {"kb": "kab", "kese": "kaise", "ktne": "kitne", "kru": "karu"}


def normalize_query(text: str) -> str:
    return re.sub(r"\b[a-zA-Z]+\b", lambda m: SPELLINGS.get(m[0].lower(), m[0]),
                  clean_text(text))
