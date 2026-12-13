from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints


class Products(BaseModel):
    id: int
    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    price: Annotated[float, Field(ge=0, allow_inf_nan=False)]
    quantity: Annotated[int, Field(ge=0)]
