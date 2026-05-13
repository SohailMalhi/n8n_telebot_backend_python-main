import os
import requests
from typing import TypedDict, List
from langchain.tools import tool
from dotenv import load_dotenv

from helpers.config import CLICKUP_DEFAULT_SPACE_ID

load_dotenv()

CLICKUP_API_KEY = os.getenv("DEFAULT_CLICKUP_API")
print(CLICKUP_API_KEY)
BASE_URL = "https://api.clickup.com/api/v2"

from typing import Optional, List
from pydantic import BaseModel

from pydantic import BaseModel
from typing import List, Optional


class ClickupTask(BaseModel):
    id: str
    name: str
    status: Optional[str]
    assignees: Optional[List[str]]
    due_date: Optional[str]
    content: Optional[str]

class ClickupTasksResponse(BaseModel):
    tasks: List[dict]  # Raw dict, can parse more deeply if desired

class GetTasksInput(BaseModel):
    list_id: str


class Status(BaseModel):
    status: str
    color: str
    hide_label: Optional[bool] = None


class Folder(BaseModel):
    id: str
    name: str
    hidden: bool
    access: bool


class Space(BaseModel):
    id: str
    name: str
    access: bool


class ClickupList(BaseModel):
    id: str
    name: str
    orderindex: int
    content: Optional[str] = None  # Make this optional too
    status: Optional[Status] = None  # Make status optional
    priority: Optional[str] = None
    assignee: Optional[str] = None
    task_count: Optional[int] = 0  # Provide default
    due_date: Optional[str] = None
    start_date: Optional[str] = None
    folder: Folder
    space: Space
    archived: bool
    override_statuses: bool
    permission_level: str

class ClickupListCompact(BaseModel):
    id: str
    name: str
    content: Optional[str]
    task_count: int


class ClickupListsResponse(BaseModel):
    lists: List[ClickupList]

class UpdateTaskInput(BaseModel):
    task_id: str
    name: Optional[str] = None
    content: Optional[str] = None
    due_date: Optional[str] = None


class DeleteTaskInput(BaseModel):
    task_id: str


@tool()
def get_clickup_lists() -> List[dict]:
    """
    Retrieves all lists and their descriptions from ClickUp.
    """
    headers = {
        "Authorization": CLICKUP_API_KEY
    }

    space_id = CLICKUP_DEFAULT_SPACE_ID

      # Get folders within the space
    res = requests.get(f"{BASE_URL}/space/{space_id}/list", headers=headers)
    res.raise_for_status()
    
    parsed = ClickupListsResponse.model_validate(res.json())
    
    compacts = [
        ClickupListCompact(**item.model_dump(include={"id", "name", "content", "task_count"}))
        for item in parsed.lists
    ]

    return compacts
  
class CreateTaskInput(BaseModel):
    list_id: str
    name: str
    description: Optional[str]

@tool(args_schema=CreateTaskInput)
def create_clickup_task(list_id: str, name: str, description: Optional[str] = None) -> str:
    """
    Creates a task in the specified ClickUp list. Always look up list ID with the "get lists" tool before creating a task.
    - list_id: ID of the ClickUp list
    - name: Title of the task
    - description: Optional description
    """
    headers = {
        "Authorization": CLICKUP_API_KEY,
        "Content-Type": "application/json"
    }


    payload = {
        "name": name,
        "content": description,
    }

    response = requests.post(f"{BASE_URL}/list/{list_id}/task", headers=headers, json=payload)

    if response.status_code >= 400:
        return f"❌ Error creating task: {response.status_code} {response.text}"

    task = response.json()
    return task


@tool(args_schema=GetTasksInput)
def get_clickup_tasks(list_id: str) -> List[dict]:
    """
    Retrieves all tasks in the specified ClickUp list.
    """
    headers = {
        "Authorization": CLICKUP_API_KEY
    }
    
    url = f"{BASE_URL}/list/{list_id}/task"
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    
    data = response.json()
    
    tasks = []
    for t in data.get("tasks", []):
        task = ClickupTask(
            id=t["id"],
            name=t["name"],
            status=t.get("status", {}).get("status"),
            assignees=[a["username"] for a in t.get("assignees", [])] if t.get("assignees") else None,
            due_date=t.get("due_date"),
            content=t.get("text_content"),
        )
        tasks.append(task.model_dump())
    
    return tasks

@tool(args_schema=UpdateTaskInput)
def update_clickup_task(
    task_id: str,
    name: Optional[str] = None,
    content: Optional[str] = None,
    due_date: Optional[str] = None
) -> str:
    """
    Updates a task in ClickUp.
    """
    headers = {
        "Authorization": CLICKUP_API_KEY,
        "Content-Type": "application/json"
    }

    payload = {}
    if name:
        payload["name"] = name
    if content:
        payload["content"] = content
    if due_date:
        payload["due_date"] = due_date

    if not payload:
        return "⚠️ No fields provided to update."

    url = f"{BASE_URL}/task/{task_id}"

    response = requests.put(url, headers=headers, json=payload)

    if response.status_code >= 400:
        return f"❌ Error updating task: {response.status_code} {response.text}"
    
    return f"✅ Task {task_id} updated successfully."

@tool(args_schema=DeleteTaskInput)
def delete_clickup_task(task_id: str) -> str:
    """
    Deletes a task from ClickUp.
    """
    headers = {
        "Authorization": CLICKUP_API_KEY,
    }

    url = f"{BASE_URL}/task/{task_id}"

    response = requests.delete(url, headers=headers)

    if response.status_code == 204:
        return f"✅ Task {task_id} deleted successfully."
    else:
        return f"❌ Failed to delete task {task_id}. Status: {response.status_code} {response.text}"