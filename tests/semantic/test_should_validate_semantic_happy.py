import os
from src.lexer import Lexer
from src.parser import Parser
from src.semantic import SemanticAnalyzer


HERE = os.path.dirname(__file__)


def load_sample(name: str) -> str:
    path = os.path.join(HERE, "samples", name)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def test_should_analyze_semantic_happy():
    code = load_sample("sem_happy.ptg")
    tokens = Lexer().tokenize(code)
    ast = Parser(tokens).parse()

    # should not raise
    SemanticAnalyzer().analyze(ast)
