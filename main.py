
from langchain_core.messages import HumanMessage
from agents.data_agent import data_agent

response = data_agent.invoke(
    {
        "messages": [
            HumanMessage(
                content="""
                I want to transform the data stored in
                'data/extract/extracted_data.csv'.

                Save the transformed data in the
                'data/transform' folder in CSV format.

                Filter the data to show only Bulbasaur Pokemon.
                """
            )
        ],
        "route_response": ""
    }
)

print(response)
