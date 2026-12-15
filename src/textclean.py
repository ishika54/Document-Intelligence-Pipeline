import html
import re
import unicodedata


def _shrink_separator(match: re.Match) -> str:
    return "|" + "---|" * (match.group(0).count("|") - 1)


def clean(text: str) -> str:
    text = html.unescape(text)
    text = unicodedata.normalize("NFC", text)
    text = re.sub(r"[ \t]{2,}", " ", text)
    text = re.sub(r"^\|[-:| ]+\|[ ]*$", _shrink_separator, text, flags=re.M)
    return text
