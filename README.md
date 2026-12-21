# 🤖 AI-Powered Data Agent

An intelligent, multi-agent data analytics system built with **LangGraph, Groq, Python, PostgreSQL, and Pandas**. It understands natural-language requests and automatically routes them to specialized SQL or ETL agents.

<p align="center">
  <img src="data_agent_graph.png" alt="Data Agent Architecture" width="800">
</p>

## 🚀 Project Overview

The AI Data Agent simplifies data operations by allowing users to interact with data using natural language instead of manually writing SQL queries or transformation scripts.

The system consists of three main components:

- **Parent Data Agent:** Understands user requests and selects the appropriate specialist agent.
- **SQL Analyst Agent:** Converts natural-language questions into SQL queries, validates query safety, executes them against PostgreSQL, and generates human-readable answers.
- **ETL Analyst Agent:** Extracts data from API endpoints, loads it into CSV files, and performs transformations using Pandas.

## ✨ Key Features

### 1. Parent Data Agent – Intelligent Routing
- Uses an LLM-powered router to understand user intent.
- Routes database-related questions to the SQL Analyst Agent.
- Routes extraction and transformation requests to the ETL Analyst Agent.
- Orchestrates both specialist agents using LangGraph.

### 2. SQL Analyst Agent
- Natural-language-to-SQL generation.
- Database schema awareness.
- SQL safety validation before execution.
- PostgreSQL query execution.
- Human-readable analytical responses.

<p align="center">
  <img src="sql_analyst_graph.png" alt="SQL Analyst Agent Graph" width="700">
</p>

### 3. ETL Analyst Agent
- Extracts data from REST API endpoints.
- Saves extracted data in CSV format.
- Uses Pandas for data transformation.
- Generates transformation code based on user instructions.
- Saves transformed datasets to the output directory.

<p align="center">
  <img src="etl_analyst_graph.png" alt="ETL Analyst Agent Graph" width="700">
</p>

## 🏗️ System Architecture

```text
                    USER QUERY
                        |
                        v
               PARENT DATA AGENT
                  (LLM Router)
                        |
                Conditional Routing
                   /         \
                  /           \
                 v             v
          SQL ANALYST       ETL ANALYST
             AGENT             AGENT
               |                 |
               v                 v
          PostgreSQL         REST APIs
               |                 |
               v                 v
          SQL Results       Data Extraction
                                 |
                                 v
                           Pandas Transform
                                 |
                                 v
                            CSV Storage
```

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| LangGraph | Agent orchestration and workflow management |
| LangChain | LLM integration and tool calling |
| Groq | LLM inference |
| PostgreSQL | Relational database |
| Psycopg2 | PostgreSQL connectivity |
| Pandas | Data transformation |
| Pydantic | Structured data schemas and validation |
| uv | Python dependency and environment management |

## 📁 Project Structure

```text
Data-Agent/
│
├── agents/
│   ├── data_agent.py          # Parent router agent
│   ├── sql_analyst.py         # SQL specialist agent
│   └── etl_analyst.py         # ETL specialist agent
│
├── Models/
│   └── schema.py              # Agent state and output schemas
│
├── utils/
│   ├── database.py            # PostgreSQL operations
│   ├── etl_tools.py           # Extraction and transformation tools
│   └── llm_pick.py            # Groq model selection
│
├── data/
│   ├── extract/               # Extracted datasets
│   └── transform/             # Transformed datasets
│
├── src/
│   └── data_agent/
│
├── main.py                    # Application entry point
├── feed_db.py                 # Database data-loading script
├── pyproject.toml             # Project dependencies
├── uv.lock                    # Dependency lock file
├── .env.example               # Environment variable template
└── README.md
```

## ⚙️ Installation and Setup

### Prerequisites

- Python 3.12 or higher
- PostgreSQL
- Git
- uv package manager
- Groq API key

### 1. Clone the repository

```bash
git clone https://github.com/Anjal08/Data-Agent.git
cd Data-Agent
```

### 2. Install dependencies

```bash
uv sync
```

### 3. Configure environment variables

Create a `.env` file in the project root.

Add your Groq API key and PostgreSQL connection settings. Use the exact database environment variable names expected by `utils/database.py`.

```env
GROQ_API_KEY=your_groq_api_key

# Add your PostgreSQL connection settings here
```

**Security:** Never commit your actual `.env` file or expose API keys and database passwords.

### 4. Configure PostgreSQL

- Make sure PostgreSQL is running.
- Create or configure the database.
- Load the required tables and data using the database setup provided in the project.
- Verify the database connection before running the SQL Analyst Agent.

### 5. Run the application

```bash
uv run python main.py
```

## 🧪 Example Use Cases

### SQL Analyst Agent

**User query:**

```text
Show me all the distinct payment methods
available in the payments table.
```

**Generated SQL:**

```sql
SELECT DISTINCT payment_method
FROM payments
LIMIT 10;
```

**Result:**

- debit_card
- credit_card
- google_pay
- apple_pay
- paypal

### ETL Analyst Agent – Data Extraction

**User query:**

```text
Extract data from:
https://pokeapi.co/api/v2/pokemon

Save the extracted data in CSV format
inside the data/extract folder.
```

**Output:**

```text
data/extract/extracted_data.csv
```

### ETL Analyst Agent – Data Transformation

**User query:**

```text
Transform the extracted Pokémon data
and filter it to show only Bulbasaur.
Save the result in CSV format.
```

**Output:**

```text
data/transform/filtered_bulbasaur.csv
```

## 🔄 Workflow

1. User submits a natural-language request.
2. Parent Data Agent analyzes the request.
3. Router selects the SQL or ETL specialist.
4. The selected agent invokes the required tools.
5. The requested database or data-processing operation is performed.
6. The agent returns a human-readable response.

## 🔮 Future Improvements

- Streamlit-based conversational interface.
- Improved logging and error handling.
- Secure sandboxed execution of transformation operations.
- Docker containerization.
- Cloud deployment on Microsoft Azure.
- Support for additional data sources and storage formats.

## ⚠️ Project Limitations

This is a learning and portfolio prototype. LLM-generated transformation code currently uses Python execution and should not be exposed to untrusted input without sandboxing and appropriate security controls.

## 👩‍💻 Author

**Anjali Patel**

B.Tech – Computer Science and Engineering

[GitHub Profile](https://github.com/Anjal08)

---

⭐ If you find this project interesting, consider giving the repository a star!
