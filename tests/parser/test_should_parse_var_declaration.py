import os
from src.lexer import Lexer
from src.parser import Parser


HERE = os.path.dirname(__file__)


def load_sample(name: str) -> str:
    path = os.path.join(HERE, "samples", name)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def test_should_parse_var_declaration():
    code = load_sample("parser_core_happy.ptg")
    tokens = Lexer().tokenize(code)
    ast = Parser(tokens).parse()

    decl = ast["body"][0]
    assert decl["type"] == "VarDecl"
    assert decl["var_type"] == "inteiro"
    assert decl["name"] == "x"
