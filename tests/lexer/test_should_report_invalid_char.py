import os
from src.lexer import Lexer


HERE = os.path.dirname(__file__)


def load_sample(name: str) -> str:
    path = os.path.join(HERE, "samples", name)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def test_should_emit_error_for_invalid_character():
    code = load_sample("lexer_invalid_character.ptg")
    tokens = Lexer().tokenize(code)

    assert any(t[0] == "ERROR" for t in tokens)
