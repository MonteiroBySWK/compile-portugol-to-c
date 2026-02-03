import os
from src.lexer import Lexer
from src.parser import Parser


HERE = os.path.dirname(__file__)


def load_sample(name: str) -> str:
    path = os.path.join(HERE, "samples", name)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def test_should_parse_assignment():
    code = load_sample("parser_core_happy.ptg")
    tokens = Lexer().tokenize(code)
    ast = Parser(tokens).parse()

    assign = ast["body"][1]
    assert assign["type"] == "Assign"
    assert assign["target"] == "x"
    assert assign["value"]["type"] == "Num"
    assert assign["value"]["value"] == 10
