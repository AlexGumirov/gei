def indent(code: str, level: int = 1, tab: str = "    ") -> str:
    pref = tab * level
    return "\n".join(pref + line if line.strip() != "" else "" for line in code.splitlines())


def escape_literal(value):
    # Простая обработка литералов для C#
    if value is None:
        return "null"
    if isinstance(value, str):
        # экранируем " внутри строки
        return f"\"{value.replace('\"', '\\\"')}\""
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)
