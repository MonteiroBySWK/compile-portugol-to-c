from typing import Dict, Any


class GeneratorError(Exception):
    pass


class GeneratorC:
    """Gerador C mínimo — por enquanto lança até implementarmos geração.

    Método `generate(ast)` deve retornar string com o código C.
    """

    def generate(self, ast: Dict[str, Any]) -> str:
        # Use semantic analyzer to get symbol types
        from .semantic import SemanticAnalyzer

        symbols = SemanticAnalyzer().analyze(ast)

        lines = []
        lines.append("#include <stdio.h>")
        lines.append("#include <string.h>")
        lines.append("")

        def expr_to_c(expr):
            et = expr.get("type")
            if et == "Num":
                return str(expr.get("value"))
            if et == "String":
                # keep quotes
                val = expr.get("value")
                esc = val.replace('"', '\\"')
                return f'"{esc}"'
            if et == "Var":
                return expr.get("name")
            if et == "Call":
                name = expr.get("name")
                args = expr.get("args", [])
                return f"{name}({', '.join(expr_to_c(a) for a in args)})"
            if et == "BinaryOp":
                left = expr_to_c(expr.get("left"))
                right = expr_to_c(expr.get("right"))
                return f"({left} {expr.get('op')} {right})"
            raise NotImplementedError(f"Unhandled expr type: {et}")

        # Generate function/procedure definitions first
        for node in ast.get("body", []):
            if node.get("type") == "Function":
                name = node.get("name")
                params = node.get("params", [])
                ret_type = node.get("return_type", "inteiro")
                c_ret = "int" if ret_type == "inteiro" else ("float" if ret_type == "real" else "char *")
                param_items = []
                for p in params:
                    if isinstance(p, dict):
                        pname = p.get("name")
                        ptype = p.get("type") or "inteiro"
                    else:
                        pname = p
                        ptype = "inteiro"
                    if ptype == "inteiro":
                        param_items.append(f"int {pname}")
                    elif ptype == "real":
                        param_items.append(f"float {pname}")
                    else:
                        param_items.append(f"char {pname}[]")
                param_list = ", ".join(param_items)
                lines.append(f"{c_ret} {name}({param_list}) {{")
                # body
                for stmt in node.get("body", []):
                    if stmt.get("type") == "Return":
                        lines.append(f"    return {expr_to_c(stmt.get('expr'))};")
                    elif stmt.get("type") == "Assign":
                        tgt = stmt.get("target")
                        val = stmt.get("value")
                        if symbols.get(tgt) == "cadeia" and val.get("type") == "String":
                            lines.append(f"    strcpy({tgt}, {expr_to_c(val)});")
                        else:
                            lines.append(f"    {tgt} = {expr_to_c(val)};")
                    elif stmt.get("type") == "Write":
                        expr = stmt.get("expr")
                        etype = "inteiro" if expr.get("type") == "Num" and expr.get("num_type") == "int" else (
                            "real" if expr.get("type") == "Num" else "cadeia" if expr.get("type") == "String" else "inteiro"
                        )
                        fmt = "%d" if etype == "inteiro" else ("%f" if etype == "real" else "%s")
                        lines.append(f"    printf(\"{fmt}\", {expr_to_c(expr)});")
                lines.append("}")
                lines.append("")
            if node.get("type") == "Procedure":
                name = node.get("name")
                params = node.get("params", [])
                param_items = []
                for p in params:
                    if isinstance(p, dict):
                        pname = p.get("name")
                        ptype = p.get("type") or "inteiro"
                    else:
                        pname = p
                        ptype = "inteiro"
                    if ptype == "inteiro":
                        param_items.append(f"int {pname}")
                    elif ptype == "real":
                        param_items.append(f"float {pname}")
                    else:
                        param_items.append(f"char {pname}[]")
                param_list = ", ".join(param_items)
                lines.append(f"void {name}({param_list}) {{")
                for stmt in node.get("body", []):
                    if stmt.get("type") == "Assign":
                        tgt = stmt.get("target")
                        val = stmt.get("value")
                        if symbols.get(tgt) == "cadeia" and val.get("type") == "String":
                            lines.append(f"    strcpy({tgt}, {expr_to_c(val)});")
                        else:
                            lines.append(f"    {tgt} = {expr_to_c(val)};")
                    elif stmt.get("type") == "Write":
                        expr = stmt.get("expr")
                        etype = "inteiro" if expr.get("type") == "Num" and expr.get("num_type") == "int" else (
                            "real" if expr.get("type") == "Num" else "cadeia" if expr.get("type") == "String" else "inteiro"
                        )
                        fmt = "%d" if etype == "inteiro" else ("%f" if etype == "real" else "%s")
                        lines.append(f"    printf(\"{fmt}\", {expr_to_c(expr)});")
                lines.append("}")
                lines.append("")

        # Declarations (global)
        for name, vtype in symbols.items():
            if vtype == "inteiro":
                lines.append(f"int {name};")
            elif vtype == "real":
                lines.append(f"float {name};")
            elif vtype == "cadeia":
                lines.append(f"char {name}[100];")
        lines.append("")

        # main
        lines.append("int main() {")

        for node in ast.get("body", []):
            ntype = node.get("type")
            if ntype == "VarDecl":
                # already declared globally
                continue
            # skip function/procedure definitions (already emitted)
            if ntype in ("Function", "Procedure"):
                continue
            if ntype == "If":
                cond_c = expr_to_c(node.get("condition"))
                lines.append(f"    if ({cond_c}) {{")
                for s in node.get("then_branch", []):
                    # recursively generate simple statements (only Assign/Write supported)
                    if s.get("type") == "Assign":
                        tgt = s.get("target")
                        val = s.get("value")
                        if symbols.get(tgt) == "cadeia" and val.get("type") == "String":
                            lines.append(f"        strcpy({tgt}, {expr_to_c(val)});")
                        else:
                            lines.append(f"        {tgt} = {expr_to_c(val)};")
                    elif s.get("type") == "Write":
                        expr = s.get("expr")
                        etype = "inteiro" if expr.get("type") == "Num" and expr.get("num_type") == "int" else (
                            "real" if expr.get("type") == "Num" else "cadeia" if expr.get("type") == "String" else "inteiro"
                        )
                        fmt = "%d" if etype == "inteiro" else ("%f" if etype == "real" else "%s")
                        lines.append(f"        printf(\"{fmt}\", {expr_to_c(expr)});")
                lines.append("    }")
                if node.get("else_branch"):
                    lines.append("    else {")
                    for s in node.get("else_branch", []):
                        if s.get("type") == "Assign":
                            tgt = s.get("target")
                            val = s.get("value")
                            if symbols.get(tgt) == "cadeia" and val.get("type") == "String":
                                lines.append(f"        strcpy({tgt}, {expr_to_c(val)});")
                            else:
                                lines.append(f"        {tgt} = {expr_to_c(val)};")
                        elif s.get("type") == "Write":
                            expr = s.get("expr")
                            etype = "inteiro" if expr.get("type") == "Num" and expr.get("num_type") == "int" else (
                                "real" if expr.get("type") == "Num" else "cadeia" if expr.get("type") == "String" else "inteiro"
                            )
                            fmt = "%d" if etype == "inteiro" else ("%f" if etype == "real" else "%s")
                            lines.append(f"        printf(\"{fmt}\", {expr_to_c(expr)});")
                    lines.append("    }")
                continue
            if ntype == "While":
                cond_c = expr_to_c(node.get("condition"))
                lines.append(f"    while ({cond_c}) {{")
                for s in node.get("body", []):
                    if s.get("type") == "Assign":
                        tgt = s.get("target")
                        val = s.get("value")
                        if symbols.get(tgt) == "cadeia" and val.get("type") == "String":
                            lines.append(f"        strcpy({tgt}, {expr_to_c(val)});")
                        else:
                            lines.append(f"        {tgt} = {expr_to_c(val)};")
                    elif s.get("type") == "Write":
                        expr = s.get("expr")
                        etype = "inteiro" if expr.get("type") == "Num" and expr.get("num_type") == "int" else (
                            "real" if expr.get("type") == "Num" else "cadeia" if expr.get("type") == "String" else "inteiro"
                        )
                        fmt = "%d" if etype == "inteiro" else ("%f" if etype == "real" else "%s")
                        lines.append(f"        printf(\"{fmt}\", {expr_to_c(expr)});")
                lines.append("    }")
                continue
            if ntype == "Assign":
                target = node.get("target")
                ttype = symbols.get(target)
                val = node.get("value")
                if ttype == "cadeia" and val.get("type") == "String":
                    lines.append(f"    strcpy({target}, {expr_to_c(val)});")
                else:
                    lines.append(f"    {target} = {expr_to_c(val)};")
                continue
            if ntype == "Write":
                expr = node.get("expr")
                etype = None
                if expr.get("type") == "Var":
                    etype = symbols.get(expr.get("name"))
                else:
                    # infer from expr
                    etype = "inteiro" if expr.get("type") == "Num" and expr.get("num_type") == "int" else (
                        "real" if expr.get("type") == "Num" else "cadeia" if expr.get("type") == "String" else "inteiro"
                    )

                if etype == "inteiro":
                    fmt = "%d"
                elif etype == "real":
                    fmt = "%f"
                else:
                    fmt = "%s"

                lines.append(f"    printf(\"{fmt}\", {expr_to_c(expr)});")
                continue

            raise NotImplementedError(f"Unhandled node type in generator: {ntype}")

        lines.append("    return 0;")
        lines.append("}")

        return "\n".join(lines)


__all__ = ["GeneratorC", "GeneratorError"]
