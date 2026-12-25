from pathlib import Path
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

list_of_docs=[]
document_path=Path("./documents")

for each_file in document_path.glob("*.txt"):
    content=each_file.read_text(encoding="utf-8")
    metadata={"source":str(each_file)}
    doc=Document(page_content=content,metadata=metadata)
    list_of_docs.append(doc)

print("Total Documents Loaded :",len(list_of_docs))

for f in list_of_docs:
    print(f.metadata)


text_splitter=RecursiveCharacterTextSplitter(chunk_size=200,chunk_overlap=20)
chunks = text_splitter.split_documents(list_of_docs)
print("Total Number of Chunks:",len(chunks))
if chunks:
    print(chunks[0].page_content, "from", chunks[0].metadata)



embeddings=HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
vector_store = Chroma(collection_name="maintenance_docs",embedding_function=embeddings,persist_directory="./chroma_db")

vector_store.reset_collection()

vector_store.add_documents(chunks)

print("Total documents:", len(list_of_docs))
print("Total chunks:", len(chunks))

for i, chunk in enumerate(chunks):
    print(f"\nChunk {i + 1}")
    print("Source:", chunk.metadata["source"])
    print("Content:", chunk.page_content)

print("Vector store created successfully!")

