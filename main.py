from fastapi import FastAPI, HTTPException
from models import GenerateRequest, GenerateResponse
from generator import generate

app = FastAPI(title="Java->C# generator (simple)")

@app.post("/generate", response_model=GenerateResponse)
def generate_endpoint(req: GenerateRequest):
    # Если пришла ошибка
    if req.success is False:
        return GenerateResponse(success=False, errors=req.errors)

    if not req.ast:
        raise HTTPException(status_code=400, detail="Нужно передать AST, если success=True")

    try:
        code = generate(req.ast)
        return GenerateResponse(success=True, code=code)
    except Exception as e:
        # возвращаем ошибки в понятном формате
        return GenerateResponse(success=False, errors=[{"Message": str(e), "Position": getattr(req.ast, "position", {})}])
