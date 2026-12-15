from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

app = FastAPI(title="Сервис заявок на материалы", version="1.0.0")


class MaterialRequestCreate(BaseModel):
    title: str = Field(min_length=3, max_length=100)
    description: str = Field(min_length=10, max_length=500)
    quantity: float = Field(gt=0, allow_inf_nan=False)
    unit: str = Field(min_length=1, max_length=15)


class MaterialRequest(MaterialRequestCreate):
    id: int
    status: str
    created_at: datetime


created = datetime(2026, 12, 15, 8, 0, tzinfo=timezone.utc)
material_requests = [
    MaterialRequest(id=1, title="Электроды", description="Для сварки монтажных узлов.", quantity=25, unit="кг", status="new", created_at=created),
    MaterialRequest(id=2, title="Рабочие перчатки", description="Для бригады на втором этаже.", quantity=30, unit="пар", status="new", created_at=created),
    MaterialRequest(id=3, title="Сетка кладочная", description="Для кладки перегородок.", quantity=45, unit="шт.", status="in_progress", created_at=created),
    MaterialRequest(id=4, title="Грунтовка", description="Для подготовки стен в коридоре.", quantity=20, unit="л", status="in_progress", created_at=created),
    MaterialRequest(id=5, title="Бетон", description="Для заливки участка перекрытия.", quantity=12.5, unit="м³", status="closed", created_at=created),
]


@app.get("/material-requests", response_model=list[MaterialRequest])
def get_material_requests(
    status: str | None = None,
    limit: int | None = Query(default=None, ge=1),
):
    result = material_requests
    if status is not None:
        result = [item for item in result if item.status == status]
    return result[:limit]


@app.get("/material-requests/{request_id}", response_model=MaterialRequest)
def get_material_request(request_id: int):
    for item in material_requests:
        if item.id == request_id:
            return item
    raise HTTPException(status_code=404, detail="Заявка не найдена")


@app.post("/material-requests", response_model=MaterialRequest, status_code=201)
async def create_material_request(data: MaterialRequestCreate):
    item = MaterialRequest(
        **data.model_dump(),
        id=max((item.id for item in material_requests), default=0) + 1,
        status="new",
        created_at=datetime.now(timezone.utc),
    )
    material_requests.append(item)
    return item
