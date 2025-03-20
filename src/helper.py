from langchain.document_loaders import PyPDFLoader, DirectoryLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.embeddings import HuggingFaceEmbeddings

#Extracting Data from the PDF file
# What This Does:
# Loads all PDFs from the given directory (data).
#  Uses PyPDFLoader to extract text from the PDFs.
#  Returns a list of documents that can be further processed.
def load_pdf_file(data):
    loader= DirectoryLoader(data,glob="*.pdf",
                            loader_cls=PyPDFLoader)
    documents=loader.load()
    return documents

    #Splitting the Data into Text Chunks
def split_text_chunks(extracted_data):
    text_splitter=RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    text_chunks=text_splitter.split_documents(extracted_data)
    return text_chunks

    #Downloading the Embeddings from Hugging Face

def download_HF_embeddings():
    embeddings=HuggingFaceEmbeddings(model_name='sentence-transformers/all-MiniLM-L6-v2')
    return embeddings

    