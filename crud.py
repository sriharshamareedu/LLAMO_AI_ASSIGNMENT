from database import employee_collection

# Helper to convert MongoDB _id to string
def fix_mongo_id(doc):
    if doc and "_id" in doc:
        doc["_id"] = str(doc["_id"])
    return doc

async def create_employee(data: dict):
    existing = await employee_collection.find_one({"employee_id": data["employee_id"]})
    if existing:
        return None
    result = await employee_collection.insert_one(data)
    # Return the inserted document with _id converted
    return fix_mongo_id(await employee_collection.find_one({"_id": result.inserted_id}))

async def get_employee(employee_id: str):
    doc = await employee_collection.find_one({"employee_id": employee_id})
    return fix_mongo_id(doc)

async def update_employee(employee_id: str, data: dict):
    await employee_collection.update_one({"employee_id": employee_id}, {"$set": data})
    doc = await employee_collection.find_one({"employee_id": employee_id})
    return fix_mongo_id(doc)

async def delete_employee(employee_id: str):
    result = await employee_collection.delete_one({"employee_id": employee_id})
    return result.deleted_count

async def list_employees_by_department(department: str = None):
    query = {}
    # Treat both None and empty string as "no filter"
    if department and department.strip():
        query["department"] = department
    cursor = employee_collection.find(query).sort("joining_date", -1)
    return [fix_mongo_id(doc) async for doc in cursor]

async def avg_salary_by_department():
    pipeline = [
        {"$group": {"_id": "$department", "avg_salary": {"$avg": "$salary"}}}
    ]
    cursor = employee_collection.aggregate(pipeline)
    return [{"department": doc["_id"], "avg_salary": doc["avg_salary"]} async for doc in cursor]

async def search_employees_by_skill(skill: str):
    cursor = employee_collection.find({"skills": skill})
    return [fix_mongo_id(doc) async for doc in cursor]
