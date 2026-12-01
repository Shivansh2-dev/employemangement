from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.employee import Employee
from app.schemas.employee import EmployeeCreate, EmployeeRead, EmployeeUpdate
from app.services.employee_service import EmployeeService

router = APIRouter(prefix="/employees", tags=["employees"])
service = EmployeeService()


@router.get("", response_model=list[EmployeeRead], summary="Get all employees")
def get_all_employees(db: Session = Depends(get_db)):
    return service.get_all(db)


@router.post(
    "",
    response_model=EmployeeRead,
    status_code=status.HTTP_201_CREATED,
    summary="Add an employee",
)
def add_employee(employee_data: EmployeeCreate, db: Session = Depends(get_db)):
    return service.create(db, employee_data)


@router.get(
    "/{eid}", response_model=EmployeeRead, summary="Get an employee by EID"
)
def get_employee(eid: int, db: Session = Depends(get_db)):
    return service.get_by_eid(db, eid)


@router.put(
    "/{eid}", response_model=EmployeeRead, summary="Update an employee"
)
def update_employee(
    eid: int, employee_data: EmployeeUpdate, db: Session = Depends(get_db)
):
    return service.update(db, eid, employee_data)


@router.delete("", status_code=status.HTTP_200_OK, summary="Delete all employees")
def delete_all_employees(db: Session = Depends(get_db)):
    return {"deleted": service.delete_all(db)}


@router.delete(
    "/{eid}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete by EID"
)
def delete_employee(eid: int, db: Session = Depends(get_db)):
    service.delete(db, eid)
    return Response(status_code=status.HTTP_204_NO_CONTENT)