import os
from src.lexer import Lexer
from src.parser import Parser


HERE = os.path.dirname(__file__)


def load_sample(name: str) -> str:
    path = os.path.join(HERE, "samples", name)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def test_should_parse_if_else_structure():
    code = load_sample("parser_if_else.ptg")
    tokens = Lexer().tokenize(code)
    ast = Parser(tokens).parse()

    if_nodes = [n for n in ast["body"] if n.get("type") == "If"]
    assert len(if_nodes) == 1
    ifnode = if_nodes[0]
    assert ifnode.get("condition") is not None
    assert isinstance(ifnode.get("then_branch"), list)
    assert isinstance(ifnode.get("else_branch"), list)
