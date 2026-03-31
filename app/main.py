import json
import re
import uuid
import logging

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai.types import Content, Part

from app.agent import root_agent
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

app = FastAPI(title="SpecFix AI")
app.mount("/static", StaticFiles(directory="static"), name="static")
session_service = InMemorySessionService()

runner = Runner(
    agent=root_agent,
    app_name="specfix",
    session_service=session_service,
)


class RewriteRequest(BaseModel):
    text: str = Field(..., min_length=3, max_length=2000)


def clean_output(text: str):
    text = text.strip()
    text = re.sub(r"^```json\s*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"^```\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {"raw_output": text}


@app.get("/health")
def health():
    return {"status": "ok", "service": "SpecFix AI"}

@app.get("/")
def ui():
    return FileResponse("static/index.html")

@app.post("/analyze")
async def analyze(req: RewriteRequest):
    try:
        session_id = str(uuid.uuid4())

        await session_service.create_session(
            app_name="specfix",
            user_id="api_user",
            session_id=session_id,
        )

        user_message = Content(role="user", parts=[Part(text=req.text)])

        final_text = None

        async for event in runner.run_async(
            user_id="api_user",
            session_id=session_id,
            new_message=user_message,
        ):
            author = getattr(event, "author", "unknown")
            is_final = event.is_final_response()
            logging.info(f"Event | author={author} | is_final={is_final}")

            if event.content and event.content.parts:
                for part in event.content.parts:
                    if hasattr(part, "text") and part.text:
                        final_text = part.text  # last text wins

        logging.info(f"Final text: {final_text!r}")

        if not final_text:
            raise HTTPException(
                status_code=500,
                detail="Agent returned no response. Check Cloud Logging.",
            )

        return clean_output(final_text)

    except HTTPException:
        raise
    except Exception as e:
        logging.exception("Unhandled error in /analyze")
        raise HTTPException(status_code=500, detail=str(e))