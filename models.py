from typing import List, Optional, Any, Dict
from pydantic import BaseModel

class ASTNodeOut(BaseModel):
    node_type: str
    position: Dict[str, int]
    children: List['ASTNodeOut'] = []

    # Common fields
    name: Optional[str] = None
    value: Optional[Any] = None
    literal_type: Optional[str] = None
    operator: Optional[str] = None
    modifiers: List[str] = []
    is_array: Optional[bool] = None

    # For declarations
    return_type: Optional['ASTNodeOut'] = None
    field_type: Optional['ASTNodeOut'] = None
    param_type: Optional['ASTNodeOut'] = None
    parameters: List['ASTNodeOut'] = []
    arguments: List['ASTNodeOut'] = []
    statements: List['ASTNodeOut'] = []

    # For program
    classes: List['ASTNodeOut'] = []
    imports: List[str] = []

    # For class members
    fields: List['ASTNodeOut'] = []
    methods: List['ASTNodeOut'] = []

    # For type
    generic_types: List['ASTNodeOut'] = []

    # For method body
    body: Optional['ASTNodeOut'] = None

ASTNodeOut.model_rebuild()



class GenerateRequest(BaseModel):
    success: bool
    ast: Optional[ASTNodeOut] = None
    errors: Optional[List[Dict[str, Any]]] = None


class GenerateResponse(BaseModel):
    success: bool
    code: Optional[str] = None
    errors: Optional[List[Dict[str, Any]]] = None
