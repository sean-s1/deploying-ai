# assignment_chat (starter)

This folder contains starter code for a small conversational AI system with three services:

- API-backed service (`api_service.py`): demonstrates calling a public API and transforming its output.
- Semantic query service (`semantic_service.py`): a minimal keyword-based semantic search over a small in-memory dataset (placeholder for ChromaDB).
- Function-calling tool service (`tool_service.py`): simple callable tools (e.g., `get_time`) that can be invoked by the assistant.

The main app is `app.py` which exposes a Gradio chat interface that:

- Maintains short-term in-memory conversation memory.
- Applies guardrails to block forbidden topics and prevent system prompt leakage.
- Routes user messages to the appropriate service based on simple heuristics (prefixes or keywords).

Notes & next steps
- This is starter code meant to be extended. For the graded assignment you should:
  - Replace the semantic search with a ChromaDB-backed vector store when ready.
  - Swap the simple API example for any public API you choose (respect rate limits).
  - Improve the routing/intent classification (use an LLM or a small classifier).

How to run (if Gradio is installed):

1. From the repo root run:

```bash
python -m 05_src.assignment_chat.app
```

2. Open the local Gradio link printed in the terminal.

If `gradio` is not installed in your environment, you can still import the services
and call them from other scripts or from the notebook to integrate them into the
existing project.

ChromaDB integration (optional, scaffold provided)
-------------------------------------------------

This repository includes a Chroma scaffold at `05_src/assignment_chat/services/semantic_service_chroma.py`.
It shows how to:

1. Provide an `embed_fn(text: str) -> List[float]` (for example, using OpenAI embeddings).
2. Create a persisted Chroma collection from a list of documents: call `create_collection_from_texts(texts, embed_fn=your_embed_fn, persist_directory="./05_src/assignment_chat/chroma_persist")`.
3. Query the collection with `semantic_search(query, embed_fn=your_embed_fn, persist_directory=...)`.

Notes:
- The code is a scaffold and will raise a helpful ImportError if `chromadb` is not installed.
- To install Chroma locally (optional) run:

```bash
pip install chromadb
```

- Example embedding function using OpenAI (outline):

```python
from openai import OpenAI
client = OpenAI(api_key="YOUR_KEY")

def openai_embed(text: str):
  # adapt to the OpenAI client you have; example uses the `embeddings.create` shape
  resp = client.embeddings.create(model="text-embedding-3-small", input=text)
  return resp.data[0].embedding
```

- After defining `openai_embed`, you can build the collection:

```python
from assignment_chat.services.semantic_service_chroma import create_collection_from_texts
texts = ["doc1 text...", "doc2 text..."]
create_collection_from_texts(texts, embed_fn=openai_embed)
```

- Querying:

```python
from assignment_chat.services.semantic_service_chroma import semantic_search
results = semantic_search("your question here", embed_fn=openai_embed)
```

If you prefer not to install Chroma, the original keyword-based `semantic_service.py` in this package
remains available as a functional fallback for development and testing.
