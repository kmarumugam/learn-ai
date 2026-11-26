# Step 1 : Define the state structure

from typing import TypedDict

class GraphState(TypedDict):
    topic: str
    summary: str
    resources: list
    level : str

#Step 2 : Create the necessary nodes

#Node 1 : Just will return a summary of the topic; Later this can be integrated with a LLM to generate a more detailed summary
def summarize_node(state):
    topic = state["topic"]
    summary = f"{topic} is a technology used for building AI applications."
    return {
        "summary": summary
    }


#Nodes for Decision Making : Create two nodes for different levels of resources based on the level of expertise of the user. 
def beginner_resources_node(state):
    resources = [
        "Intro Videos",
        "Beginner Blogs",
        "Easy Examples"
    ]
    return {
        "resources": resources
    }

def advanced_resources_node(state):
    resources = [
        "LangGraph Internals",
        "Complex Agent Systems",
        "Multi-Agent Workflows"
    ]
    return {
        "resources": resources
    }

#Decision Making Function : This function will decide which path to take based on the level of expertise of the user.
def route_by_level(state):  
    level = state["level"]
    if level == "beginner":
        return "beginner_path"
    elif level == "advanced":
        return "advanced_path"
    else:
        raise ValueError("Invalid level. Please choose 'beginner' or 'advanced'.")

#Step 3 : Build Graph of nodes
from langgraph.graph import StateGraph, END

workflow = StateGraph(GraphState)
workflow.add_node("summarize", summarize_node)
workflow.add_node("beginner_resources", beginner_resources_node)
workflow.add_node("advanced_resources", advanced_resources_node)

workflow.set_entry_point("summarize")
workflow.add_conditional_edges(
    "summarize",
    route_by_level,
    {
        "beginner_path": "beginner_resources",
        "advanced_path": "advanced_resources"
    }
)
graph = workflow.compile()

result = graph.invoke(
    {
        "topic": "LangGraph",
        "level": "beginner"
    }
)

print(result)

png_data = graph.get_graph().draw_mermaid_png()
with open("workflow.png", "wb") as f:
    f.write(png_data)

print("workflow.png created")