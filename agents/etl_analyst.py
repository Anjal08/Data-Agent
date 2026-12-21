
import os
import sys

sys.path.append(
    os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
)

from utils.llm_pick import pick_llm
from utils.etl_tools import ETLTools
from Models.schema import ETLAgentSchema

from langchain_core.messages import AIMessage, HumanMessage
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode
from langchain.tools import tool


# ------------------------------------ AGENT TOOLS ------------------------------------ #


@tool
def extract_load_tool(url: str, output_folder: str, format: str) -> str:
    """
    This tool extracts the data from the API (url) and loads it into
    the desired location (output_folder).

    Args:
        url: API endpoint from which to extract data.
        output_folder: Folder where extracted data will be saved.
        format: Format in which to save data (csv, json, parquet).

    Returns:
        A message indicating success or failure.
    """

    etl_tools = ETLTools()

    return etl_tools.extract_load(url, output_folder, format)


@tool
def transform_load_tool(
    input_file_path: str,
    output_folder: str,
    output_format: str,
    user_question: str
) -> str:
    """
    This tool transforms data from the specified file and loads it
    into the desired location (output_folder).

    Args:
        input_file_path: Path of the input data file.
        output_folder: Destination folder.
        output_format: Output format (csv, json, parquet).
        user_question: User's transformation requirement.

    Returns:
        Transformation result.
    """

    etl_tools = ETLTools()

    top_3_rows = etl_tools.transform_load_context(input_file_path)

    # Groq High model instead of Claude
    llm = pick_llm("high")

    prompt = f"""
            You are a Python Data Analyst who uses Pandas to analyze data.
            You need to provide only the Pandas Code that will help to perform
            the right ETL operations on the data stored in the file:
            {input_file_path}

            as per the user's question. Do not provide any explanation or
            additional text, only the code should be provided.

            The code should be executable in a Python environment with Pandas installed.

            Create the Pandas DataFrame from the data stored in:
            {input_file_path}

            Then write the code to transform and save the data at:
            {output_folder}

            Output format: {output_format}

            Here's the user's question:
            {user_question}

            Here's the context of the data:
            {top_3_rows}
    """

    response = llm.invoke(prompt).content

    # Optional Cleaning
    pandas_code = response.strip()

    if pandas_code.startswith("```python"):
        pandas_code = pandas_code[len("```python"):]

    elif pandas_code.startswith("```"):
        pandas_code = pandas_code[3:]

    if pandas_code.endswith("```"):
        pandas_code = pandas_code[:-3]

    pandas_code = pandas_code.strip()

    # Execute the Pandas code
    results = etl_tools.execute_code(pandas_code)

    return (
        f"The data is transformed and saved at {output_folder} "
        f"in {output_format} format.\n\n"
        f"Pandas Code Executed:\n{pandas_code}\n\n"
        f"Execution Result:\n{results}"
    )


# Toolkit
tools = [extract_load_tool, transform_load_tool]

# Groq High model instead of Claude
llm = pick_llm("high")

llm_bind = llm.bind_tools(tools)


# ---------------------------------------- AGENT GRAPH ---------------------------------------- #


def llm_node(state: ETLAgentSchema):

    messages = state.messages

    prompt = f"""
            You are a Python Data Analyst who has access to tools that can
            extract and load, transform and load data.

            You will be provided with a user's question and you would need
            to perform the right ETL operations as per the user's question.

            If the operation is performed then inform the user and end
            the conversation.

            Here's the chat history:
            {messages}
    """

    final_answer = llm_bind.invoke(prompt)

    state.messages = messages + [final_answer]

    return state


# Use LangGraph's PREBUILT ToolNode
tool_node = ToolNode(tools)


# Nodes & Edges
etl_analyst_graph = StateGraph(ETLAgentSchema)

etl_analyst_graph.add_node("llm_node", llm_node)
etl_analyst_graph.add_node("tool_node", tool_node)

etl_analyst_graph.add_edge(START, "llm_node")


def is_tool_call(state: ETLAgentSchema):

    tool_calls = state.messages[-1].tool_calls

    if tool_calls:
        return "tool_node"
    else:
        return "end"


etl_analyst_graph.add_conditional_edges(
    "llm_node",
    is_tool_call,
    {
        "tool_node": "tool_node",
        "end": END
    }
)

etl_analyst_graph.add_edge("tool_node", "llm_node")

etl_analyst = etl_analyst_graph.compile()


# ---------------------------------------- TESTING ---------------------------------------- #


if __name__ == "__main__":

    # Compile and visualize the Graph

    from IPython.display import Image

    img = Image(etl_analyst.get_graph().draw_mermaid_png())

    with open("etl_analyst_graph.png", "wb") as f:
        f.write(img.data)

    # Test 1: Extract data from API

    response = etl_analyst.invoke(
        {
            "messages": [
                HumanMessage(
                    content="""
                    I want to extract the data from the API endpoint
                    'https://pokeapi.co/api/v2/pokemon'
                    and save it to data/extract folder in CSV format.
                    """
                )
            ]
        }
    )

    # Test 2: Transform existing data
    # Uncomment this test when you want to run transformation.

    response = etl_analyst.invoke(
        {
            "messages": [
                HumanMessage(
                    content="""
                    I want to transform the data stored in
                    'data/extract/extracted_data.csv'
    
                    and save the transformed data in
                    'data/transform' folder in CSV format.
    
                    The transformation should filter the data
                    to show Bulbasaur Pokemon only.
                    """
                )
            ]
        }
    )

    print(response)
