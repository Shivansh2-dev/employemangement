class EmployeeNotFoundError(Exception):
    def __init__(self, eid: int):
        self.eid = eid
        super().__init__(f"Employee {eid} was not found")