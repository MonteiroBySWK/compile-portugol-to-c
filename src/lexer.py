import re
from typing import List, Tuple


class Lexer:
    """Lexer simples baseado em expressões regulares.

    Método principal: `tokenize(codigo: str) -> List[Tuple[str, str]]`
    """

    def __init__(self):
        self.keywords = {
            "inteiro",
            "real",
            "cadeia",
            "se",
            "entao",
            "senao",
            "fimse",
            "enquanto",
            "faca",
            "fimenquanto",
            "procedimento",
            "funcao",
            "inicio",
            "fim",
            "escreva",
            "retorne",
        }

        # Patterns
        self._num_real = re.compile(r"^[0-9]+\.[0-9]+")
        self._num_int = re.compile(r"^[0-9]+")
        self._ident = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*")
        self._string = re.compile(r'^"([^"\\]|\\.)*"')

        self._whitespace = re.compile(r"^[ \t\n\r]+")

        # Two-char operators first
        self.two_char_ops = {"==", "!=", ">=", "<="}

    def tokenize(self, code: str) -> List[Tuple[str, str]]:
        tokens: List[Tuple[str, str]] = []
        i = 0
        n = len(code)

        while i < n:
            fragment = code[i:]

            # Skip whitespace
            m = self._whitespace.match(fragment)
            if m:
                i += m.end()
                continue

            # Two-char operators
            if fragment[:2] in self.two_char_ops:
                tokens.append(("REL_OP", fragment[:2]))
                i += 2
                continue

            ch = fragment[0]

            # Single-char tokens
            if ch == ";":
                tokens.append(("SEMI", ";"))
                i += 1
                continue
            if ch == ",":
                tokens.append(("COMMA", ","))
                i += 1
                continue
            if ch == "(":
                tokens.append(("LPAREN", "("))
                i += 1
                continue
            if ch == ")":
                tokens.append(("RPAREN", ")"))
                i += 1
                continue

            if ch in "+-*/":
                tokens.append(("OP", ch))
                i += 1
                continue

            if ch in "><":
                tokens.append(("REL_OP", ch))
                i += 1
                continue

            # Assignment vs equals handled above (==)
            if ch == "=":
                tokens.append(("ASSIGN", "="))
                i += 1
                continue

            # String literal
            if ch == '"':
                m = self._string.match(fragment)
                if m:
                    lex = m.group(0)
                    tokens.append(("STRING", lex))
                    i += m.end()
                else:
                    # unclosed string -> error token
                    # consume until next newline or end
                    j = fragment.find('\n')
                    if j == -1:
                        j = n - i
                    tokens.append(("ERROR", "Unclosed string literal"))
                    i = n
                continue

            # Number (real then int)
            m = self._num_real.match(fragment)
            if m:
                tokens.append(("NUM_REAL", m.group(0)))
                i += m.end()
                continue
            m = self._num_int.match(fragment)
            if m:
                tokens.append(("NUM_INT", m.group(0)))
                i += m.end()
                continue

            # Identifier / keyword
            m = self._ident.match(fragment)
            if m:
                lex = m.group(0)
                low = lex.lower()
                if low in self.keywords:
                    tokens.append(("KEYWORD", low))
                else:
                    tokens.append(("IDENT", lex))
                i += m.end()
                continue

            # If nothing matched, emit ERROR for this char
            tokens.append(("ERROR", f"Illegal character: {ch}"))
            i += 1

        return tokens


if __name__ == "__main__":
    sample = 'inteiro x; x = 10; escreva(x);'
    print(Lexer().tokenize(sample))
