import azure.functions as func
import json
import os
import uuid
from azure.cosmos import CosmosClient

# Connect to Cosmos DB
client = CosmosClient(
    url=os.environ["COSMOS_URL"],
    credential=os.environ["COSMOS_KEY"]
)
container = client.get_database_client("TaskDB").get_container_client("Tasks")

app = func.FunctionApp()

# -----------------------------------------------
# GET /api/tasks — return all tasks
# -----------------------------------------------
@app.route(route="tasks", methods=["GET"])
def get_tasks(req: func.HttpRequest) -> func.HttpResponse:
    tasks = list(container.read_all_items())
    return func.HttpResponse(
        json.dumps(tasks),
        mimetype="application/json",
        status_code=200
    )

# -----------------------------------------------
# GET /api/tasks/{id} — return one task
# -----------------------------------------------
@app.route(route="tasks/{id}", methods=["GET"])
def get_task(req: func.HttpRequest) -> func.HttpResponse:
    task_id = req.route_params.get("id")
    try:
        task = container.read_item(item=task_id, partition_key=task_id)
        return func.HttpResponse(
            json.dumps(task),
            mimetype="application/json",
            status_code=200
        )
    except:
        return func.HttpResponse("Task not found", status_code=404)

# -----------------------------------------------
# POST /api/tasks — create a new task
# -----------------------------------------------
@app.route(route="tasks", methods=["POST"])
def create_task(req: func.HttpRequest) -> func.HttpResponse:
    try:
        body = req.get_json()
    except ValueError:
        return func.HttpResponse("Invalid JSON", status_code=400)

    new_task = {
        "id": str(uuid.uuid4()),
        "title": body.get("title", ""),
        "done": False
    }
    container.create_item(new_task)
    return func.HttpResponse(
        json.dumps(new_task),
        mimetype="application/json",
        status_code=201
    )

# -----------------------------------------------
# PUT /api/tasks/{id} — update a task
# -----------------------------------------------
@app.route(route="tasks/{id}", methods=["PUT"])
def update_task(req: func.HttpRequest) -> func.HttpResponse:
    task_id = req.route_params.get("id")
    try:
        task = container.read_item(item=task_id, partition_key=task_id)
    except:
        return func.HttpResponse("Task not found", status_code=404)

    try:
        body = req.get_json()
    except ValueError:
        return func.HttpResponse("Invalid JSON", status_code=400)

    task["title"] = body.get("title", task["title"])
    task["done"] = body.get("done", task["done"])
    container.upsert_item(task)
    return func.HttpResponse(
        json.dumps(task),
        mimetype="application/json",
        status_code=200
    )

# -----------------------------------------------
# DELETE /api/tasks/{id} — delete a task
# -----------------------------------------------
@app.route(route="tasks/{id}", methods=["DELETE"])
def delete_task(req: func.HttpRequest) -> func.HttpResponse:
    task_id = req.route_params.get("id")
    try:
        container.delete_item(item=task_id, partition_key=task_id)
        return func.HttpResponse(
            json.dumps({"message": f"Task {task_id} deleted"}),
            mimetype="application/json",
            status_code=200
        )
    except:
        return func.HttpResponse("Task not found", status_code=404)