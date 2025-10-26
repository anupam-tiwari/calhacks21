# main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from runner import runner
from browserbase import Browserbase
import json

app = FastAPI()

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:3005", "http://127.0.0.1:3005", "http://localhost:3002", "http://127.0.0.1:3002"],  # Frontend URLs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.api_route(f"/api")
async def run_dynamic_endpoint(task: str):
    browser_run = await runner(task)
    return browser_run.final_result()  

@app.get("/")
def read_root():
    return {"message": "Hello from FastAPI in Docker!"}

# Generated code for task 1761497118190: get me prizes for this cal hacks 
@app.api_route(f"prize")
async def prize(task: str):
    browser_run = await runner(task)
    return browser_run.is_done()

# Generated code for task 1761497359198: get calhacks prizes 
@app.api_route(f"prize")
async def prize(task: str):
    browser_run = await runner(task)
    return browser_run.is_done()

