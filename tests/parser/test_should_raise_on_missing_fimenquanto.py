import os
import pytest
from src.lexer import Lexer
from src.parser import Parser, ParseError


HERE = os.path.dirname(__file__)


def load_sample(name: str) -> str:
    path = os.path.join(HERE, "samples", name)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def test_should_raise_when_fimenquanto_missing():
    code = load_sample("parser_while_missing_fimenquanto.ptg")
    tokens = Lexer().tokenize(code)
    with pytest.raises(ParseError):
        Parser(tokens).parse()
