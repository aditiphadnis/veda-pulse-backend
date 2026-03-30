import os
import uvicorn
from fastapi import FastAPI, Query
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai.types import Content, Part
from veda_pulse.agent import root_agent

app = FastAPI()

# Set up ADK runner with in-memory session
session_service = InMemorySessionService()
runner = Runner(
    agent=root_agent,
    app_name="veda_pulse",
    session_service=session_service
)

@app.get("/analyze")
async def analyze_nutrition(ingredients: str = Query(..., description="List of ingredients")):
    try:
        session = await session_service.create_session(
            app_name="veda_pulse",
            user_id="api_user"
        )

        message = Content(role="user", parts=[Part(text=f"Analyze these: {ingredients}")])

        all_events = []
        final_response = None

        async for event in runner.run_async(
            user_id="api_user",
            session_id=session.id,
            new_message=message
        ):
            if event.content and event.content.parts:
                for part in event.content.parts:
                    # Tool call
                    if hasattr(part, 'function_call') and part.function_call:
                        all_events.append({
                            "type": "tool_call",
                            "tool": part.function_call.name,
                            "args": dict(part.function_call.args)
                        })
                    # Tool result
                    elif hasattr(part, 'function_response') and part.function_response:
                        all_events.append({
                            "type": "tool_result",
                            "tool": part.function_response.name,
                            "result": str(part.function_response.response)
                        })
                    # ✅ Text — only add to steps if NOT the final response
                    elif hasattr(part, 'text') and part.text:
                        if event.is_final_response():
                            final_response = part.text  # capture as final
                        else:
                            all_events.append({
                                "type": "text",
                                "content": part.text
                            }) 

        # ✅ Fix: pick the longest text event as final answer
        text_events = [e for e in all_events if e["type"] == "text"]
        if text_events:
            final_response = max(text_events, key=lambda e: len(e["content"]))["content"]
            # Remove it from steps so it doesn't show up twice
            all_events = [e for e in all_events if e.get("content") != final_response]

        return {
            "final_answer": final_response,
            "steps": all_events
        }

    except Exception as e:
        return {"error": str(e)}

@app.get("/")
async def health():
    return {"status": "Veda Pulse is online"}



if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    uvicorn.run(app, host="0.0.0.0", port=port)
