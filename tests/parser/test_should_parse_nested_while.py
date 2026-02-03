import os
from src.lexer import Lexer
from src.parser import Parser

HERE = os.path.dirname(__file__)


def load_sample(name: str) -> str:
    path = os.path.join(HERE, "samples", name)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def test_should_parse_nested_while():
    code = load_sample("parser_nested_while.ptg")
    tokens = Lexer().tokenize(code)
    ast = Parser(tokens).parse()

    while_nodes = [n for n in ast["body"] if n.get("type") == "While"]
    assert len(while_nodes) == 1
    inner = while_nodes[0]["body"][0]
    assert inner.get("type") == "While"
