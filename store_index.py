from src.helper import load_pdf_file,  split_text_chunks,  download_HF_embeddings
from pinecone import Pinecone, ServerlessSpec
from langchain_pinecone import PineconeVectorStore
from dotenv import load_dotenv
import os

load_dotenv()

PINECONE_API_KEY=os.environ.get('PINECONE_API_KEY')
os.environ["HF_API_KEY"] = HF_API_KEY

extracted_data = load_pdf_file(data='Data/')
text_chunks=split_text_chunks(extracted_data)
embeddings = download_HF_embeddings()


pc =  Pinecone(api_key=PINECONE_API_KEY)
index_name = 'mentalcarebot'

existing_indexes = pc.list_indexes()
if index_name not in pc.list_indexes():
    pc.create_index(
        name=index_name,
        dimension = 384,
        metric = "cosine",
        spec = ServerlessSpec(
            cloud = "aws",
            region = "us-east-1"
        )
    )
    print(f"Index `{index_name}` created Successfully!!")
else:
    print(f"Index `{index_name}` already Exists! Skipping Creation")


#now we will embed the text chunks and embedding into the pinecone index

docsearch = PineconeVectorStore.from_documents(
    documents=text_chunks,
    index_name=index_name,
    embedding=embeddings,

)

#This to run we add/update our database