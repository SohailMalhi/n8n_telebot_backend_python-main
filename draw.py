from IPython.display import Image, display
from agent.agent import app

graph = app

try:
    display(Image(graph.get_graph().draw_mermaid_png()))
except Exception:
    # This requires some extra dependencies and is optional
    pass
  
with open("graph.png", "wb") as f:
    f.write(graph.get_graph().draw_mermaid_png())
print("Saved as graph.png")