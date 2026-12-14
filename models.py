from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints


# Match the signed PostgreSQL INTEGER columns in database_models.Products.
POSTGRES_INTEGER_MIN = -(2**31)
POSTGRES_INTEGER_MAX = 2**31 - 1


class Products(BaseModel):
    id: Annotated[int, Field(ge=POSTGRES_INTEGER_MIN, le=POSTGRES_INTEGER_MAX)]
    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    price: Annotated[float, Field(ge=0, allow_inf_nan=False)]
    quantity: Annotated[int, Field(ge=0, le=POSTGRES_INTEGER_MAX)]
