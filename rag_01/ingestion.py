from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_qdrant import QdrantVectorStore

# STEP 0: DECLARE VARIABLES
load_dotenv()
PDF_FILE_PATH = "ansible_data.pdf"
CHUNK_SIZE = 800
EMBEDDING_MODEL = "text-embedding-3-small"
QDRANT_URL = "http://localhost:6333"
QDRANT_COLLECTION = "devops_data"

# STEP 1: LOAD THE PDF DOCUMENT AS TEXT
loader = PyPDFLoader(
    file_path=PDF_FILE_PATH
)
pdf_text_data = loader.load()
print("PDF LOADED INTO TEXT SUCCESSFULLY")

# STEP 2: CHUNKING STRATEGY
text_splitter = RecursiveCharacterTextSplitter(chunk_size=CHUNK_SIZE)
chunks = text_splitter.split_documents(pdf_text_data)
print("CHUNKING COMPLETED")

# STEP 3: EMBEDDING MODEL DECLARATION
embeddings = OpenAIEmbeddings(
    model=EMBEDDING_MODEL
)
print("EMBEDDING MODEL LOADED")

# STEP 4: SAVE CHUNKS TO VECTOR DATABASE
qdrant = QdrantVectorStore.from_documents(
    chunks,
    embeddings,
    url=QDRANT_URL,
    prefer_grpc=False,
    collection_name=QDRANT_COLLECTION
)
print("CHUNKS SAVED TO VECTOR DATABASE")