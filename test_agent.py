from agent import campus_agent

result = campus_agent("What technical events are available?")

print("Selected Source:", result["source"])
print("AI Response:", result["answer"])