
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_groq import ChatGroq
from dotenv import load_dotenv

load_dotenv()

llm = ChatGroq( model="qwen/qwen3.8-27b",temperature=0,reasoning_effort="none")


embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")


vector_store = Chroma(collection_name="maintenance_docs",embedding_function=embeddings,persist_directory="./chroma_db")

collection_metadata = vector_store._collection.metadata or {}
distance_metric = collection_metadata.get("hnsw:space", "l2")

print("Maintenance RAG Assistant Started!")
print("Type 'exit' to quit.")

while True:
    query = input("\nAsk your maintenance question: ").strip()

    if query.lower() == "exit":
        print("Goodbye!")
        break

    if not query:
        print("Please enter a question.")
        continue

    results = vector_store.similarity_search_with_score(query, k=1)

    if not results:
        print("No documents found. Run your indexing script first.")
        continue

    doc, distance = results[0]
    context = doc.page_content

    prompt = f"""
You are an industrial maintenance assistant.

Answer the user's question using ONLY the provided context.
Do not add facts that are not in the context.
If the context answers only part of the question, give that part
and state what is not covered.
If it has nothing relevant, say:
"I don't have enough information in the maintenance documents to answer this question."

CONTEXT:
{context}

USER QUESTION:
{query}

ANSWER:
"""

    response = llm.invoke(prompt)

    print("\n" + "-" * 60)
    print("Final Answer :",response.content)
    print("-" * 60)
    print(f"Distance: {distance:.4f}")
    print(f"Source: {doc.metadata.get('source', 'Unknown')}")
    print("Retrieved Chunk:")
    print(doc.page_content)
    print("-" * 60)