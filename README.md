# LangGraph Research Pipeline with Memory

A multi-step AI research pipeline built with LangGraph and GPT-4o-mini that 
remembers previous research sessions and builds on them with each run.

## How It Works

The pipeline uses two nodes and a SQLite checkpointer for persistence:
```
research → update_history → END
```

| Node | Role |
|---|---|
| `research` | Experienced research analyst — researches the topic, builds on previous sessions |
| `update_history` | Appends current response to history for future sessions |

State is persisted in a local SQLite database (`research_memory.db`). Each topic 
gets its own thread, identified by the topic name. Running the same topic again 
automatically loads and builds on previous research.

## Key Concepts Demonstrated

- **LangGraph state management** — shared state passed between nodes
- **SQLite checkpointing** — persistent memory across sessions
- **Thread-based sessions** — topic name used as thread ID
- **Iterative prompt engineering** — each run goes deeper, not wider

## Setup

1. Clone the repository and create a virtual environment:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Create a `.env` file:
```
OPENAI_API_KEY=your-key-here
```

3. Create the src directory if needed:
```bash
mkdir -p src
```

## Usage
```bash
python src/memory_test.py
```

Enter a research topic when prompted. Run the same topic multiple times to see 
the pipeline build on previous research.

## Querying the SQLite Database

To inspect the research memory database directly:
```bash
# Open the database
sqlite3 research_memory.db

# See all tables
.tables

# See table structure
.schema

# List all researched topics
SELECT DISTINCT thread_id FROM checkpoints;

# Count sessions per topic
SELECT thread_id, COUNT(*) as sessions 
FROM checkpoints 
GROUP BY thread_id;

# Exit
.quit
```

Note: Research content is stored as serialized blobs and is not directly 
readable via SQL. Use the pipeline's built-in state loading to read previous 
research programmatically.

## Dependencies

| Package | Purpose |
|---|---|
| `langgraph` | Stateful workflow orchestration |
| `langgraph-checkpoint-sqlite` | SQLite persistence for checkpoints |
| `langchain` | LLM abstraction and message formatting |
| `langchain-openai` | OpenAI chat model integration |
| `python-dotenv` | Load API keys from `.env` |

## About

Research pipeline with persistent memory using LangGraph and SQLite.