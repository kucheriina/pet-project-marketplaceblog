from pydantic import BaseModel, constr, ConfigDict


class CategoryCreate(BaseModel):
    name: constr(min_length=1, max_length=100)


class CategoryRead(BaseModel):
    id: int
    name: str

    model_config = ConfigDict(from_attributes=True)
