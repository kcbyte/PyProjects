from langchain_ollama import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate
from vector import retriever

model = OllamaLLM(model="qwen3:8b")

template = """
You are a data analytics expert in sales and ordering patterns. 

Here are some relevant reports over the past year to date: {reports}

Here is the user question to answer: {question}
"""

prompt = ChatPromptTemplate.from_template(template)
chain = prompt | model

while True:
    print("\n\n---------------------")
    question = input("Ask your question (q to quit): ")
    print("\n\n")
    if question == "q":
        break
    reports = retriever.invoke(question)
    result = chain.invoke({"reports": reports, "question": question})

    print(result)
