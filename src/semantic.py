from typing import Dict, Any


class SemanticError(Exception):
    pass


class SemanticAnalyzer:
    """Analisador semântico simples.

    Requisitos implementados:
    - Variáveis devem ser declaradas antes do uso.
    - Compatibilidade básica de tipos em atribuições (inteiro, real, cadeia).
    """

    def __init__(self):
        # symbol table: name -> tipo ("inteiro"|"real"|"cadeia")
        self.symbols: Dict[str, str] = {}
        # params will be list of {name, type}
        self.functions: Dict[str, Dict[str, Any]] = {}

    def analyze(self, ast: Dict[str, Any]):
        if ast.get("type") != "Program":
            raise SemanticError("AST root must be Program")

        for node in ast.get("body", []):
            self._analyze_node(node)

        return self.symbols

    def _analyze_node(self, node: Dict[str, Any]):
        ntype = node.get("type")
        if ntype == "If":
            # analyze condition and branches
            cond = node.get("condition")
            ctype = self._infer_type(cond)
            if ctype == "unknown":
                raise SemanticError("If condition has unknown type or uses undeclared variables")
            for stmt in node.get("then_branch", []):
                self._analyze_node(stmt)
            for stmt in node.get("else_branch", []):
                self._analyze_node(stmt)
            return
        if ntype == "While":
            cond = node.get("condition")
            ctype = self._infer_type(cond)
            if ctype == "unknown":
                raise SemanticError("While condition has unknown type or uses undeclared variables")
            for stmt in node.get("body", []):
                self._analyze_node(stmt)
            return
        if ntype == "VarDecl":
            name = node["name"]
            vtype = node["var_type"]
            if name in self.symbols:
                raise SemanticError(f"Variable '{name}' already declared")
            if vtype not in ("inteiro", "real", "cadeia"):
                raise SemanticError(f"Unknown type '{vtype}' for variable '{name}'")
            self.symbols[name] = vtype
            return

        if ntype == "Function":
            name = node.get("name")
            params = node.get("params", [])
            ret_type = node.get("return_type", "inteiro")
            if name in self.functions:
                raise SemanticError(f"Function '{name}' already declared")
            # register function signature
            # params: list of {name,type}
            self.functions[name] = {"params": params, "return_type": ret_type}

            # analyze function body with new scope
            old_symbols = self.symbols.copy()
            # parameters may have declared types
            for p in params:
                pname = p["name"] if isinstance(p, dict) else p
                ptype = None
                if isinstance(p, dict):
                    ptype = p.get("type") or "inteiro"
                else:
                    ptype = "inteiro"
                self.symbols[pname] = ptype

            has_return = False
            for stmt in node.get("body", []):
                if stmt.get("type") == "Return":
                    has_return = True
                    # check return type
                    rtype = self._infer_type(stmt.get("expr"))
                    if rtype == "unknown":
                        raise SemanticError("Return expression has unknown type")
                    if not self._compatible_types(ret_type, rtype):
                        raise SemanticError(f"Return type mismatch: expected {ret_type}, got {rtype}")
                else:
                    self._analyze_node(stmt)

            if not has_return:
                raise SemanticError(f"Function '{name}' missing return")

            self.symbols = old_symbols
            return

        if ntype == "Procedure":
            name = node.get("name")
            params = node.get("params", [])
            if name in self.functions:
                raise SemanticError(f"Procedure '{name}' already declared")
            self.functions[name] = {"params": params, "return_type": None}

            old_symbols = self.symbols.copy()
            for p in params:
                pname = p["name"] if isinstance(p, dict) else p
                ptype = p.get("type") if isinstance(p, dict) else "inteiro"
                self.symbols[pname] = ptype or "inteiro"
            for stmt in node.get("body", []):
                self._analyze_node(stmt)
            self.symbols = old_symbols
            return

        if ntype == "Assign":
            target = node["target"]
            if target not in self.symbols:
                raise SemanticError(f"Variable '{target}' not declared")
            ttype = self.symbols[target]
            value = node["value"]
            vtype = self._infer_type(value)
            if not self._compatible_types(ttype, vtype):
                raise SemanticError(f"Type mismatch assigning {vtype} to {ttype} ('{target}')")
            return

        if ntype == "Write":
            expr = node["expr"]
            vtype = self._infer_type(expr)
            if vtype == "unknown":
                raise SemanticError("Write: unknown expression type or undeclared variable")
            return

        # For nodes not yet supported, raise to make tests explicit
        raise SemanticError(f"Unsupported node type in semantic analysis: {ntype}")

    def _infer_type(self, expr: Dict[str, Any]) -> str:
        et = expr.get("type")
        if et == "Num":
            return "inteiro" if expr.get("num_type") == "int" else "real"
        if et == "String":
            return "cadeia"
        if et == "Var":
            name = expr.get("name")
            return self.symbols.get(name, "unknown")
        if et == "Call":
            fname = expr.get("name")
            args = expr.get("args", [])
            sig = self.functions.get(fname)
            if sig is None:
                return "unknown"
            params = sig.get("params", [])
            # check arity
            if len(params) != len(args):
                return "unknown"
            # check types
            for p, a in zip(params, args):
                ptype = p.get("type") if isinstance(p, dict) else None
                ptype = ptype or "inteiro"
                atype = self._infer_type(a)
                if not self._compatible_types(ptype, atype):
                    return "unknown"
            return sig.get("return_type") or "inteiro"
        if et == "BinaryOp":
            left = self._infer_type(expr.get("left"))
            right = self._infer_type(expr.get("right"))
            # simple: if either real -> real, else inteiro
            if left == "real" or right == "real":
                return "real"
            if left == "inteiro" and right == "inteiro":
                return "inteiro"
            return "unknown"
        return "unknown"

    def _compatible_types(self, to_type: str, from_type: str) -> bool:
        if to_type == from_type:
            return True
        # allow integer -> real promotion
        if to_type == "real" and from_type == "inteiro":
            return True
        return False


__all__ = ["SemanticAnalyzer", "SemanticError"]
