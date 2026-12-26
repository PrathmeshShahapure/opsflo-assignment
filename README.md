# OpsFlo — AI Developer Take-Home Assignment

This repository contains my solutions to the OpsFlo AI Developer Technical Assessment. As required, I have selected two tasks: **Task 4 — Retrieval-Based AI Assistant (RAG Basics)**, followed by **Task 1 — Intelligent Maintenance Agent**.

| Task | Status |
|---|---|
| Task 4 — Retrieval-Based AI Assistant | Completed |
| Task 1 — Intelligent Maintenance Agent | Completed |

## Task 4: Maintenance RAG Assistant

A command-line assistant that answers industrial maintenance questions from a small set of documents. It retrieves the most relevant chunk from ChromaDB and passes it to a Groq-hosted LLM, which is instructed to answer only from that context.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Application development |
| LangChain | Document processing and integrations |
| `sentence-transformers/all-MiniLM-L6-v2` | Local embeddings (384 dimensions) |
| ChromaDB | Persistent vector database |
| Groq (`qwen/qwen3.8-27b`) | Answer generation |

## Project Structure

```text
opsflo-assignment/
├── maintenance-rag-assistant/
│   ├── chroma_db/              # Generated vector database
│   ├── documents/
│   │   ├── electrical_maintenance.txt
│   │   ├── mechanical_maintenance.txt
│   │   └── sensor_maintenance.txt
│   ├── ingest.py               # Loads, splits, embeds and stores documents
│   └── main.py                 # Interactive question-answering loop
├── screenshots/                # Sample runs
├── .env.example                # Template for environment variables
├── .gitignore
├── requirements.txt
└── README.md
```

## Setup Instructions

Run steps 1–4 from the repository root.

**1. Clone the repository**

```bash
git clone https://github.com/PrathmeshShahapure/opsflo-assignment.git
cd opsflo-assignment
```

**2. Create and activate a virtual environment**

```bash
python -m venv venv
source venv/bin/activate      # macOS / Linux
venv\Scripts\activate         # Windows
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Configure the API key**

Copy `.env.example` to `.env` and add your Groq key:

```env
GROQ_API_KEY=your_groq_api_key
```

The embedding model needs no API key. It is downloaded on first use and runs locally.

**5. Ingest the documents and start the assistant**

```bash
cd maintenance-rag-assistant
python ingest.py
python main.py
```

Run these from inside `maintenance-rag-assistant/`, because the document and database paths are relative. Type `exit` to quit.

## How the Code Works

### `ingest.py`

1. **Load:** reads every `.txt` file in `documents/` and records its path as metadata.
2. **Split:** uses `RecursiveCharacterTextSplitter` (chunk size 200 characters, overlap 20).
3. **Embed:** converts each chunk into a vector with `all-MiniLM-L6-v2`.
4. **Store:** resets the `maintenance_docs` collection and adds the chunks, so re-running does not create duplicates.

### `main.py`

1. **Connect:** opens the existing ChromaDB collection with the same embedding model.
2. **Ask:** reads a question in a loop and handles empty input and `exit`.
3. **Retrieve:** gets the closest chunk (`k=1`) and its distance.
4. **Prompt:** combines the chunk and question with instructions to use only that context.
5. **Generate:** calls the Groq model (temperature 0).
6. **Display:** prints the answer, distance, source file and retrieved chunk.

## Sample Inputs and Outputs

### Question covered by the documents

```text
Ask your maintenance question: What can cause an electrical motor to overheat?

Final Answer : According to the Electrical Maintenance Guide, electrical motor overheating can occur due to:
*   Excessive current
*   Loose electrical connections
*   Voltage imbalance
*   Poor ventilation
------------------------------------------------------------
Distance: 0.4087
Source: documents/electrical_maintenance.txt
Retrieved Chunk:
Electrical Maintenance Guide

Electrical motor overheating can occur due to excessive current,
loose electrical connections, voltage imbalance, or poor ventilation.
```

![Answer to a maintenance question](screenshots/relevant_question.png)

### Question outside the documents

```text
Ask your maintenance question: Who is Virat Kohli?

Final Answer : I don't have enough information in the maintenance documents to answer this question.
------------------------------------------------------------
Distance: 1.9749
Source: documents/sensor_maintenance.txt
Retrieved Chunk:
Sensor Maintenance Guide

Industrial sensors are used to monitor machine conditions
such as temperature, pressure, vibration, and position.
```

![Response to an unrelated question](screenshots/unrelated_question.png)

A chunk is still returned for an unrelated question because the search always returns the nearest match. The much larger distance shows it is a weak one.

## Assumptions

- The maintenance documents are trusted and accurate.
- Documents are plain-text files and questions are in English.
- Each question is independent, so no conversation history is needed.
- Documents change rarely, so rebuilding the whole collection is acceptable.

## Trade-offs Considered

| Decision | Benefit | Cost |
|---|---|---|
| Small chunks (200 characters) | Focused retrieval | Related details, such as a repair step and its safety warning, can be separated |
| `k=1` | Simple, with little irrelevant context | Answers that span several chunks may be incomplete |
| Local embedding model | No API key or per-request cost | Model download and local computation; limited to 256 word pieces per input |
| Hosted LLM (Groq) | No local LLM hardware needed | Needs an API key and internet; retrieved text is sent to Groq |
| Context-only prompt | Reduces unsupported answers | May decline questions the documents only partly cover |

## Improvements for Production

- Split by section and retrieve more chunks, keeping safety warnings with their procedures.
- Build an evaluation set to compare chunk sizes, `k` values and embedding models.
- Add a tested distance threshold to reject unrelated questions before calling the LLM.
- Try hybrid (keyword and semantic) search for part numbers and error codes.
- Support PDF documents and incremental indexing.
- Add error handling for API failures, plus logging and automated tests.
- Provide a web interface or API with authentication.

## Limitations

- The retrieval distance is not an accuracy score or a probability.
- The prompt reduces hallucinations but cannot guarantee they never happen.

## Task 1: Intelligent Maintenance Agent

An agent that takes a maintenance complaint in plain English, classifies it, assigns a priority, returns JSON and stores the result in SQLite.

### Files

```text
intelligent-maintenance-agent/
├── database.py   # Creates the table and saves results
├── agent.py      # LLM classification and safety rule
└── main.py       # Input loop and JSON output
```

### Run

Complete setup steps 1–4 above, then from the repository root:

```bash
cd intelligent-maintenance-agent
python main.py
```

Type `exit` to quit.

### How it works

1. The user enters a complaint.
2. The Groq model (`qwen/qwen3.8-27b`) returns a category and priority, validated with Pydantic.
3. A safety rule sets priority to High if the text contains `smoke`, `fire`, `spark`, `burning` or `electric shock`.
4. The result is saved in the `complaints` table and printed as JSON.

### Categories

| Category | Covers | Example |
|---|---|---|
| Electrical | Wiring, power, voltage, current | "The circuit breaker keeps tripping" |
| Mechanical | Bearings, vibration, noise, alignment, lubrication | "The pump bearing is making a grinding noise" |
| Sensor | Wrong or unstable readings, calibration | "The temperature sensor shows random values" |
| Unknown | Unclear or not a maintenance problem | "Hello, how are you?" |

### Priority levels

| Priority | Meaning |
|---|---|
| High | Safety hazard or equipment stopped |
| Medium | Working poorly, needs attention soon |
| Low | Minor issue, or not a maintenance problem |

### Database

Table `complaints`: `id`, `complaint`, `category`, `priority`, `created_at`. `CHECK` constraints allow only the listed categories and priorities.

### Sample input and output

```text
Describe the problem: There is smoke coming from the control panel
{
  "id": 2,
  "complaint": "There is smoke coming from the control panel",
  "category": "Electrical",
  "priority": "High"
}
```

### Assumptions

- Each complaint describes one main issue, in English.

### Trade-offs

- The LLM handles varied wording but can be wrong and needs internet.
- The keyword rule also matches phrases such as "no smoke" or "firewall".
- This is a fixed workflow with one LLM decision, not a multi-tool agent.
- If the LLM call fails, an error is shown and the complaint is not saved.

### Improvements for production

- Measure accuracy on labelled complaints.
- Save failed complaints for manual review.
- Add retries, logging and automated tests.
- Offer an API with authentication and use PostgreSQL.