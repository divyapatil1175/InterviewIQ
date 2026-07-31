from langchain_ollama import ChatOllama

llm = ChatOllama(model="phi3:latest", temperature=0)
prompt = "Say hello"
print("Invoking...")
res = llm.invoke(prompt)
print("Result:")
print(repr(res.content))
