import os
from src.lexer import Lexer
from src.parser import Parser


HERE = os.path.dirname(__file__)


def load_sample(name: str) -> str:
    path = os.path.join(HERE, "samples", name)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def test_should_parse_function_and_procedure():
    code = load_sample("parser_function_simple.ptg")
    tokens = Lexer().tokenize(code)
    ast = Parser(tokens).parse()

    funcs = [n for n in ast["body"] if n.get("type") == "Function"]
    assert len(funcs) == 1
    f = funcs[0]
    assert f.get("name") == "soma"
    assert any(n.get("type") == "Return" for n in f.get("body"))

    code2 = load_sample("parser_procedure_simple.ptg")
    tokens2 = Lexer().tokenize(code2)
    ast2 = Parser(tokens2).parse()
    procs = [n for n in ast2["body"] if n.get("type") == "Procedure"]
    assert len(procs) == 1
    p = procs[0]
    assert p.get("name") == "mostrar"
    assert any(n.get("type") == "Write" for n in p.get("body"))
