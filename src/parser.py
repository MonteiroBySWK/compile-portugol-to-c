from typing import List, Tuple, Any


class ParseError(Exception):
    pass


class Parser:
    """Parser simples para declarações, atribuições e `escreva`.

    Produz uma AST simples com nós dict-like.
    """

    def __init__(self, tokens: List[Tuple[str, str]]):
        self.tokens = tokens
        self.pos = 0

    def peek(self) -> Tuple[Any, Any]:
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return (None, None)

    def advance(self):
        t = self.peek()
        self.pos += 1
        return t

    def match(self, ttype: str, value: str = None) -> bool:
        tt, lex = self.peek()
        if tt is None:
            return False
        if tt != ttype:
            return False
        if value is not None and lex != value:
            return False
        return True

    def expect(self, ttype: str, value: str = None):
        tt, lex = self.peek()
        if tt is None:
            raise ParseError(f"Expected {ttype} but found EOF")
        if tt != ttype or (value is not None and lex != value):
            raise ParseError(f"Expected {ttype} {value or ''} but found {tt}: {lex}")
        return self.advance()

    def parse(self) -> dict:
        body = []
        while True:
            tt, _ = self.peek()
            if tt is None:
                break
            node = self.parse_statement()
            body.append(node)
        return {"type": "Program", "body": body}

    def parse_statement(self) -> dict:
        tt, lex = self.peek()
        if tt == "KEYWORD" and lex in ("inteiro", "real", "cadeia"):
            return self.parse_var_decl()
        if tt == "IDENT":
            # could be assignment
            return self.parse_assignment()
        if tt == "KEYWORD" and lex == "escreva":
            return self.parse_write()
        if tt == "KEYWORD" and lex == "se":
            return self.parse_if()
        if tt == "KEYWORD" and lex == "retorne":
            return self.parse_return()
        if tt == "KEYWORD" and lex == "enquanto":
            return self.parse_while()
        if tt == "KEYWORD" and lex in ("funcao", "procedimento"):
            return self.parse_subprogram()
        raise ParseError(f"Unexpected token in statement: {tt} {lex}")

    def parse_var_decl(self) -> dict:
        _, vtype = self.advance()  # KEYWORD
        tt, name = self.peek()
        if tt != "IDENT":
            raise ParseError("Expected identifier after type")
        self.advance()
        self.expect("SEMI")
        return {"type": "VarDecl", "var_type": vtype, "name": name}

    def parse_assignment(self) -> dict:
        _, name = self.advance()  # IDENT
        self.expect("ASSIGN")
        expr = self.parse_expr()
        self.expect("SEMI")
        return {"type": "Assign", "target": name, "value": expr}

    def parse_write(self) -> dict:
        self.expect("KEYWORD", "escreva")
        self.expect("LPAREN")
        expr = self.parse_expr()
        self.expect("RPAREN")
        self.expect("SEMI")
        return {"type": "Write", "expr": expr}

    def parse_if(self) -> dict:
        self.expect("KEYWORD", "se")
        self.expect("LPAREN")

        # parse condition: left expr, optional relational op, right expr
        left = self.parse_expr()
        tt, lex = self.peek()
        condition = left
        if tt == "REL_OP":
            _, op = self.advance()
            right = self.parse_expr()
            condition = {"type": "BinaryOp", "op": op, "left": left, "right": right}

        self.expect("RPAREN")
        self.expect("KEYWORD", "entao")

        then_branch = []
        # parse statements until `senao` or `fimse`
        while True:
            tt, lex = self.peek()
            if tt == "KEYWORD" and lex in ("senao", "fimse"):
                break
            if tt is None:
                raise ParseError("Unexpected EOF inside if")
            then_branch.append(self.parse_statement())

        else_branch = []
        if self.match("KEYWORD", "senao"):
            self.advance()
            while True:
                tt, lex = self.peek()
                if tt == "KEYWORD" and lex == "fimse":
                    break
                if tt is None:
                    raise ParseError("Unexpected EOF inside else")
                else_branch.append(self.parse_statement())

        self.expect("KEYWORD", "fimse")
        return {"type": "If", "condition": condition, "then_branch": then_branch, "else_branch": else_branch}

    def parse_while(self) -> dict:
        self.expect("KEYWORD", "enquanto")
        self.expect("LPAREN")

        left = self.parse_expr()
        tt, lex = self.peek()
        condition = left
        if tt == "REL_OP":
            _, op = self.advance()
            right = self.parse_expr()
            condition = {"type": "BinaryOp", "op": op, "left": left, "right": right}

        self.expect("RPAREN")
        self.expect("KEYWORD", "faca")

        body = []
        while True:
            tt, lex = self.peek()
            if tt == "KEYWORD" and lex == "fimenquanto":
                break
            if tt is None:
                raise ParseError("Unexpected EOF inside enquanto")
            body.append(self.parse_statement())

        self.expect("KEYWORD", "fimenquanto")
        return {"type": "While", "condition": condition, "body": body}

    def parse_param_list(self):
        params = []
        if self.match("RPAREN"):
            return params
        while True:
            tt, lex = self.peek()
            # support optional typed parameters: [tipo] identificador
            ptype = None
            if tt == "KEYWORD" and lex in ("inteiro", "real", "cadeia"):
                ptype = lex
                self.advance()
                tt, lex = self.peek()
            if tt != "IDENT":
                raise ParseError("Expected identifier in parameter list")
            # keep backward compatibility: if no type specified, append plain name
            if ptype is None:
                params.append(lex)
            else:
                params.append({"name": lex, "type": ptype})
            self.advance()
            if self.match("COMMA"):
                self.advance()
                continue
            break
        return params

    def parse_subprogram(self) -> dict:
        # parse function or procedure
        tt, kind = self.advance()  # KEYWORD funcao/procedimento
        # optional return type (for funcao)
        ret_type = None
        tt, lex = self.peek()
        if kind == "funcao" and tt == "KEYWORD" and lex in ("inteiro", "real", "cadeia"):
            ret_type = lex
            self.advance()

        tt, name = self.peek()
        if tt != "IDENT":
            raise ParseError("Expected name for function/procedure")
        self.advance()
        self.expect("LPAREN")
        params = self.parse_param_list()
        self.expect("RPAREN")
        # body
        self.expect("KEYWORD", "inicio")
        body = []
        has_return = False
        while True:
            tt, lex = self.peek()
            if tt == "KEYWORD" and lex == "fim":
                break
            if tt is None:
                raise ParseError("Unexpected EOF inside function/procedure")
            node = self.parse_statement()
            if node.get("type") == "Return":
                has_return = True
            body.append(node)

        self.expect("KEYWORD", "fim")

        if kind == "funcao":
            if not has_return:
                raise ParseError("Function missing return")
            return {"type": "Function", "name": name, "params": params, "body": body, "return_type": ret_type or "inteiro"}
        else:
            return {"type": "Procedure", "name": name, "params": params, "body": body}

    def parse_return(self) -> dict:
        self.expect("KEYWORD", "retorne")
        expr = self.parse_expr()
        self.expect("SEMI")
        return {"type": "Return", "expr": expr}

    # Expression parsing: simple support for + and - (left-assoc)
    def parse_expr(self):
        node = self.parse_factor()
        while self.match("OP") and self.peek()[1] in ("+", "-"):
            _, op = self.advance()
            right = self.parse_factor()
            node = {"type": "BinaryOp", "op": op, "left": node, "right": right}
        return node

    def parse_factor(self):
        tt, lex = self.peek()
        if tt == "NUM_INT":
            self.advance()
            return {"type": "Num", "num_type": "int", "value": int(lex)}
        if tt == "NUM_REAL":
            self.advance()
            return {"type": "Num", "num_type": "real", "value": float(lex)}
        if tt == "STRING":
            self.advance()
            # strip surrounding quotes
            val = lex[1:-1]
            return {"type": "String", "value": val}
        if tt == "IDENT":
            # detect function call: IDENT LPAREN
            # lookahead
            next_tok = self.tokens[self.pos + 1] if self.pos + 1 < len(self.tokens) else (None, None)
            if next_tok[0] == "LPAREN":
                # consume IDENT
                self.advance()
                self.expect("LPAREN")
                args = []
                if not self.match("RPAREN"):
                    while True:
                        arg = self.parse_expr()
                        args.append(arg)
                        if self.match("COMMA"):
                            self.advance()
                            continue
                        break
                self.expect("RPAREN")
                return {"type": "Call", "name": lex, "args": args}
            else:
                self.advance()
                return {"type": "Var", "name": lex}
        if tt == "LPAREN":
            self.advance()
            node = self.parse_expr()
            self.expect("RPAREN")
            return node
        raise ParseError(f"Unexpected token in expression: {tt} {lex}")


__all__ = ["Parser", "ParseError"]
