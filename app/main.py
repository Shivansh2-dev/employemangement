from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.routes.employees import router as employees_router
from app.core.database import Base, engine
from app.exceptions import EmployeeNotFoundError
from app.models import Employee  # noqa: F401 - registers the model with Base.metadata


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Employee Management API",
    description="CRUD API for employees, backed by MySQL.",
    version="1.0.0",
    lifespan=lifespan,
)
app.include_router(employees_router, prefix="/api/v1")


@app.exception_handler(EmployeeNotFoundError)
async def employee_not_found_handler(
    _: Request, exc: EmployeeNotFoundError
) -> JSONResponse:
    return JSONResponse(
        status_code=404,
        content={"detail": str(exc), "eid": exc.eid},
    )