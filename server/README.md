# Backend Server

FastAPI backend server for the CalHacks 12 project.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up environment variables in `.env`:
```bash
GROQ_API_KEY=your_groq_api_key
BROWSERBASE_API_KEY=your_browserbase_api_key
```

3. Run the server:
```bash
python main.py
```

## API Endpoints

- `GET /fast_api_route` - Generate FastAPI route code
- `GET /spinup` - Spin up a Docker container
- `GET /user_instance` - Check user instance status
- `POST /create_task` - Create a new task
- `GET /get_tasks` - Get all tasks
- `DELETE /delete_task/{taskid}` - Delete a task
- `GET /container_logs` - Get container logs

## Docker Integration

The server can spin up Docker containers with dynamic FastAPI endpoints. Containers are built from the `docker/` directory.

## Requirements

See `requirements.txt` for Python dependencies.
