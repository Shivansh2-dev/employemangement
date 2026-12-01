from pydantic import BaseModel, ConfigDict, Field, field_validator


class EmployeeInput(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    age: int = Field(ge=16, le=100)
    salary: float = Field(ge=0, allow_inf_nan=False)
    design: str = Field(min_length=1, max_length=120)

    @field_validator("name", "design")
    @classmethod
    def strip_required_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("must not be blank")
        return value


class EmployeeCreate(EmployeeInput):
    pass


class EmployeeUpdate(EmployeeInput):
    pass


class EmployeeRead(EmployeeInput):
    model_config = ConfigDict(from_attributes=True)

    eid: int