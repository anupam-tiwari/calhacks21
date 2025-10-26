from typing import Union
from fastapi import FastAPI
import subprocess
import os
import socket
from fastapi.middleware.cors import CORSMiddleware
from runner import runner
import json
from pydantic import BaseModel
import chromadb
from fetchai import agent, get_agent_response

app = FastAPI()
chroma_client = chromadb.Client()

os.environ['TOKENIZERS_PARALLELISM'] = 'false'
# Get or create the collection
try:
    collection = chroma_client.get_collection("apis")
except:
    collection = chroma_client.create_collection("apis")

class Task(BaseModel):
    taskid: int
    name: str
    task_endpoint: str = ""  # Optional field with default
    method: str
    url: str
    workflow_description: str = ""  # Optional workflow description
    generated_workflow: str = ""  # Optional generated workflow from Lava

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:3005", "http://127.0.0.1:3005", "http://localhost:3002", "http://127.0.0.1:3002"],  # Frontend URLs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

async def get_fast_api_route(desc: str, endpoint_name: str) -> str:
    """
    Generate FastAPI code using a common template and verify it with fetchai agent.
    
    Args:
        desc: Task description (e.g., "get first paragraph from python page on wikipedia")
        endpoint_name: Name for the endpoint and function
    
    Returns:
        FastAPI route code as a string using the common template
    """
    # Create endpoint name from the task description (sanitize for Python function name)
    # Remove special characters, replace spaces with underscores
    sanitized_name = endpoint_name.replace('-', '_').replace(' ', '_')
    
    # Generate code using the common template
    code = f"""@app.api_route(f"{endpoint_name}")
async def {sanitized_name}(task: str):
    browser_run = await runner(task)
    return browser_run.is_done()
"""
    # Verify the code using fetchai agent
    try:
        verification_prompt = f"""Verify this FastAPI code for the task: {desc}

Generated code:
{code}



Requirements:
1. The code uses the proper template with @app.api_route
2. The function is async and uses the runner function correctly
3. The endpoint parameter is properly handled
4. The code is syntactically correct

Respond with:
- "VALID" if the code is correct
- "INVALID" if there's an issue"""
        
        # Use the fetchai agent to verify the code
        verification_response = await get_agent_response(verification_prompt)
        
        # If the agent says it's invalid, return the code with a warning comment
        if verification_response.strip().startswith("INVALID"):
            code = f"# Warning: {verification_response}\n{code}"
        elif "VALID" in verification_response.upper():
            # Code is valid, return as is
            pass
        
    except Exception as e:
        # If verification fails, still return the code but with a warning
        code = ''
    
    return code

@app.get("/fast_api_route")
async def fast_api_route(desc: str, endpoint_name: str):
    return await get_fast_api_route(desc, endpoint_name)


def container_status(container: str):
    """
    Check if a container with the given name is running.
    """
    result = subprocess.run(
        ["docker", "ps", "--filter", f"name={container}", "--format", "{{.ID}}"],
        capture_output=True,
        text=True
    )
    return bool(result.stdout.strip())

@app.get("/user_instance")
def user_instance(user_id: str = "default"):
    try: 
        is_running = container_status(f"{user_id}")
        if is_running:
            # Try to get the port mapping for this container
            port_result = subprocess.run(
                ["docker", "port", f"{user_id}", "8000"],
                capture_output=True,
                text=True
            )
            if port_result.returncode == 0 and port_result.stdout.strip():
                # Example output: "0.0.0.0:12345\n"
                port_line = port_result.stdout.strip().split('\n')[0]
                url = f"http://{port_line.split(':')[0]}:{port_line.split(':')[1]}"
            else:
                # Fallback to default (could be improved)
                url = f"http://localhost:8000/{user_id}"
            return {"status": "success", "message": "Instance Running at:", "url": url}
        else:
            return {"status": "error", "message": "Instance Not Running"}
    except Exception as e:
        return {"status": "error", "message": str(e), "user_id": user_id}
   
@app.get("/spinup")
async def spinup(name: str = "default-container"):
    """
    Spin up a Docker container from the docker directory.
    """
    try:
        # Check if the container is already running
        is_running = container_status(name)
        if is_running:
            # If already running, fetch the actual host:port mapping for the container
            port_result = subprocess.run(
                ["docker", "port", f"{name}", "8000"],
                capture_output=True,
                text=True
            )
            if port_result.returncode == 0 and port_result.stdout.strip():
                port_line = port_result.stdout.strip().split('\n')[0]
                url = f"http://{port_line.split(':')[0]}:{port_line.split(':')[1]}"
            else:
                url = f"http://localhost:8000/{name}"
            return {"status": "success", "message": "Instance Already Running", "url": url}
        
        # Get the absolute path to the docker directory
        docker_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "server", "docker")
        
        # Build the Docker image first
        build_result = subprocess.run(
            ["docker", "build", "-t", "calhacks-app", "-f", "file.dockerfile", "."],
            cwd=docker_dir,
            capture_output=True,
            text=True
        )
        
        if build_result.returncode != 0:
            return {"status": "error", "message": f"Failed to build image: {build_result.stderr}"}
        
        # Find an available host port for the container
        import socket
        host_port = None
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind(('', 0))
            host_port = s.getsockname()[1]

        # Run the container with dynamic port mapping
        run_result = subprocess.run(
            ["docker", "run", "-d", "-p", f"{host_port}:8000", "--name", name, "calhacks-app"],
            capture_output=True,
            text=True
        )
        
        if run_result.returncode != 0:
            return {"status": "error", "message": f"Failed to start container: {run_result.stderr}"}
        
        url = f"http://localhost:{host_port}"
        return {"status": "success", "message": "Instance Created Successfully", "url": url}
        
    except Exception as e:
        return {"status": "error", "message": str(e)}
    
@app.get("/task")
async def task(taskid: int):
    try:
        return {"status": "success", "task": json.loads(collection.get(ids=[str(taskid)])['documents'][0])}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/get_tasks")
async def get_tasks():
    try:
        # Get all documents from the collection
        results = collection.get()
        
        # Check if we have any documents
        if not results or 'documents' not in results or not results['documents']:
            return {"status": "success", "tasks": []}
        
        # Parse the JSON strings back to dictionaries
        tasks = [json.loads(doc) for doc in results['documents']]
        
        return {"status": "success", "tasks": tasks}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/container_logs")
def container_logs(container_name: str, lines: int = 100):
    """
    Get logs from a Docker container.
    """
    try:
        # Check if container exists
        if not container_status(container_name):
            return {"status": "error", "message": "Container not found or not running"}
        
        # Get logs from the container
        result = subprocess.run(
            ["docker", "logs", "--tail", str(lines), container_name],
            capture_output=True,
            text=True
        )
        
        if result.returncode != 0:
            return {"status": "error", "message": f"Failed to get logs: {result.stderr}"}
        
        return {"status": "success", "logs": result.stdout}
        
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.post('/create_task')
async def create_task(task: Task, session_id: str):
    """
    Create a new task and add it to the schema. If task with same ID exists, it will be updated.
    Also generates FastAPI code, appends to docker/main.py, and rebuilds docker container.
    """
    try:
        task_updated = False
        # Check if task already exists
        try:
            existing = collection.get(ids=[str(task.taskid)])
            # If exists, update it
            if existing['ids']:
                collection.update(
                    ids=[str(task.taskid)],
                    documents=[json.dumps(task.model_dump())]
                )
                task_updated = True
        except:
            pass
        
        # Add new task if not updated
        if not task_updated:
            collection.add(
                ids=[str(task.taskid)],
                documents=[json.dumps(task.model_dump())]
            )
        
        # Get docker directory path
        docker_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "server", "docker")
        
        # Generate FastAPI code using get_fast_api_route
        try:
            # Use task_endpoint if provided, otherwise create endpoint name from task name
            endpoint_name = task.task_endpoint if task.task_endpoint else f"task-{task.taskid}"
            
            # Use generated_workflow if available, otherwise use the API name
            task_description = task.generated_workflow if task.generated_workflow else task.name
            
            generated_code = await get_fast_api_route(task_description, endpoint_name)

            # Read current docker/main.py
            docker_main_path = os.path.join(docker_dir, "main.py")
            with open(docker_main_path, 'r') as file:
                docker_main_content = file.read()
            
            # Append the generated code to docker/main.py
            # Add before the last lines that close the file
            new_content = docker_main_content.rstrip()
            
            # Check if the generated code already exists to avoid duplicates
            # Look for a comment with this task id
            if f"# Generated code for task {task.taskid}" not in new_content:
                # Add a separator and the new code
                new_content += f"\n\n# Generated code for task {task.taskid}: {task.name}\n"
                new_content += generated_code
                new_content += "\n"
                
                # Write back to file
                with open(docker_main_path, 'w') as file:
                    file.write(new_content)
        except Exception as e:
            return {"status": "error", "message": f"Failed to generate code: {str(e)}"}
        
        # Update api_schema.json file
        api_schema_path = os.path.join(docker_dir, "api_schema.json")
        
        # Read existing schema
        try:
            with open(api_schema_path, 'r') as file:
                api_schema = json.load(file)
                if not isinstance(api_schema, list):
                    api_schema = []
        except (FileNotFoundError, json.JSONDecodeError):
            api_schema = []
        
        # Check if task already exists in schema and update it, otherwise append
        task_dict = task.model_dump()
        task_found = False
        for i, api in enumerate(api_schema):
            if api.get('taskid') == task.taskid:
                api_schema[i] = task_dict
                task_found = True
                break
        
        if not task_found:
            api_schema.append(task_dict)
        
        # Write back to file
        with open(api_schema_path, 'w') as file:
            json.dump(api_schema, file, indent=2)
        
        # Trigger docker container rebuild
        container_name = session_id
        
        portNumber = subprocess.run(["docker","port", container_name],
                                    capture_output=True,
            text=True).stdout.split(':')[-1]
        print(portNumber)
        
        # Stop and remove existing container if it exists
        stop_result = subprocess.run(
            ["docker", "stop", container_name],
            capture_output=True,
            text=True
        )
        
        
        remove_result = subprocess.run(
            ["docker", "rm", container_name],
            capture_output=True,
            text=True
        )
        
        # Build the Docker image
        build_result = subprocess.run(
            ["docker", "build", "-t", "calhacks-app", "-f", "file.dockerfile", "."],
            cwd=docker_dir,
            capture_output=True,
            text=True
        )
        
        if build_result.returncode != 0:
            return {"status": "error", "message": f"Failed to build image: {build_result.stderr}"}
        
        # Find an available host port for the container
        host_port = portNumber
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind(('', 0))
            host_port = s.getsockname()[1]
        
        # Run the container with dynamic port mapping
        run_result = subprocess.run(
            ["docker", "run", "-d", "-p", f"{host_port}:8000", "--name", container_name, "calhacks-app"],
            capture_output=True,
            text=True
        )
        
        if run_result.returncode != 0:
            return {"status": "error", "message": f"Failed to start container: {run_result.stderr}"}
        
        url = f"http://localhost:{host_port}"
            
        return {"status": "success", "message": "Task created and container restarted successfully", "task": task.model_dump(), "url": url}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.delete('/delete_task/{taskid}')
async def delete_task(taskid: int):
    """
    Delete a task by ID.
    """
    try:
        collection.delete(ids=[str(taskid)])
        return {"status": "success", "message": "Task deleted successfully"}
    except Exception as e:
        return {"status": "error", "message": str(e)}