from sqlalchemy.orm import Session

from app.exceptions import EmployeeNotFoundError
from app.models.employee import Employee
from app.repositories.employee_repository import EmployeeRepository
from app.schemas.employee import EmployeeCreate, EmployeeUpdate


class EmployeeService:
    def __init__(self, repository: EmployeeRepository | None = None):
        self.repository = repository or EmployeeRepository()

    def get_all(self, db: Session) -> list[Employee]:
        return self.repository.get_all(db)

    def get_by_eid(self, db: Session, eid: int) -> Employee:
        employee = self.repository.get_by_eid(db, eid)
        if employee is None:
            raise EmployeeNotFoundError(eid)
        return employee

    def create(self, db: Session, employee_data: EmployeeCreate) -> Employee:
        return self.repository.create(db, employee_data)

    def update(
        self, db: Session, eid: int, employee_data: EmployeeUpdate
    ) -> Employee:
        employee = self.get_by_eid(db, eid)
        return self.repository.update(db, employee, employee_data)

    def delete(self, db: Session, eid: int) -> None:
        employee = self.get_by_eid(db, eid)
        self.repository.delete(db, employee)

    def delete_all(self, db: Session) -> int:
        return self.repository.delete_all(db)