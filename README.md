# SpecFix AI

SpecFix AI is a "Requirement Intelligence" tool designed to help product managers, engineers, and teams write better requirements. It takes vague, poorly-structured, or incomplete user requirements and rewrites them into clearer, more actionable statements. If a requirement is too vague to properly understand, the tool will ask a targeted clarifying question instead of guessing.

The project leverages the **Google Agent Development Kit (ADK)** and **Gemini 2.5 Flash** model via a sequential agent pipeline to process text inputs effectively.

## 🚀 Key Features

- **Clarity Analysis**: Evaluates input requirements based on subject, target audience, intended outcome, and context.
- **Auto-Rewriting**: Automatically restructures and clarifies requirements that meet a baseline of context.
- **Smart Clarification**: Identifies missing context and asks a single, highly relevant clarifying question when the input is too vague.
- **Modern UI**: A sleek, minimal web interface with dark mode and noise-overlay design elements.

## 🛠️ Technology Stack

- **Backend framework**: FastAPI (Python)
- **AI Agent Framework**: Google ADK (`google-adk`)
- **LLM**: Google GenAI (`gemini-2.5-flash`)
- **Frontend**: Vanilla HTML, CSS, JavaScript
- **Server**: Uvicorn
- **Containerization**: Docker

## 📁 Project Structure

```text
SPe3cfix/
│
├── app/
│   ├── main.py       # FastAPI application and route definitions
│   └── agent.py      # Google ADK Sequential Agent pipeline configuration
│
├── static/
│   └── index.html    # Frontend UI
│
├── .env              # Environment variables (create based on env.txt)
├── Dockerfile.txt    # Docker container definition
├── requirements.txt  # Python dependencies
└── env.txt           # Sample environment variables reference
```

## 🧠 How It Works (The Agent Pipeline)

When a user submits a requirement, it goes through a pipeline of sequential AI agents (`app/agent.py`):

1. **Requirement Analyzer**: Checks if the requirement has enough context to be rewritten.
2. **Clarification Agent**: If unclear, generates a targeted question to ask the user.
3. **Rewriter Agent**: If clear, intelligently restructures and rewrites the requirement.
4. **Final Router Agent**: Selects the appropriate response (rewrite vs. question) and returns the JSON output to the frontend.

## 💻 Running Locally without Docker

### Prerequisites
- Python 3.12+
- Google Cloud / Gemini API access

### Setup Instructions

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up Environment Variables**:
   Copy the `env.txt` to `.env` and fill in your actual Google Cloud / Gemini credentials.
   ```bash
   cp env.txt .env
   ```
   *Required Variables:*
   - `PROJECT_ID`
   - `PROJECT_NUMBER`
   - `SA_NAME`
   - `SERVICE_ACCOUNT`
   - `MODEL` (defaults to `gemini-2.5-flash`)

3. **Run the FastAPI server**:
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload
   ```

4. **Access the application**:
   Open a browser and navigate to `http://localhost:8080`.

## 🐳 Running with Docker

You can use the provided `Dockerfile.txt` (rename it to `Dockerfile` if building standardly or use `-f`) to containerize and run the application.

```bash
# Rename Dockerfile.txt to Dockerfile (optional but recommended)
cp Dockerfile.txt Dockerfile

# Build the image
docker build -t specfix-ai .

# Run the container (Make sure to pass your env variables or use --env-file)
docker run -p 8080:8080 --env-file .env specfix-ai
```
