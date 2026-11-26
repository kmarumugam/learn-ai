# Step 1 : Define the state structure

import json
import os
from typing import TypedDict

from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()

class GraphState(TypedDict):
    city: str
    country : str
    summary: str
    resources: list
   
#Step 2 : Create the necessary nodes

#Node 1 : Just will return a summary of the topic; Later this can be integrated with a LLM to generate a more detailed summary
def summarize_node(state):
    city = state["city"]
    summary = f"{city} is a beautiful city with a rich history and culture."
    return {
        "summary": summary
    }


def get_city_results(city):
    """Return three recommended places for one of five hard-coded cities."""
    city_places = {
        "London": ["Tower of London", "British Museum", "Buckingham Palace"],
        "Paris": ["Eiffel Tower", "Louvre Museum", "Notre-Dame Cathedral"],
        "Tokyo": ["Senso-ji Temple", "Tokyo Skytree", "Meiji Shrine"],
        "Rome": ["Colosseum", "Trevi Fountain", "Pantheon"],
        "New York": ["Central Park", "Statue of Liberty", "Metropolitan Museum of Art"],
    }
    normalized_city = city.strip().title()
    if normalized_city not in city_places:
        raise ValueError(f"No hard-coded recommendations for {city!r}.")
    return city_places[normalized_city]


#Nodes for Decision Making : Create two nodes for different levels of resources based on the level of expertise of the user. 
def local_guides_node(state):
    city = state["city"]
    result = get_city_results(city)
    return {
        "resources": result
    }

def web_guides_node(state):
    city = state["city"]
    result = search_web_results(city)
    return {
        "resources": result
    }

def search_web_results(city):
    """Search the web with Claude and return three places to visit in a city."""
    client = Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    response = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=300,
        tools=[{"type": "web_search_20250305", "name": "web_search", "max_uses": 3}],
        messages=[{
            "role": "user",
            "content": (
                f"Search the web for the best places to visit in {city}. "
                "Return exactly three place names as a JSON array of strings, with no extra text."
            ),
        }],
    )
    text = "".join(block.text for block in response.content if block.type == "text")
    places = json.loads(text)
    if not isinstance(places, list) or len(places) != 3:
        raise ValueError("Claude did not return exactly three places.")
    return places

#Decision Making Function : This function will decide which path to take based on the level of expertise of the user.
def route_by_level(state):
    country = state["country"].upper()
    if country == "USA":
        return "web"
    return "local"


#Step 3 : Build Graph of nodes
from langgraph.graph import StateGraph, END

workflow = StateGraph(GraphState)
workflow.add_node("summarize", summarize_node)
workflow.add_node("local_guides", local_guides_node)
workflow.add_node("web_guides", web_guides_node)

workflow.set_entry_point("summarize")
workflow.add_conditional_edges(
    "summarize",
    route_by_level,
    {
        "web": "web_guides",
        "local": "local_guides"
    }
)
graph = workflow.compile()

result = graph.invoke(
    {
        "city": "Dallas",
        "country": "USA"       
    }
)

print(result)

png_data = graph.get_graph().draw_mermaid_png()
with open("workflow.png", "wb") as f:
    f.write(png_data)

print("workflow.png created")