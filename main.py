import sys
from pathlib import Path


def compile_file(path: str) -> str:
    """Compila arquivo Portugol (.ptg) para código C e retorna o texto C."""
    from src.lexer import Lexer
    from src.parser import Parser
    from src.generator import GeneratorC

    code = Path(path).read_text(encoding="utf-8")
    tokens = Lexer().tokenize(code)
    ast = Parser(tokens).parse()
    c = GeneratorC().generate(ast)
    return c


def main(argv=None):
    argv = argv or sys.argv[1:]
    if not argv:
        print("Usage: python main.py <file.ptg> [--out out.c]")
        return 1
    infile = argv[0]
    out = None
    if len(argv) >= 3 and argv[1] == "--out":
        out = argv[2]

    try:
        ccode = compile_file(infile)
    except Exception as e:
        print(f"Error: {e}")
        return 2

    if out:
        Path(out).write_text(ccode, encoding="utf-8")
        print(f"Generated C written to {out}")
    else:
        print(ccode)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
