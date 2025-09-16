from fastapi import FastAPI, HTTPException
from typing import Optional
from fastapi import Query
from schema import EmployeeCreate, EmployeeUpdate

from crud import (
    create_employee, get_employee, update_employee,
    delete_employee, list_employees_by_department,
    avg_salary_by_department, search_employees_by_skill
)


app = FastAPI()

@app.post("/employees")
async def create_employee_endpoint(employee: EmployeeCreate):
    result = await create_employee(employee.dict())
    if not result:
        raise HTTPException(status_code=400, detail="Employee ID already exists.")
    return result


@app.put("/employees/{employee_id}")
async def update_employee_endpoint(employee_id: str, employee: EmployeeUpdate):
    result = await update_employee(employee_id, employee.dict(exclude_unset=True))
    if not result:
        raise HTTPException(status_code=404, detail="Employee not found.")
    return result

@app.delete("/employees/{employee_id}")
async def delete_employee_endpoint(employee_id: str):
    deleted_count = await delete_employee(employee_id)
    if deleted_count == 0:
        raise HTTPException(status_code=404, detail="Employee not found.")
    return {"detail": "Employee deleted successfully."}

@app.get("/employees")
async def list_employees_endpoint(
    department: Optional[str] = Query(None, description="Filter employees by department")
):
    # If department is None OR empty string → list all employees
    if not department:
        return await list_employees_by_department(None)
    return await list_employees_by_department(department)

@app.get("/employees/avg-salary")
async def avg_salary_endpoint():
    return await avg_salary_by_department()

@app.get("/employees/search")
async def search_employees_endpoint(skill: str):
    return await search_employees_by_skill(skill)

@app.get("/employees/{employee_id}")
async def get_employee_endpoint(employee_id: str):
    employee = await get_employee(employee_id)
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found.")
    return employee