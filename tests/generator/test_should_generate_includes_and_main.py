import os
from src.lexer import Lexer
from src.parser import Parser
from src.generator import GeneratorC


HERE = os.path.dirname(__file__)


def load_sample(name: str) -> str:
    path = os.path.join(HERE, "samples", name)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def test_should_generate_includes_and_main():
    code = load_sample("gen_core_happy.ptg")
    tokens = Lexer().tokenize(code)
    ast = Parser(tokens).parse()
    ccode = GeneratorC().generate(ast)

    assert "#include <stdio.h>" in ccode
    assert "int main" in ccode
