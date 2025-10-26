from browser_use import Agent, ChatOpenAI, Browser
from dotenv import load_dotenv
import asyncio
from browser_use import Agent
from browser_use.llm import ChatGroq
from browserbase import Browserbase
import os

# Load environment variables
load_dotenv()

# Get API keys from environment variables
groq_api_key = os.getenv("GROQ_API_KEY")
browserbase_api_key = os.getenv("BROWSERBASE_API_KEY")

if not groq_api_key:
    raise ValueError("GROQ_API_KEY environment variable is not set")
if not browserbase_api_key:
    raise ValueError("BROWSERBASE_API_KEY environment variable is not set")

llm = ChatGroq(
	model='meta-llama/llama-4-maverick-17b-128e-instruct',
    api_key=groq_api_key,
)

async def agent_runner(task):
    bb = Browserbase(api_key=browserbase_api_key)
    session = bb.sessions.create(project_id="a1a07060-1a76-427d-a997-c672cff8d824")

    browser = Browser(
        use_cloud=True,
        cdp_url=session.connect_url
    )
    
    agent = Agent(
        task=task,
        browser=browser,
        llm=llm,
    )
    
    data = await agent.run()
    bb.sessions.update(
        session.id, 
        status="REQUEST_RELEASE",
        project_id="a1a07060-1a76-427d-a997-c672cff8d824"
    )
    return data

async def runner(task):
    return await agent_runner(task)