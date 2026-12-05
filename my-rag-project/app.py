import os
from llama_index.core import VectorStoreIndex, SimpleDirectoryReader, Settings
from llama_index.llms.google_genai import GoogleGenAI
from llama_index.embeddings.huggingface import HuggingFaceEmbedding

GEMINI_MODEL = "PUT-MODEL-NAME-FROM-AI-STUDIO-HERE"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")

if not os.environ.get("GOOGLE_API_KEY"):
    raise SystemExit('GOOGLE_API_KEY is not set. Run: $env:GOOGLE_API_KEY = "your-key"')

if not os.path.isdir(DATA_DIR) or not os.listdir(DATA_DIR):
    raise SystemExit(f"Put .txt or .pdf files in this folder first: {DATA_DIR}")

Settings.llm = GoogleGenAI(model=GEMINI_MODEL)
Settings.embed_model = HuggingFaceEmbedding(model_name="BAAI/bge-small-en-v1.5")

print("Loading documents...")
documents = SimpleDirectoryReader(DATA_DIR).load_data()
index = VectorStoreIndex.from_documents(documents)
query_engine = index.as_query_engine(similarity_top_k=3)
print(f"Ready. Loaded {len(documents)} document chunks. Type 'exit' to quit.")

while True:
    q = input("\nAsk: ")
    if q.lower() in ("exit", "quit"):
        break
    response = query_engine.query(q)
    print("\n" + str(response))
    print("\nSources:")
    for node in response.source_nodes:
        print("-", node.metadata.get("file_name"), round(node.score, 2))