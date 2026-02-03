import os
from src.lexer import Lexer
from src.parser import Parser


HERE = os.path.dirname(__file__)


def load_sample(name: str) -> str:
    path = os.path.join(HERE, "samples", name)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def test_should_parse_while_structure():
    code = load_sample("parser_while.ptg")
    tokens = Lexer().tokenize(code)
    ast = Parser(tokens).parse()

    wh_nodes = [n for n in ast["body"] if n.get("type") == "While"]
    assert len(wh_nodes) == 1
    wn = wh_nodes[0]
    assert wn.get("condition") is not None
    assert isinstance(wn.get("body"), list)
