from fastapi import APIRouter

router = APIRouter()

@router.get("/items/{item_id}")
def read_item(item_id: int, q: str | None = None):
    return {"item_id": item_id, "q": q}


@router.post("/create")
def create_order(item_id: int, q: str | None = None):
    return {"item_id": item_id, "q": q}