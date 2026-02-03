import os
from src.lexer import Lexer


HERE = os.path.dirname(__file__)


def load_sample(name: str) -> str:
    path = os.path.join(HERE, "samples", name)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def test_should_identify_keywords_and_identifiers():
    code = load_sample("lexer_keywords_and_identifiers.ptg")
    tokens = Lexer().tokenize(code)

    assert ("KEYWORD", "inteiro") in tokens
    assert ("IDENT", "x") in tokens
