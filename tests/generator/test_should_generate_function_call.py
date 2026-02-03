import os
from src.lexer import Lexer
from src.parser import Parser
from src.generator import GeneratorC


HERE = os.path.dirname(__file__)


def load_sample(name: str) -> str:
    path = os.path.join(HERE, "samples", name)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def test_should_generate_function_signature_and_call():
    code = load_sample("gen_function_typed_call.ptg")
    tokens = Lexer().tokenize(code)
    ast = Parser(tokens).parse()
    c = GeneratorC().generate(ast)

    assert "float soma(float a, int b)" in c or "double soma" in c
    assert "r = soma(1.5, 2);" in c
