
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()


def pick_llm(level: str):

    models = {
        "low": "openai/gpt-oss-20b",
        "medium": "qwen/qwen3.8-27b",
        "high": "openai/gpt-oss-120b"
    }

    level = level.strip().lower()

    if level not in models:
        raise ValueError(f"Invalid level: {level}")

    llm = ChatGroq(
        model=models[level],
        temperature=0
    )

    return llm





