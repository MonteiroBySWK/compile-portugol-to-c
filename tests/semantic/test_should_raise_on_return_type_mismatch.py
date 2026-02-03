import os
import pytest
from src.lexer import Lexer
from src.parser import Parser
from src.semantic import SemanticAnalyzer, SemanticError

HERE = os.path.dirname(__file__)


def load_sample(name: str) -> str:
    path = os.path.join(HERE, "samples", name)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def test_should_raise_on_function_return_type_mismatch():
    code = load_sample("sem_return_type_mismatch.ptg")
    tokens = Lexer().tokenize(code)
    ast = Parser(tokens).parse()
    with pytest.raises(Exception):
        SemanticAnalyzer().analyze(ast)
