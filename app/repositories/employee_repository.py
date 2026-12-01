from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.employee import Employee
from app.schemas.employee import EmployeeCreate, EmployeeUpdate


class EmployeeRepository:
    def get_all(self, db: Session) -> list[Employee]:
        return list(db.scalars(select(Employee).order_by(Employee.eid)).all())

    def get_by_eid(self, db: Session, eid: int) -> Employee | None:
        return db.get(Employee, eid)

    def create(self, db: Session, employee_data: EmployeeCreate) -> Employee:
        employee = Employee(**employee_data.model_dump())
        db.add(employee)
        db.commit()
        db.refresh(employee)
        return employee

    def update(
        self, db: Session, employee: Employee, employee_data: EmployeeUpdate
    ) -> Employee:
        for field, value in employee_data.model_dump().items():
            setattr(employee, field, value)
        db.commit()
        db.refresh(employee)
        return employee

    def delete(self, db: Session, employee: Employee) -> None:
        db.delete(employee)
        db.commit()

    def delete_all(self, db: Session) -> int:
        employees = self.get_all(db)
        count = len(employees)
        for employee in employees:
            db.delete(employee)
        db.commit()
        return count