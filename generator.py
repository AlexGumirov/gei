from typing import Any
from models import ASTNodeOut

TYPE_MAP = {
    "String": "string",
    "int": "int",
    "double": "double",
    "float": "float",
    "boolean": "bool",
    "char": "char",
    "void": "void",
}

# ==========================
# Основная генерация
# ==========================
def generate(ast: ASTNodeOut) -> str:
    if ast.node_type == "Program":
        parts = []

        # Пакет (namespace)
        if getattr(ast, "package", None):
            parts.append(f"namespace {ast.package}\n{{")

        # Импорты
        for imp in getattr(ast, "imports", []):
            parts.append(f"using {imp};")

        # Классы
        for cls in getattr(ast, "classes", []):
            cls_code = generate_class(cls)
            if getattr(ast, "package", None):
                cls_code = indent(cls_code, 1)
            parts.append(cls_code)

        if getattr(ast, "package", None):
            parts.append("}")  # закрываем namespace

        return "\n\n".join(parts)
    return "// unsupported root node"


# ==========================
# Генерация класса
# ==========================
def generate_class(node: ASTNodeOut) -> str:
    name = node.name or "UnnamedClass"
    header = " ".join(node.modifiers) + " " if getattr(node, "modifiers", None) else ""
    header += f"public class {name}"

    # Наследование и интерфейсы
    bases = []
    if getattr(node, "extends", None):
        bases.append(node.extends)
    if getattr(node, "implements", None):
        bases += node.implements
    if bases:
        header += " : " + ", ".join(bases)

    # Тело класса
    body_lines = []

    for f in getattr(node, "fields", []):
        body_lines.append(generate_field(f))

    for ctor in getattr(node, "constructors", []):
        body_lines.append(generate_constructor(ctor))

    for m in getattr(node, "methods", []):
        body_lines.append(generate_method(m))

    body = "\n\n".join(indent(line, 1) for line in body_lines)
    return f"{header}\n{{\n{body}\n}}"


# ==========================
# Поле
# ==========================
def generate_field(node: ASTNodeOut) -> str:
    typ = get_csharp_type(node.field_type)
    val = escape_literal(node.value) if getattr(node, "value", None) is not None else None
    modifiers = " ".join(getattr(node, "modifiers", [])) + " " if getattr(node, "modifiers", None) else ""
    return f"{modifiers}public {typ} {node.name or 'field'}{(' = ' + val) if val else ''};"


# ==========================
# Конструктор
# ==========================
def generate_constructor(node: ASTNodeOut) -> str:
    name = node.name or "Constructor"
    modifiers = " ".join(getattr(node, "modifiers", [])) + " " if getattr(node, "modifiers", None) else ""
    params = [f"{get_csharp_type(p.param_type)} {p.name}" for p in getattr(node, "parameters", [])]
    params_str = ", ".join(params)
    body_lines = [generate_statement(s) for s in getattr(getattr(node, "body", None), "statements", [])] or ["// TODO"]


    body = "\n".join(indent(s, 2) for s in body_lines)
    return f"{modifiers}public {name}({params_str})\n{{\n{body}\n}}"


# ==========================
# Метод
# ==========================
def generate_method(node: ASTNodeOut) -> str:
    ret = get_csharp_type(getattr(node, "return_type", None)) if getattr(node, "return_type", None) else "void"
    name = node.name or "Method"
    modifiers = " ".join(getattr(node, "modifiers", [])) + " " if getattr(node, "modifiers", None) else ""
    params = [f"{get_csharp_type(p.param_type)} {p.name}" for p in getattr(node, "parameters", [])]
    params_str = ", ".join(params)
    body_lines = [generate_statement(s) for s in getattr(getattr(node, "body", None), "statements", [])] or ["// TODO"]

    # throws
    if getattr(node, "throws", None):
        body_lines.insert(0, "// throws: " + ", ".join(get_csharp_type(t) for t in node.throws))

    # text (комментарий)
    if getattr(node, "text", None):
        body_lines.insert(0, "// " + node.text)

    body = "\n".join(indent(s, 2) for s in body_lines)
    return f"{modifiers}public {ret} {name}({params_str})\n{{\n{body}\n}}"


# ==========================
# Инструкции / блоки
# ==========================
def generate_statement(node: ASTNodeOut) -> str:
    if node is None:
        return "// null statement"

    nt = getattr(node, "node_type", None)
    if nt is None:
        return "// unsupported node"

    # Expression / Variable / Return / Assignment
    if nt == "ExpressionStatement" and getattr(node, "children", None):
        return generate_expression(node.children[0]) + ";"

    if nt == "VariableDeclaration":
        typ = get_csharp_type(node.var_type)
        val = generate_expression(getattr(node, "value", None)) if getattr(node, "value", None) is not None else None
        return f"{typ} {node.name}{(' = ' + val) if val else ''};"

    if nt == "ReturnStatement":
        return "return " + (generate_expression(getattr(node, "value", None)) or "") + ";"

    if nt == "Assignment":
        return f"{generate_expression(node.variable)} {node.operator} {generate_expression(node.value)};"

    if nt == "Block":
        lines = [generate_statement(s) for s in getattr(node, "statements", [])]
        return "{\n" + "\n".join(indent(l, 1) for l in lines) + "\n}"

    if nt == "ThrowStatement":
        return f"throw {generate_expression(getattr(node, 'expression', None))};"

    if nt == "TryStatement":
        try_block = generate_statement(getattr(node, "try_block", None))
        catches = "\n".join(generate_catch(c) for c in getattr(node, "catch_clauses", []))
        finally_block = f"\nfinally {generate_statement(getattr(node, 'finally_block', None))}" if getattr(node, "finally_block", None) else ""
        return f"try {try_block}\n{catches}{finally_block}"

    # Control flow
    if nt == "IfStatement":
        cond = generate_expression(node.condition)
        then_block = generate_statement(getattr(node, "then_expr", None) or ASTNodeOut(node_type="Block", position={"line":0,"column":0}))
        else_block = ""
        if getattr(node, "else_expr", None):
            else_block = " else " + generate_statement(node.else_expr)
        return f"if ({cond}) {then_block}{else_block}"

    if nt == "WhileStatement":
        cond = generate_expression(node.condition)
        body = generate_statement(node.body)
        return f"while ({cond}) {body}"

    if nt == "ForStatement":
        init = generate_statement(getattr(node, "init", None)).rstrip(";") if getattr(node, "init", None) else ""
        cond = generate_expression(getattr(node, "condition", None)) if getattr(node, "condition", None) else ""
        update = generate_statement(getattr(node, "update", None)).rstrip(";") if getattr(node, "update", None) else ""
        body = generate_statement(node.body)
        return f"for ({init}; {cond}; {update}) {body}"

    if nt == "EnhancedForStatement":
        var = getattr(node, "var_name", "item")
        iterable = generate_expression(getattr(node, "iterable", None))
        body = generate_statement(getattr(node, "body", None))
        return f"foreach (var {var} in {iterable}) {body}"

    if nt == "SwitchStatement":
        expr = generate_expression(getattr(node, "expression", None))
        cases = []
        for case in getattr(node, "cases", []):
            if getattr(case, "is_default", False):
                case_code = "default:\n" + "\n".join(indent(generate_statement(s), 1) for s in getattr(case, "statements", [])) + "\n    break;"
            else:
                label = generate_expression(getattr(case, "case_label", None))
                case_code = f"case {label}:\n" + "\n".join(indent(generate_statement(s), 1) for s in getattr(case, "statements", [])) + "\n    break;"
            cases.append(indent(case_code, 1))
        return f"switch ({expr}) {{\n" + "\n".join(cases) + "\n}}"

    if nt == "BreakStatement":
        return "break;"

    if nt == "ContinueStatement":
        return "continue;"

    return f"// unsupported statement: {nt}"


def generate_catch(node: ASTNodeOut) -> str:
    ex_type = get_csharp_type(getattr(node, "exception_type", None))
    ex_name = getattr(node, "exception_name", "e")
    body = generate_statement(getattr(node, "body", None)) if getattr(node, "body", None) else "{}"
    return f"catch ({ex_type} {ex_name}) {body}"


# ==========================
# Выражения
# ==========================
def generate_expression(node: Any) -> str:
    if node is None:
        return ""

    if not isinstance(node, ASTNodeOut):
        return escape_literal(node)

    nt = getattr(node, "node_type", None)
    if nt is None:
        return "// unsupported expr"

    if nt == "Literal":
        return escape_literal(getattr(node, "value", None))

    if nt == "Identifier":
        return getattr(node, "name", "id")

    if nt == "MethodCall":
        args = [generate_expression(a) for a in getattr(node, "arguments", [])]
        method_expr = getattr(node, "method_name", None) or getattr(node, "name", None) or (generate_expression(getattr(node, "target", None)) if getattr(node, "target", None) else (generate_expression(node.children[0]) if getattr(node, "children", None) else ""))
        if method_expr == "System.out.println":
            return f"Console.WriteLine({', '.join(args)})"
        return f"{method_expr}({', '.join(args)})" if method_expr else ", ".join(args)

    if nt == "FieldAccess" and getattr(node, "children", None):
        return ".".join(generate_expression(c) for c in node.children)

    if nt == "BinaryOperation" and getattr(node, "left", None) and getattr(node, "right", None):
        return f"({generate_expression(node.left)} {node.operator} {generate_expression(node.right)})"

    if nt == "UnaryOperation" and getattr(node, "operand", None):
        return f"{generate_expression(node.operand)}{node.operator}" if getattr(node, "is_postfix", False) else f"{node.operator}{generate_expression(node.operand)}"

    if nt == "TernaryOperation" and getattr(node, "condition", None):
        return f"({generate_expression(node.condition)} ? {generate_expression(node.then_expr)} : {generate_expression(node.else_expr)})"

    if nt == "ObjectCreation" and getattr(node, "class_type", None):
        args = [generate_expression(a) for a in getattr(node, "arguments", [])]
        return f"new {get_csharp_type(node.class_type)}({', '.join(args)})"


    if nt == "ArrayCreation" and getattr(node, "element_type", None) and getattr(node, "size", None):
        return f"new {get_csharp_type(node.element_type)}[{generate_expression(node.size)}]"

    if nt == "ArrayAccess" and getattr(node, "array", None) and getattr(node, "index", None):
        return f"{generate_expression(node.array)}[{generate_expression(node.index)}]"

    if nt == "CastExpression" and getattr(node, "target_type", None) and getattr(node, "children", None):
        inner = node.children[0]

    # Специальный случай: числовой литерал в строке → без кавычек
        if (
            isinstance(inner, ASTNodeOut)
            and inner.node_type == "Literal"
            and isinstance(inner.value, str)
            and inner.value.replace(".", "", 1).isdigit()
        ):
            value = inner.value
        else:
            value = generate_expression(inner)

        return f"({get_csharp_type(node.target_type)}) {value}"


    if nt == "InstanceOf" and getattr(node, "children", None) and getattr(node, "check_type", None):
        return f"{generate_expression(node.children[0])} is {get_csharp_type(node.check_type)}"

    return f"/* unsupported expr {nt} */"


# ==========================
# Вспомогательные функции
# ==========================
def escape_literal(val: Any) -> str:
    if isinstance(val, str):
        return f'"{val}"'
    if val is None:
        return "null"
    if isinstance(val, bool):
        return "true" if val else "false"
    return str(val)


def indent(s: str, level: int) -> str:
    return "    " * level + s


def get_csharp_type(node: ASTNodeOut) -> str:
    if not node:
        return "object"
    typ = TYPE_MAP.get(getattr(node, "name", None), getattr(node, "name", "object"))
    if getattr(node, "is_array", False):
        typ += "[]"
    if getattr(node, "generic_types", None):
        generics = ", ".join(get_csharp_type(g) for g in node.generic_types)
        typ += f"<{generics}>"
    return typ
