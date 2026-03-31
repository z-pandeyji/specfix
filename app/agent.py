import os
import logging

from dotenv import load_dotenv
from google.adk import Agent
from google.adk.agents import SequentialAgent

load_dotenv()

try:
    import google.cloud.logging
    cloud_logging_client = google.cloud.logging.Client()
    cloud_logging_client.setup_logging()
except Exception as e:
    logging.basicConfig(level=logging.INFO)
    logging.warning(f"Cloud logging unavailable: {e}")

MODEL = os.getenv("MODEL", "gemini-2.5-flash")


# ── Agent 1: Analyze clarity ──────────────────────────────────────────────────
requirement_analyzer = Agent(
    name="requirement_analyzer",
    model=MODEL,
    description="Checks whether the requirement is clear enough to rewrite.",
    instruction="""
You are a requirement clarity analyzer.

Evaluate the user's requirement and decide whether it is clear enough to rewrite.

A requirement is UNCLEAR if it is missing:
- the subject or feature being discussed
- the target user or audience
- the intended outcome
- enough context to rewrite without heavy guessing

Return ONLY a JSON object in this exact format (no markdown, no code fences):
{
  "is_clear": true,
  "reason": "short explanation",
  "missing_fields": []
}
""",
    output_key="analysis_json",
)


# ── Agent 2: Ask a clarifying question if unclear ─────────────────────────────
clarification_agent = Agent(
    name="clarification_agent",
    model=MODEL,
    description="Generates one clarifying question if the requirement is too vague.",
    instruction="""
You are given a user requirement and an analysis result in session state.

Check analysis_json from state:
- If is_clear is false → generate exactly one strong clarifying question
- If is_clear is true → return an empty JSON object: {}

The question should ask for the single most important missing context.

Return ONLY a JSON object (no markdown, no code fences):
{
  "status": "needs_clarification",
  "input": "<original requirement>",
  "clarifying_question": "<your question>"
}

Or if clear:
{}
""",
    output_key="clarification_output",
)


# ── Agent 3: Rewrite if clear ─────────────────────────────────────────────────
rewriter_agent = Agent(
    name="rewriter_agent",
    model=MODEL,
    description="Rewrites the requirement into a clearer, more actionable statement.",
    instruction="""
You are given a user requirement and an analysis result in session state.

Check analysis_json from state:
- If is_clear is true → rewrite the requirement
- If is_clear is false → return an empty JSON object: {}

Rules for rewriting:
- Preserve original meaning
- Improve clarity and structure
- Keep it concise and implementation-friendly
- Works for software, product, ops, marketing, HR, and general workflow requirements

Return ONLY a JSON object (no markdown, no code fences):
{
  "status": "completed",
  "input": "<original requirement>",
  "rewritten_requirement": "<clearer version>"
}

Or if unclear:
{}
""",
    output_key="rewrite_output",
)


# ── Agent 4: Pick and return the right output ─────────────────────────────────
final_router_agent = Agent(
    name="final_router_agent",
    model=MODEL,
    description="Returns the correct final output based on clarity analysis.",
    instruction="""
You are the final output selector.

From session state you have:
- analysis_json
- clarification_output
- rewrite_output

Rules:
- If analysis_json.is_clear is false → return clarification_output exactly as-is
- If analysis_json.is_clear is true → return rewrite_output exactly as-is

Return ONLY raw JSON. No markdown. No explanation. No code fences.
""",
    output_key="final_output",
)


# ── Sequential pipeline ───────────────────────────────────────────────────────
root_agent = SequentialAgent(
    name="specfix_pipeline",
    description="Analyzes a requirement and either asks for clarification or rewrites it.",
    sub_agents=[
        requirement_analyzer,
        clarification_agent,
        rewriter_agent,
        final_router_agent,
    ],
)