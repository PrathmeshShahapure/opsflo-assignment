from pathlib import Path
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

documents_path = Path("./documents")

list_of_docs=[]

for file_path in documents_path.glob("*txt"):
    content=file_path.read_text(encoding="utf-8")
    metadata={"source":str(file_path)}
    doc = Document(page_content=content,metadata=metadata)
    list_of_docs.append(doc)


print("Total Documents Loaded :",len(list_of_docs))

for d in list_of_docs:
    print(d.metadata)

text_splitter = RecursiveCharacterTextSplitter(chunk_size=500,chunk_overlap=100)
chunks = text_splitter.split_documents(list_of_docs)
print("Total Number of Chunks:",len(chunks))
print(chunks[0].page_content,"from ",chunks[0].metadata)

embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
vector_store = Chroma.from_documents(documents=chunks,embedding=embeddings,persist_directory="./chroma_db")
print("Vector store created successfully!")