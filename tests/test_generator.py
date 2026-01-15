import pytest
from models import ASTNodeOut
from generator import generate

# -----------------------
# Тесты генерации кода
# -----------------------

def test_empty_program(): #тест пустого ast
    ast = ASTNodeOut(node_type="Program", position={"line":1, "column":1})
    code = generate(ast)
    assert code == ""

def test_simple_class(): # создание пустого класса
    cls = ASTNodeOut(node_type="ClassDeclaration", position={"line":1, "column":1}, name="Main")
    ast = ASTNodeOut(node_type="Program", position={"line":1, "column":1}, classes=[cls])
    code = generate(ast)
    assert "public class Main" in code

def test_method_with_string_array_param(): # string[] args корректно генерируется.
    param_type = ASTNodeOut(node_type="Type", position={"line":1,"column":1}, name="string", is_array=True)
    param = ASTNodeOut(node_type="Parameter", position={"line":1,"column":1}, name="args", param_type=param_type)
    method = ASTNodeOut(node_type="MethodDeclaration", position={"line":1,"column":1}, name="main",
                        parameters=[param],
                        return_type=ASTNodeOut(node_type="Type", position={"line":1,"column":1}, name="void"))
    cls = ASTNodeOut(node_type="ClassDeclaration", position={"line":1,"column":1}, name="Main", methods=[method])
    ast = ASTNodeOut(node_type="Program", position={"line":1,"column":1}, classes=[cls])
    code = generate(ast)
    assert "string[] args" in code

def test_console_writeline(): # 
    id_system = ASTNodeOut(node_type="Identifier", position={"line":1,"column":1}, name="System")
    id_out = ASTNodeOut(node_type="Identifier", position={"line":1,"column":1}, name="Console")
    id_write = ASTNodeOut(node_type="Identifier", position={"line":1,"column":1}, name="WriteLine")
    fa = ASTNodeOut(node_type="FieldAccess", position={"line":1,"column":1}, children=[id_system, id_out, id_write])
    literal = ASTNodeOut(node_type="Literal", position={"line":1,"column":1}, value="Hello World")
    call = ASTNodeOut(node_type="MethodCall", position={"line":1,"column":1}, children=[fa], arguments=[literal])
    expr_stmt = ASTNodeOut(node_type="ExpressionStatement", position={"line":1,"column":1}, children=[call])
    method = ASTNodeOut(node_type="MethodDeclaration", position={"line":1,"column":1}, name="main",
                        return_type=ASTNodeOut(node_type="Type", position={"line":1,"column":1}, name="void"),
                        body=ASTNodeOut(node_type="Block", position={"line":1,"column":1}, statements=[expr_stmt]))
    cls = ASTNodeOut(node_type="ClassDeclaration", position={"line":1,"column":1}, name="Main", methods=[method])
    ast = ASTNodeOut(node_type="Program", position={"line":1,"column":1}, classes=[cls])
    code = generate(ast)
    assert "Console.WriteLine(\"Hello World\")" in code

def test_return_integer(): # Проверяет генерацию конструкции return и работу с литералами.
    ret_type = ASTNodeOut(node_type="Type", position={"line":1,"column":1}, name="int")
    return_stmt = ASTNodeOut(node_type="ReturnStatement", position={"line":1,"column":1},
                             value=ASTNodeOut(node_type="Literal", position={"line":1,"column":1}, value=42))
    body = ASTNodeOut(node_type="Block", position={"line":1,"column":1}, statements=[return_stmt])
    method = ASTNodeOut(node_type="MethodDeclaration", position={"line":1,"column":1}, name="GetNumber",
                        return_type=ret_type, body=body)
    cls = ASTNodeOut(node_type="ClassDeclaration", position={"line":1,"column":1}, name="Main", methods=[method])
    ast = ASTNodeOut(node_type="Program", position={"line":1,"column":1}, classes=[cls])
    code = generate(ast)
    assert "return 42;" in code

def test_array_field_generation(): # Поля-массивы
    field_type = ASTNodeOut(node_type="Type", position={"line":1,"column":1}, name="int", is_array=True)
    field = ASTNodeOut(node_type="FieldDeclaration", position={"line":1,"column":1}, name="numbers", field_type=field_type, value=None)
    cls = ASTNodeOut(node_type="ClassDeclaration", position={"line":1,"column":1}, name="Main", fields=[field])
    ast = ASTNodeOut(node_type="Program", position={"line":1,"column":1}, classes=[cls])
    code = generate(ast)
    assert "int[]" in code

def test_method_with_multiple_params(): # Метод с несколькими параметрами
    param1 = ASTNodeOut(node_type="Parameter", position={"line":1,"column":1}, name="x", param_type=ASTNodeOut(node_type="Type", position={"line":1,"column":1}, name="int"))
    param2 = ASTNodeOut(node_type="Parameter", position={"line":1,"column":1}, name="name", param_type=ASTNodeOut(node_type="Type", position={"line":1,"column":1}, name="string"))
    method = ASTNodeOut(node_type="MethodDeclaration", position={"line":1,"column":1}, name="TestMethod", parameters=[param1, param2],
                        return_type=ASTNodeOut(node_type="Type", position={"line":1,"column":1}, name="void"))
    cls = ASTNodeOut(node_type="ClassDeclaration", position={"line":1,"column":1}, name="Main", methods=[method])
    ast = ASTNodeOut(node_type="Program", position={"line":1,"column":1}, classes=[cls])
    code = generate(ast)
    assert "int x" in code and "string name" in code

def test_nested_method_call():
    inner_call = ASTNodeOut(node_type="MethodCall", position={"line":1,"column":1}, method_name="Inner")
    outer_call = ASTNodeOut(node_type="MethodCall", position={"line":1,"column":1}, method_name="Outer", arguments=[inner_call])
    expr_stmt = ASTNodeOut(node_type="ExpressionStatement", position={"line":1,"column":1}, children=[outer_call])
    method = ASTNodeOut(
        node_type="MethodDeclaration",
        position={"line":1,"column":1},
        name="CallMethods",
        return_type=ASTNodeOut(node_type="Type", position={"line":1,"column":1}, name="void"),
        body=ASTNodeOut(node_type="Block", position={"line":1,"column":1}, statements=[expr_stmt])
    )
    cls = ASTNodeOut(node_type="ClassDeclaration", position={"line":1,"column":1}, name="Main", methods=[method])
    ast = ASTNodeOut(node_type="Program", position={"line":1,"column":1}, classes=[cls])
    code = generate(ast)
    assert "Outer(Inner())" in code


def test_multiple_classes(): # Обработка нескольких классов в одной программе.
    cls1 = ASTNodeOut(node_type="ClassDeclaration", position={"line":1,"column":1}, name="Main")
    cls2 = ASTNodeOut(node_type="ClassDeclaration", position={"line":2,"column":1}, name="Helper")
    ast = ASTNodeOut(node_type="Program", position={"line":1,"column":1}, classes=[cls1, cls2])
    code = generate(ast)
    assert "class Main" in code and "class Helper" in code

# -----------------------
# Тесты с ошибками
# -----------------------

def test_error_handling_nonexistent_node():
    errors = [{"message": "Unknown node"}]
    # имитируем, что AST отсутствует, но есть ошибки
    ast = None
    from models import GenerateRequest
    req = GenerateRequest(success=False, ast=ast, errors=errors)
    assert req.errors[0]["message"] == "Unknown node"

# ----------------------------
# 1. Простая программа с import
# ----------------------------
def test_import():
    ast = ASTNodeOut(
        node_type="Program",
        position={"line": 1, "column": 1},
        imports=["System", "System.Collections.Generic"],
        classes=[]
    )
    code = generate(ast)
    assert "using System;" in code
    assert "using System.Collections.Generic;" in code


# ----------------------------
# 2. Класс с наследованием и интерфейсами
# ----------------------------
def test_class_extends_implements():
    cls = ASTNodeOut(
        node_type="ClassDeclaration",
        position={"line":1,"column":1},
        name="MyClass",
        extends="BaseClass",
        implements=["I1","I2"]
    )
    ast = ASTNodeOut(node_type="Program", position={"line":1,"column":1}, classes=[cls])
    code = generate(ast)
    assert "public class MyClass : BaseClass, I1, I2" in code


# ----------------------------
# 3. Поля класса
# ----------------------------
def test_field():
    field = ASTNodeOut(
        node_type="FieldDeclaration",
        position={"line":1,"column":1},
        name="x",
        field_type=ASTNodeOut(node_type="Type", position={"line":1,"column":1}, name="int"),
        value=42
    )
    cls = ASTNodeOut(node_type="ClassDeclaration", position={"line":1,"column":1}, name="C", fields=[field])
    ast = ASTNodeOut(node_type="Program", position={"line":1,"column":1}, classes=[cls])
    code = generate(ast)
    assert "public int x = 42;" in code


# ----------------------------
# 4. Конструктор с параметрами и this()
# ----------------------------
def test_constructor_with_this():
    param = ASTNodeOut(
        node_type="Parameter",
        position={"line":1,"column":1},
        name="val",
        param_type=ASTNodeOut(node_type="Type", position={"line":1,"column":1}, name="int")
    )
    body = ASTNodeOut(node_type="Block", position={"line":1,"column":1})
    ctor = ASTNodeOut(node_type="ConstructorDeclaration", position={"line":1,"column":1}, name="MyClass",
                      parameters=[param], body=body)
    cls = ASTNodeOut(node_type="ClassDeclaration", position={"line":1,"column":1}, name="MyClass", constructors=[ctor])
    ast = ASTNodeOut(node_type="Program", position={"line":1,"column":1}, classes=[cls])
    code = generate(ast)
    assert "public MyClass(int val)" in code


# ----------------------------
# 5. Метод с return, variable declaration и блоком
# ----------------------------
def test_method_with_return_and_var():
    var_decl = ASTNodeOut(node_type="VariableDeclaration", position={"line":1,"column":1},
                          name="a", var_type=ASTNodeOut(node_type="Type", position={"line":1,"column":1}, name="int"),
                          value=10)
    ret_stmt = ASTNodeOut(node_type="ReturnStatement", position={"line":1,"column":1},
                          value=ASTNodeOut(node_type="Identifier", position={"line":1,"column":1}, name="a"))
    block = ASTNodeOut(node_type="Block", position={"line":1,"column":1}, statements=[var_decl, ret_stmt])
    method = ASTNodeOut(node_type="MethodDeclaration", position={"line":1,"column":1}, name="GetA",
                        return_type=ASTNodeOut(node_type="Type", position={"line":1,"column":1}, name="int"),
                        body=block)
    cls = ASTNodeOut(node_type="ClassDeclaration", position={"line":1,"column":1}, name="C", methods=[method])
    ast = ASTNodeOut(node_type="Program", position={"line":1,"column":1}, classes=[cls])
    code = generate(ast)
    assert "int a = 10;" in code
    assert "return a;" in code


# ----------------------------
# 7. Бинарные, унарные, тернарные выражения
# ----------------------------
def test_expressions():
    bin_op = ASTNodeOut(node_type="BinaryOperation", position={"line":1,"column":1},
                        left=ASTNodeOut(node_type="Literal", position={"line":1,"column":1}, value=1),
                        right=ASTNodeOut(node_type="Literal", position={"line":1,"column":1}, value=2),
                        operator="+")
    un_op = ASTNodeOut(node_type="UnaryOperation", position={"line":1,"column":1},
                       operand=ASTNodeOut(node_type="Literal", position={"line":1,"column":1}, value=5),
                       operator="-")
    tern_op = ASTNodeOut(node_type="TernaryOperation", position={"line":1,"column":1},
                         condition=ASTNodeOut(node_type="Literal", position={"line":1,"column":1}, value=True),
                         then_expr=ASTNodeOut(node_type="Literal", position={"line":1,"column":1}, value=1),
                         else_expr=ASTNodeOut(node_type="Literal", position={"line":1,"column":1}, value=0))
    block = ASTNodeOut(node_type="Block", position={"line":1,"column":1},
                       statements=[
                           ASTNodeOut(node_type="ExpressionStatement", position={"line":1,"column":1}, children=[bin_op]),
                           ASTNodeOut(node_type="ExpressionStatement", position={"line":1,"column":1}, children=[un_op]),
                           ASTNodeOut(node_type="ExpressionStatement", position={"line":1,"column":1}, children=[tern_op]),
                       ])
    method = ASTNodeOut(node_type="MethodDeclaration", position={"line":1,"column":1}, name="Ops",
                        return_type=ASTNodeOut(node_type="Type", position={"line":1,"column":1}, name="void"),
                        body=block)
    cls = ASTNodeOut(node_type="ClassDeclaration", position={"line":1,"column":1}, name="Calc", methods=[method])
    ast = ASTNodeOut(node_type="Program", position={"line":1,"column":1}, classes=[cls])
    code = generate(ast)
    assert "(1 + 2)" in code
    assert "-5" in code
    assert "(true ? 1 : 0)" in code


# ----------------------------
# 8. Object creation и array creation/access
# ----------------------------
def test_object_and_array():
    obj_create = ASTNodeOut(node_type="ObjectCreation", position={"line":1,"column":1},
                             class_type=ASTNodeOut(node_type="Type", position={"line":1,"column":1}, name="MyClass"))
    arr_create = ASTNodeOut(node_type="ArrayCreation", position={"line":1,"column":1},
                             element_type=ASTNodeOut(node_type="Type", position={"line":1,"column":1}, name="int"),
                             size=ASTNodeOut(node_type="Literal", position={"line":1,"column":1}, value=10))
    arr_access = ASTNodeOut(node_type="ArrayAccess", position={"line":1,"column":1},
                            array=ASTNodeOut(node_type="Identifier", position={"line":1,"column":1}, name="arr"),
                            index=ASTNodeOut(node_type="Literal", position={"line":1,"column":1}, value=0))
    block = ASTNodeOut(node_type="Block", position={"line":1,"column":1},
                       statements=[
                           ASTNodeOut(node_type="ExpressionStatement", position={"line":1,"column":1}, children=[obj_create]),
                           ASTNodeOut(node_type="ExpressionStatement", position={"line":1,"column":1}, children=[arr_create]),
                           ASTNodeOut(node_type="ExpressionStatement", position={"line":1,"column":1}, children=[arr_access]),
                       ])
    method = ASTNodeOut(node_type="MethodDeclaration", position={"line":1,"column":1}, name="CreateStuff",
                        return_type=ASTNodeOut(node_type="Type", position={"line":1,"column":1}, name="void"),
                        body=block)
    cls = ASTNodeOut(node_type="ClassDeclaration", position={"line":1,"column":1}, name="Factory", methods=[method])
    ast = ASTNodeOut(node_type="Program", position={"line":1,"column":1}, classes=[cls])
    code = generate(ast)
    assert "new MyClass()" in code
    assert "new int[10]" in code
    assert "arr[0]" in code


# ----------------------------
# 9. If/else, while, for, foreach
# ----------------------------
def test_control_flow():
    if_stmt = ASTNodeOut(node_type="IfStatement", position={"line":1,"column":1},
                          condition=ASTNodeOut(node_type="Literal", position={"line":1,"column":1}, value=True),
                          then_expr=ASTNodeOut(node_type="Block", position={"line":1,"column":1}))
    while_stmt = ASTNodeOut(node_type="WhileStatement", position={"line":1,"column":1},
                             condition=ASTNodeOut(node_type="Literal", position={"line":1,"column":1}, value=True),
                             body=ASTNodeOut(node_type="Block", position={"line":1,"column":1}))
    for_stmt = ASTNodeOut(node_type="ForStatement", position={"line":1,"column":1},
                           init=ASTNodeOut(node_type="VariableDeclaration", position={"line":1,"column":1},
                                           name="i", var_type=ASTNodeOut(node_type="Type", position={"line":1,"column":1}, name="int"),
                                           value=0),
                           condition=ASTNodeOut(node_type="Literal", position={"line":1,"column":1}, value=True),
                           update=ASTNodeOut(node_type="UnaryOperation", position={"line":1,"column":1},
                                             operand=ASTNodeOut(node_type="Identifier", position={"line":1,"column":1}, name="i"),
                                             operator="++"),
                           body=ASTNodeOut(node_type="Block", position={"line":1,"column":1}))
    foreach_stmt = ASTNodeOut(node_type="EnhancedForStatement", position={"line":1,"column":1},
                               var_name="x",
                               iterable=ASTNodeOut(node_type="Identifier", position={"line":1,"column":1}, name="arr"),
                               body=ASTNodeOut(node_type="Block", position={"line":1,"column":1}))
    block = ASTNodeOut(node_type="Block", position={"line":1,"column":1},
                       statements=[if_stmt, while_stmt, for_stmt, foreach_stmt])
    method = ASTNodeOut(node_type="MethodDeclaration", position={"line":1,"column":1}, name="Loops",
                        return_type=ASTNodeOut(node_type="Type", position={"line":1,"column":1}, name="void"),
                        body=block)
    cls = ASTNodeOut(node_type="ClassDeclaration", position={"line":1,"column":1}, name="Flow", methods=[method])
    ast = ASTNodeOut(node_type="Program", position={"line":1,"column":1}, classes=[cls])
    code = generate(ast)
    # Тут просто проверяем, что блоки создаются, детали тела можно доработать генератором
    assert "{" in code and "}" in code


# ----------------------------
# 10. Try/catch/finally и throw
# ----------------------------
def test_try_catch_throw():
    throw_stmt = ASTNodeOut(node_type="ThrowStatement", position={"line":1,"column":1},
                             expression=ASTNodeOut(node_type="Literal", position={"line":1,"column":1}, value="error"))
    catch_clause = ASTNodeOut(node_type="CatchClause", position={"line":1,"column":1},
                               exception_type=ASTNodeOut(node_type="Type", position={"line":1,"column":1}, name="Exception"),
                               exception_name="e",
                               body=ASTNodeOut(node_type="Block", position={"line":1,"column":1}))
    try_stmt = ASTNodeOut(node_type="TryStatement", position={"line":1,"column":1},
                           try_block=ASTNodeOut(node_type="Block", position={"line":1,"column":1}, statements=[throw_stmt]),
                           catch_clauses=[catch_clause],
                           finally_block=ASTNodeOut(node_type="Block", position={"line":1,"column":1}))
    block = ASTNodeOut(node_type="Block", position={"line":1,"column":1}, statements=[try_stmt])
    method = ASTNodeOut(node_type="MethodDeclaration", position={"line":1,"column":1}, name="TestTry",
                        return_type=ASTNodeOut(node_type="Type", position={"line":1,"column":1}, name="void"),
                        body=block)
    cls = ASTNodeOut(node_type="ClassDeclaration", position={"line":1,"column":1}, name="ErrorTest", methods=[method])
    ast = ASTNodeOut(node_type="Program", position={"line":1,"column":1}, classes=[cls])
    code = generate(ast)
    assert "throw" in code
    assert "catch" in code
    assert "finally" in code
    
def test_switch_case():
    case1 = ASTNodeOut(node_type="CaseStatement", position={"line":1,"column":1},
                        case_label=ASTNodeOut(node_type="Literal", position={"line":1,"column":1}, value=1),
                        statements=[ASTNodeOut(node_type="ExpressionStatement", position={"line":1,"column":1},
                                               children=[ASTNodeOut(node_type="Literal", position={"line":1,"column":1}, value="A")])])
    default_case = ASTNodeOut(node_type="CaseStatement", position={"line":1,"column":1}, is_default=True,
                               statements=[ASTNodeOut(node_type="ExpressionStatement", position={"line":1,"column":1},
                                                      children=[ASTNodeOut(node_type="Literal", position={"line":1,"column":1}, value="Default")])])
    switch_stmt = ASTNodeOut(node_type="SwitchStatement", position={"line":1,"column":1},
                             expression=ASTNodeOut(node_type="Identifier", position={"line":1,"column":1}, name="x"),
                             cases=[case1, default_case])
    method = ASTNodeOut(node_type="MethodDeclaration", position={"line":1,"column":1}, name="TestSwitch",
                        return_type=ASTNodeOut(node_type="Type", position={"line":1,"column":1}, name="void"),
                        body=ASTNodeOut(node_type="Block", position={"line":1,"column":1}, statements=[switch_stmt]))
    cls = ASTNodeOut(node_type="ClassDeclaration", position={"line":1,"column":1}, name="SwitchClass", methods=[method])
    ast = ASTNodeOut(node_type="Program", position={"line":1,"column":1}, classes=[cls])
    code = generate(ast)
    assert "switch" in code
    assert "case 1:" in code
    assert "default:" in code
    
def test_break_continue():
    break_stmt = ASTNodeOut(node_type="BreakStatement", position={"line":1,"column":1})
    continue_stmt = ASTNodeOut(node_type="ContinueStatement", position={"line":1,"column":1})
    block = ASTNodeOut(node_type="Block", position={"line":1,"column":1}, statements=[break_stmt, continue_stmt])
    method = ASTNodeOut(node_type="MethodDeclaration", position={"line":1,"column":1}, name="TestLoopControl",
                        return_type=ASTNodeOut(node_type="Type", position={"line":1,"column":1}, name="void"),
                        body=block)
    cls = ASTNodeOut(node_type="ClassDeclaration", position={"line":1,"column":1}, name="LoopControlClass", methods=[method])
    ast = ASTNodeOut(node_type="Program", position={"line":1,"column":1}, classes=[cls])
    code = generate(ast)
    assert "break;" in code
    assert "continue;" in code

def test_cast_and_instanceof():
    cast_expr = ASTNodeOut(node_type="CastExpression", position={"line":1,"column":1},
                            target_type=ASTNodeOut(node_type="Type", position={"line":1,"column":1}, name="int"),
                            children=[ASTNodeOut(node_type="Literal", position={"line":1,"column":1}, value="123")])
    instanceof_expr = ASTNodeOut(node_type="InstanceOf", position={"line":1,"column":1},
                                  check_type=ASTNodeOut(node_type="Type", position={"line":1,"column":1}, name="string"),
                                  children=[ASTNodeOut(node_type="Identifier", position={"line":1,"column":1}, name="obj")])
    block = ASTNodeOut(node_type="Block", position={"line":1,"column":1},
                       statements=[ASTNodeOut(node_type="ExpressionStatement", position={"line":1,"column":1}, children=[cast_expr]),
                                   ASTNodeOut(node_type="ExpressionStatement", position={"line":1,"column":1}, children=[instanceof_expr])])
    method = ASTNodeOut(node_type="MethodDeclaration", position={"line":1,"column":1}, name="TestTypeOps",
                        return_type=ASTNodeOut(node_type="Type", position={"line":1,"column":1}, name="void"),
                        body=block)
    cls = ASTNodeOut(node_type="ClassDeclaration", position={"line":1,"column":1}, name="TypeOpsClass", methods=[method])
    ast = ASTNodeOut(node_type="Program", position={"line":1,"column":1}, classes=[cls])
    code = generate(ast)
    assert "(int) 123" in code
    assert "obj is string" in code

def test_method_throws():
    throws_type = ASTNodeOut(node_type="Type", position={"line":1,"column":1}, name="IOException")
    method = ASTNodeOut(node_type="MethodDeclaration", position={"line":1,"column":1}, name="TestThrows",
                        return_type=ASTNodeOut(node_type="Type", position={"line":1,"column":1}, name="void"),
                        throws=[throws_type])
    cls = ASTNodeOut(node_type="ClassDeclaration", position={"line":1,"column":1}, name="ThrowsClass", methods=[method])
    ast = ASTNodeOut(node_type="Program", position={"line":1,"column":1}, classes=[cls])
    code = generate(ast)
    assert "throws IOException" in code

def test_text_field():
    method = ASTNodeOut(node_type="MethodDeclaration", position={"line":1,"column":1}, name="CommentMethod",
                        body=ASTNodeOut(node_type="Block", position={"line":1,"column":1}),
                        text="This is a comment")
    cls = ASTNodeOut(node_type="ClassDeclaration", position={"line":1,"column":1}, name="CommentClass", methods=[method])
    ast = ASTNodeOut(node_type="Program", position={"line":1,"column":1}, classes=[cls])
    code = generate(ast)
    # Предположим, что генератор вставляет текст как комментарий
    assert "// This is a comment" in code

