import os
from src.lexer import Lexer
from src.parser import Parser


HERE = os.path.dirname(__file__)


def load_sample(name: str) -> str:
    path = os.path.join(HERE, "samples", name)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def test_should_parse_function_call_args():
    code = load_sample("parser_function_typed_call.ptg")
    tokens = Lexer().tokenize(code)
    ast = Parser(tokens).parse()

    calls = []
    for n in ast["body"]:
        if n.get("type") == "Assign":
            if n.get("value", {}).get("type") == "Call":
                calls.append(n.get("value"))
    assert len(calls) == 1
    call = calls[0]
    assert call.get("name") == "soma"
    assert len(call.get("args", [])) == 2
