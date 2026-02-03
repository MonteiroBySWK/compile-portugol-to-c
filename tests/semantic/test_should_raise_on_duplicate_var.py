import os
import pytest
from src.lexer import Lexer
from src.parser import Parser
from src.semantic import SemanticAnalyzer


HERE = os.path.dirname(__file__)


def load_sample(name: str) -> str:
    path = os.path.join(HERE, "samples", name)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def test_should_raise_on_duplicate_variable_declaration():
    code = load_sample("sem_duplicate_var.ptg")
    tokens = Lexer().tokenize(code)
    ast = Parser(tokens).parse()

    with pytest.raises(Exception):
        SemanticAnalyzer().analyze(ast)
