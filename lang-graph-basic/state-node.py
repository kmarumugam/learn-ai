# Step 1 : Define the state structure

from typing import TypedDict

class GraphState(TypedDict):
    topic: str
    summary: str
    resources: list

#Step 2 : Create the necessary nodes

#Node 1 : Just will return a summary of the topic; Later this can be integrated with a LLM to generate a more detailed summary
def summarize_node(state):
    topic = state["topic"]
    summary = f"{topic} is a technology used for building AI applications."
    return {
        "summary": summary
    }

#Node 2 : This will return the recommended resources for the topic; Later this can be integrated with a LLM to generate a more detailed list of resources
def resources_node(state):
    summary = state["summary"]
    resources = [
        "Official Documentation",
        "YouTube Tutorials",
        "GitHub Examples"
    ]
    return {
        "resources": resources
    }

#Step 3 : Build Graph of nodes
from langgraph.graph import StateGraph, END

workflow = StateGraph(GraphState)
workflow.add_node("summarize", summarize_node)
workflow.add_node("resources", resources_node)

workflow.set_entry_point("summarize")
workflow.add_edge("summarize", "resources") 
workflow.add_edge("resources", END)
graph = workflow.compile()

result = graph.invoke(
    {
        "topic": "LangGraph"
    }
)

print(result)

png_data = graph.get_graph().draw_mermaid_png()
with open("workflow.png", "wb") as f:
    f.write(png_data)

print("workflow.png created")