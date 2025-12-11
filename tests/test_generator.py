import pytest
from models import ASTNodeOut
from generator import generate

# -----------------------
# Тесты генерации кода
# -----------------------

def test_empty_program():
    ast = ASTNodeOut(node_type="Program", position={"line":1, "column":1})
    code = generate(ast)
    assert code == ""

def test_simple_class():
    cls = ASTNodeOut(node_type="ClassDeclaration", position={"line":1, "column":1}, name="Main")
    ast = ASTNodeOut(node_type="Program", position={"line":1, "column":1}, classes=[cls])
    code = generate(ast)
    assert "public class Main" in code

def test_method_with_string_array_param():
    param_type = ASTNodeOut(node_type="Type", position={"line":1,"column":1}, name="string", is_array=True)
    param = ASTNodeOut(node_type="Parameter", position={"line":1,"column":1}, name="args", param_type=param_type)
    method = ASTNodeOut(node_type="MethodDeclaration", position={"line":1,"column":1}, name="main",
                        parameters=[param],
                        return_type=ASTNodeOut(node_type="Type", position={"line":1,"column":1}, name="void"))
    cls = ASTNodeOut(node_type="ClassDeclaration", position={"line":1,"column":1}, name="Main", methods=[method])
    ast = ASTNodeOut(node_type="Program", position={"line":1,"column":1}, classes=[cls])
    code = generate(ast)
    assert "string[] args" in code

def test_console_writeline():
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

def test_return_integer():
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

def test_array_field_generation():
    field_type = ASTNodeOut(node_type="Type", position={"line":1,"column":1}, name="int", is_array=True)
    field = ASTNodeOut(node_type="FieldDeclaration", position={"line":1,"column":1}, name="numbers", field_type=field_type, value=None)
    cls = ASTNodeOut(node_type="ClassDeclaration", position={"line":1,"column":1}, name="Main", fields=[field])
    ast = ASTNodeOut(node_type="Program", position={"line":1,"column":1}, classes=[cls])
    code = generate(ast)
    assert "int[]" in code

def test_method_with_multiple_params():
    param1 = ASTNodeOut(node_type="Parameter", position={"line":1,"column":1}, name="x", param_type=ASTNodeOut(node_type="Type", position={"line":1,"column":1}, name="int"))
    param2 = ASTNodeOut(node_type="Parameter", position={"line":1,"column":1}, name="name", param_type=ASTNodeOut(node_type="Type", position={"line":1,"column":1}, name="string"))
    method = ASTNodeOut(node_type="MethodDeclaration", position={"line":1,"column":1}, name="TestMethod", parameters=[param1, param2],
                        return_type=ASTNodeOut(node_type="Type", position={"line":1,"column":1}, name="void"))
    cls = ASTNodeOut(node_type="ClassDeclaration", position={"line":1,"column":1}, name="Main", methods=[method])
    ast = ASTNodeOut(node_type="Program", position={"line":1,"column":1}, classes=[cls])
    code = generate(ast)
    assert "int x" in code and "string name" in code

def test_nested_method_call():
    inner_call = ASTNodeOut(node_type="MethodCall", position={"line":1,"column":1}, name="Inner")
    outer_call = ASTNodeOut(node_type="MethodCall", position={"line":1,"column":1}, name="Outer", arguments=[inner_call])
    expr_stmt = ASTNodeOut(node_type="ExpressionStatement", position={"line":1,"column":1}, children=[outer_call])
    method = ASTNodeOut(node_type="MethodDeclaration", position={"line":1,"column":1}, name="CallMethods",
                        return_type=ASTNodeOut(node_type="Type", position={"line":1,"column":1}, name="void"),
                        body=ASTNodeOut(node_type="Block", position={"line":1,"column":1}, statements=[expr_stmt]))
    cls = ASTNodeOut(node_type="ClassDeclaration", position={"line":1,"column":1}, name="Main", methods=[method])
    ast = ASTNodeOut(node_type="Program", position={"line":1,"column":1}, classes=[cls])
    code = generate(ast)
    assert "Outer(Inner())" in code

def test_multiple_classes():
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

def test_error_handling_with_ast():
    errors = [{"message": "Invalid expression"}]
    ast = ASTNodeOut(node_type="Program", position={"line":1,"column":1})
    from models import GenerateRequest
    req = GenerateRequest(success=False, ast=ast, errors=errors)
    assert req.errors[0]["message"] == "Invalid expression"
    assert req.ast.node_type == "Program"
