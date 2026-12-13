from dotenv import load_dotenv
from openai import OpenAI 
from langchain_openai import OpenAIEmbeddings
from langchain_qdrant import QdrantVectorStore

# STEP 0: DECLARE VARIABLES
load_dotenv()
client = OpenAI()
EMBEDDING_MODEL = "text-embedding-3-small"
QDRANT_URL = "http://localhost:6333"
QDRANT_COLLECTION = "devops_data"

# STEP 1: INITIALIZE THE EMBEDDING MODEL
embeddings = OpenAIEmbeddings(
    model=EMBEDDING_MODEL
)

# STEP 2: CONNECT TO THE VECTOR DATABASE
qdrant = QdrantVectorStore.from_existing_collection(
    embedding=embeddings,
    collection_name=QDRANT_COLLECTION,
    url=QDRANT_URL,
)

# STEP 3: ASK FOR CUSTOMER QUERY
human_query = input("Enter your query: ")

# STEP 4: SIMILARITY SEARCH
search_results = qdrant.similarity_search(human_query)

context = []

for chunk in search_results:
    chunk_block = f"""
    Page Content:
    {chunk.page_content}
    Page Number:
    {chunk.metadata.get("page","Not Available")}
    """
    context.append(chunk_block)

# STEP 5: SYSTEM PROMPT FOR LLM
SYSTEM_PROMPT = f"""
You are an AI RAG Assistant.
You have been provided content extracted from PDF documents.

Each section contains:
- Page Content
- Page Number

Answer the customer's query using only this provided information.
If the answer is available:
- Respond from the data that you have
- Mention the relevant page numbers from where the data came from

If the answer is not available:
- Respond to the user that the answer is not in your knowledge base

Data:
{context}
"""

# STEP 6: GENERATE THE LLM RESPONSE
response = client.responses.create(
    model="gpt-6-luna",
    instructions=SYSTEM_PROMPT,
    input=human_query
)
print(response.output_text)