import os
import sys

sys.path.append(
    os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
)

from utils.llm_pick import pick_llm
from Models.schema import RouterSchema, DataAgentSchema
from langchain_core.messages import HumanMessage
from langgraph.graph import StateGraph, START, END

from agents.etl_analyst import etl_analyst
from agents.sql_analyst import sql_analyst


llm = pick_llm("high")


# ---------------------------- DATA AGENT GRAPH ---------------------------- #

def router_node(state: DataAgentSchema):

    message = state.messages[-1].content

    prompt = f"""
    You are a routing agent for a Data Agent.

    Select the correct specialist agent.

    Return only ONE word:

    sql - for database queries and SQL operations.
    etl - for data extraction, transformation and loading.

    Do not generate SQL queries or explanations.

    User request: {message}
    """

    response = llm.invoke(prompt)

    route_response = response.content.strip().lower()

    if "sql" in route_response:
        state.route_response = "sql"
    elif "etl" in route_response:
        state.route_response = "etl"
    else:
        raise ValueError(f"Invalid router response: {route_response}")

    return state

def etl_node(state:DataAgentSchema):

    message = state.messages[-1].content

    response = etl_analyst.invoke(
             {"messages":[HumanMessage(content=f"""
            {message}
    """)]}
        ) 
    state.messages = state.messages + [response]

    return state

def sql_node(state:DataAgentSchema):

    message = state.messages[-1].content

    input_schema = {
        "messages": [],
        "user_question": f"{message}",
        "curated_ques": "",
        "prompt_query_context": "",
        "generated_sql_query": "",
        "is_safe": "No",
        "comments": "",
        "sql_query_execution_result": "",
        "final_answer": ""
    }

    response = sql_analyst.invoke(input_schema)

    state.messages = state.messages + [response]

    return state

data_agent_graph = StateGraph(DataAgentSchema)

data_agent_graph.add_node("router_node", router_node)
data_agent_graph.add_node("etl_node", etl_node)
data_agent_graph.add_node("sql_node", sql_node)

data_agent_graph.add_edge(START, "router_node")

def route_edge(state: DataAgentSchema) -> str:
    if state.route_response == "sql":
        return "sql_node"
    elif state.route_response == "etl":
        return "etl_node"
    else:
        raise ValueError(f"Invalid route response: {state.route_response}")


data_agent_graph.add_conditional_edges("router_node", route_edge,
                                      {
                                          "sql_node": "sql_node",
                                          "etl_node": "etl_node"
                                      })

data_agent = data_agent_graph.compile()

# Optional|
graph = data_agent.get_graph()

graph_png = graph.draw_mermaid_png()

with open("data_agent_graph.png", "wb") as f:
    f.write(graph_png)




if __name__ == "__main__":

    response = data_agent.invoke(
        {
            "messages": [
                HumanMessage(
                    content="""
                    I want to extract the data from the API endpoint
                    'https://pokeapi.co/api/v2/pokemon'
                    and save it to data/extract folder in CSV format.
                    """
                )
            ],
            "route_response": ""
        }
    )

    print(response)

