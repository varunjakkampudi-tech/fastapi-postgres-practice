from pydantic import BaseModel, field_validator, Field, model_validator

class UserCreate(BaseModel):
    id: int = Field(le=5)
    username: str = Field(min_length=8, max_length=16)
    password: str = Field(min_length=8, max_length=16)
    currpassword: str = Field(min_length=8, max_length=16)

    @field_validator("username")
    @classmethod
    def validateUserName(cls, value):
        if len(value) < 8:
            raise ValueError("too short")

        return value

    @model_validator(mode="before")
    @classmethod
    def removeSpaces(cls, data):
        data["username"] = data["username"].strip()
        return data

    @model_validator(mode="after")
    def passValid(self):
        if (self.password != self.currpassword):
            raise ValueError("Password Mismatch")

        return self
