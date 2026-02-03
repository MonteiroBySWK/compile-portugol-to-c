import os
from src.lexer import Lexer
from src.parser import Parser


HERE = os.path.dirname(__file__)


def load_sample(name: str) -> str:
    path = os.path.join(HERE, "samples", name)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def test_should_parse_write_statement():
    code = load_sample("parser_core_happy.ptg")
    tokens = Lexer().tokenize(code)
    ast = Parser(tokens).parse()

    write = ast["body"][2]
    assert write["type"] == "Write"
    assert write["expr"]["type"] == "Var"
    assert write["expr"]["name"] == "x"
