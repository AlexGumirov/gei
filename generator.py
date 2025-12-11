from models import ASTNodeOut

# Словарь для перевода Java-типов в C#-типы
TYPE_MAP = {
    "String": "string",
    "int": "int",
    "double": "double",
    "float": "float",
    "boolean": "bool",
    "char": "char",
    "void": "void",
}

def generate(ast: ASTNodeOut) -> str:
    if ast is None:
        return ""

    if ast.node_type == "Program":
        parts = []
        for imp in getattr(ast, "imports", []):
            parts.append(f"using {imp};")
        for cls in getattr(ast, "classes", []):
            parts.append(generate_class(cls))
        return "\n\n".join(parts)

    return "// unsupported root node: " + ast.node_type


def generate_class(node: ASTNodeOut) -> str:
    name = node.name or "UnnamedClass"
    header = f"public class {name}"
    body_lines = []

    for f in getattr(node, "fields", []):
        body_lines.append(generate_field(f))
    for m in getattr(node, "methods", []):
        body_lines.append(generate_method(m))

    body = "\n\n".join(indent(x, 1) for x in body_lines)
    return f"{header}\n{{\n{body}\n}}"


def generate_field(node: ASTNodeOut) -> str:
    typ = get_csharp_type(node.field_type)
    val = escape_literal(node.value) if node.value is not None else None
    return f"public {typ} {node.name or 'field'}{(' = ' + val) if val else ''};"


def generate_method(node: ASTNodeOut) -> str:
    ret = get_csharp_type(node.return_type) if node.return_type else "void"
    name = node.name or "Method"

    # Параметры метода
    params = []
    for p in getattr(node, "parameters", []):
        ptype = get_csharp_type(p.param_type)
        pname = p.name or "p"
        params.append(f"{ptype} {pname}")
    params_str = ", ".join(params)

    # Тело метода
    body_lines = []
    if node.body and node.body.statements:
        for stmt in node.body.statements:
            body_lines.append(generate_statement(stmt))
    else:
        body_lines.append("// TODO: implement")

    body = "\n".join(indent(s, 2) for s in body_lines)
    return f"public {ret} {name}({params_str})\n{{\n{body}\n}}"


def generate_statement(node: ASTNodeOut) -> str:
    if node.node_type == "ExpressionStatement" and node.children:
        return generate_expression(node.children[0]) + ";"
    if node.node_type == "ReturnStatement":
        return "return " + (generate_expression(node.value) if node.value else "") + ";"
    return f"// unsupported statement: {node.node_type}"


def generate_expression(node: ASTNodeOut) -> str:
    if node.node_type == "Literal":
        return escape_literal(node.value)
    if node.node_type == "Identifier":
        return node.name or "id"
    if node.node_type == "MethodCall":
        args = [generate_expression(a) for a in getattr(node, "arguments", [])]
        if node.children and node.children[0].node_type == "FieldAccess":
            fa_expr = generate_expression(node.children[0])
            # теперь проверяем готовую строку
            if fa_expr == "System.out.println":
                return f"Console.WriteLine({', '.join(args)})"
            return f"{fa_expr}({', '.join(args)})"
        # обычный вызов
        return f"{node.name or 'Call'}({', '.join(args)})"
    if node.node_type == "FieldAccess" and node.children:
        return ".".join(generate_expression(c) for c in node.children)
    return f"/* unsupported expr {node.node_type} */"



def escape_literal(val: str) -> str:
    if isinstance(val, str):
        return f'"{val}"'
    return str(val)


def indent(s: str, level: int) -> str:
    return "    " * level + s


def get_csharp_type(node: ASTNodeOut) -> str:
    if not node:
        return "object"
    typ = TYPE_MAP.get(node.name, node.name or "object")
    if getattr(node, "is_array", False):
        typ += "[]"
    return typ
