from __future__ import annotations  # для self-referencing
from typing import List, Optional, Any, Dict
from pydantic import BaseModel

class ASTNodeOut(BaseModel):
    node_type: str
    position: Dict[str, int]

    text: Optional[str] = None
    children: List["ASTNodeOut"] = []  # строковая аннотация работает с Pydantic

    # === Common fields ===
    name: Optional[str] = None
    value: Optional[Any] = None
    literal_type: Optional[str] = None
    operator: Optional[str] = None
    modifiers: List[str] = []
    is_array: Optional[bool] = None

    # === BinaryOperation ===
    left: Optional["ASTNodeOut"] = None
    right: Optional["ASTNodeOut"] = None

    # === UnaryOperation ===
    operand: Optional["ASTNodeOut"] = None
    is_postfix: Optional[bool] = None

    # === TernaryOperation ===
    condition: Optional["ASTNodeOut"] = None
    then_expr: Optional["ASTNodeOut"] = None
    else_expr: Optional["ASTNodeOut"] = None

    # === Assignment ===
    variable: Optional["ASTNodeOut"] = None

    # === MethodCall ===
    method_name: Optional[str] = None
    target: Optional["ASTNodeOut"] = None
    arguments: List["ASTNodeOut"] = []

    # === Declarations ===
    return_type: Optional["ASTNodeOut"] = None
    field_type: Optional["ASTNodeOut"] = None
    param_type: Optional["ASTNodeOut"] = None
    var_type: Optional["ASTNodeOut"] = None
    parameters: List["ASTNodeOut"] = []

    # === Block ===
    statements: List["ASTNodeOut"] = []

    # === Program ===
    classes: List["ASTNodeOut"] = []
    imports: List[str] = []
    package: Optional[str] = None

    # === ClassDeclaration ===
    fields: List["ASTNodeOut"] = []
    methods: List["ASTNodeOut"] = []
    constructors: List["ASTNodeOut"] = []
    extends: Optional[str] = None
    implements: List[str] = []

    # === Type ===
    generic_types: List["ASTNodeOut"] = []

    # === Method body ===
    body: Optional["ASTNodeOut"] = None

    # === Break/Continue ===
    label: Optional[str] = None

    # === ForEachStatement ===
    var_name: Optional[str] = None
    iterable: Optional["ASTNodeOut"] = None

    # === ArrayCreation / ObjectCreation ===
    element_type: Optional["ASTNodeOut"] = None
    class_type: Optional["ASTNodeOut"] = None
    size: Optional["ASTNodeOut"] = None

    # === ArrayAccess ===
    array: Optional["ASTNodeOut"] = None
    index: Optional["ASTNodeOut"] = None

    # === instanceof ===
    check_type: Optional["ASTNodeOut"] = None


    # === ThrowStatement / общие выражения ===
    expression: Optional["ASTNodeOut"] = None

    # === TryStatement ===
    try_block: Optional["ASTNodeOut"] = None
    catch_clauses: List["ASTNodeOut"] = []
    finally_block: Optional["ASTNodeOut"] = None

    # === CatchClause ===
    exception_type: Optional["ASTNodeOut"] = None
    exception_name: Optional[str] = None
    target_type: Optional["ASTNodeOut"] = None
    cases: List["ASTNodeOut"] = []
    case_label: Optional["ASTNodeOut"] = None
    is_default: Optional[bool] = None

# В Pydantic V2 forward refs через model_rebuild
ASTNodeOut.model_rebuild()

class GenerateRequest(BaseModel):
    success: bool
    ast: Optional[ASTNodeOut] = None
    errors: Optional[List[Dict[str, Any]]] = None

class GenerateResponse(BaseModel):
    success: bool
    code: Optional[str] = None
    errors: Optional[List[Dict[str, Any]]] = None

