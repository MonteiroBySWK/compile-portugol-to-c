import os
import pytest
from src.lexer import Lexer
from src.parser import Parser, ParseError


HERE = os.path.dirname(__file__)


def load_sample(name: str) -> str:
    path = os.path.join(HERE, "samples", name)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def test_should_raise_on_missing_entao():
    code = load_sample("parser_missing_entao.ptg")
    tokens = Lexer().tokenize(code)
    with pytest.raises(ParseError):
        Parser(tokens).parse()


def test_should_raise_on_missing_faca():
    code = load_sample("parser_missing_faca.ptg")
    tokens = Lexer().tokenize(code)
    with pytest.raises(ParseError):
        Parser(tokens).parse()


def test_should_raise_on_malformed_param_list():
    code = load_sample("parser_malformed_params.ptg")
    tokens = Lexer().tokenize(code)
    with pytest.raises(ParseError):
        Parser(tokens).parse()
