from datetime import datetime
from uuid import uuid4
from uagents import Agent, Context
from uagents.protocol import Protocol
from uagents.setup import fund_agent_if_low
from uagents_core.contrib.protocols.chat import (
   ChatAcknowledgement,
   ChatMessage,
   EndSessionContent,
   StartSessionContent,
   TextContent,
   chat_protocol_spec,
)
from groq import Groq
import os

# Initialize Groq client for verification purposes (used by main.py)
# API key should be set via environment variable GROQ_API_KEY
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY environment variable is not set")
groq_client = Groq(api_key=GROQ_API_KEY)

# Initialize the agent
agent = Agent(
    name="chat_agent",
    seed="chat_agent_seed",
    port=8000,
)

# Fund the agent if needed
fund_agent_if_low(agent.wallet.address())


# Initialize the chat protocol with the standard chat spec
chat_proto = Protocol(spec=chat_protocol_spec)


# Utility function to wrap plain text into a ChatMessage
def create_text_chat(text: str, end_session: bool = False) -> ChatMessage:
    content = [TextContent(type="text", text=text)]
    return ChatMessage(
        timestamp=datetime.utcnow(),
        msg_id=uuid4(),
        content=content,
    )


# Utility function to process message using Fetch.ai agent
async def get_agent_response(ctx=None, user_message=None):
    """Process message using Fetch.ai agent capabilities. Can be called with or without Context."""
    try:
        # Handle different calling contexts
        # If called with just a string from main.py (ctx will be the string, user_message will be None)
        if isinstance(ctx, str) and user_message is None:
            user_message = ctx
            ctx = None
        # If called with Context from fetchai.py
        elif isinstance(ctx, Context) and user_message is not None:
            ctx.logger.info(f"Processing message: {user_message}")
        
        if user_message is None:
            return "Error: No message provided"
        
        # Use Groq to process and verify the message
        response = await get_groq_response(user_message)
        
        return response
    except Exception as e:
        return f"Error processing message: {str(e)}"


# Utility function to get chat response from Groq (for verification purposes in main.py)
async def get_groq_response(user_message: str) -> str:
    """Send message to Groq and get AI response - used for code verification"""
    try:
        # Determine if this is a code verification request
        is_code_verification = "Verify this" in user_message or "FastAPI code" in user_message
        
        system_prompt = "You are a helpful assistant."
        if is_code_verification:
            system_prompt = """You are a code verification expert. Your task is to verify FastAPI code. 
Analyze the code carefully and respond with:
- "VALID" if the code is correct and follows best practices
- "INVALID: [reason]" if there are issues with the code

Be thorough but concise in your validation."""
        
        chat_completion = groq_client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": user_message
                }
            ],
            model="llama-3.3-70b-versatile",
            temperature=0.7,
            max_tokens=1024,
        )
        return chat_completion.choices[0].message.content
    except Exception as e:
        return f"Error getting response: {str(e)}"


# Handle incoming chat messages
@chat_proto.on_message(ChatMessage)
async def handle_message(ctx: Context, sender: str, msg: ChatMessage):
   ctx.logger.info(f"Received message from {sender}")
  
   # Always send back an acknowledgement when a message is received
   await ctx.send(sender, ChatAcknowledgement(timestamp=datetime.utcnow(), acknowledged_msg_id=msg.msg_id))


   # Process each content item inside the chat message
   for item in msg.content:
       # Marks the start of a chat session
       if isinstance(item, StartSessionContent):
           ctx.logger.info(f"Session started with {sender}")
      
       # Handles plain text messages (from another agent or ASI:One)
       elif isinstance(item, TextContent):
           ctx.logger.info(f"Text message from {sender}: {item.text}")
           
           # Get response from Fetch.ai agent
           agent_response = await get_agent_response(ctx, item.text)
           ctx.logger.info(f"Agent response: {agent_response}")
           
           # Send the agent response back
           response_message = create_text_chat(agent_response)
           await ctx.send(sender, response_message)

       # Marks the end of a chat session
       elif isinstance(item, EndSessionContent):
           ctx.logger.info(f"Session ended with {sender}")
       # Catches anything unexpected
       else:
           ctx.logger.info(f"Received unexpected content type from {sender}")


# Handle acknowledgements for messages this agent has sent out
@chat_proto.on_message(ChatAcknowledgement)
async def handle_acknowledgement(ctx: Context, sender: str, msg: ChatAcknowledgement):
   ctx.logger.info(f"Received acknowledgement from {sender} for message {msg.acknowledged_msg_id}")


# Include the chat protocol and publish the manifest to Agentverse
agent.include(chat_proto, publish_manifest=True)


if __name__ == "__main__": 
    agent.run()
