"""Chroma-backed semantic search scaffold.

This module provides helper functions to create a Chroma collection from a list
of documents and to run semantic queries against it. The module is written as a
scaffold: it will raise a clear error if `chromadb` is not installed, and it
accepts an `embed_fn` callable so you can plug your preferred embedding method
(for example, OpenAI embeddings or a local sentence-transformers function).

Usage outline:

1. Provide an `embed_fn(text: str) -> List[float]` that returns a vector for a text.
2. Call `create_collection_from_texts(...)` to build and persist the collection.
3. Call `semantic_search(...)` with the same `embed_fn` to run queries.

This keeps the repository free of hard runtime dependencies while showing the
exact steps needed to integrate ChromaDB for the assignment.
"""
from typing import Callable, List, Dict, Optional, Any


def _chromadb_import_check():
    try:
        import chromadb  # type: ignore
        from chromadb.config import Settings  # type: ignore
        return chromadb, Settings
    except Exception as e:
        raise ImportError(
            "ChromaDB is not installed. To enable Chroma-backed semantic search, "
            "install chromadb (pip install chromadb) and ensure the optional "
            "database backends are available. See README for full instructions."
        ) from e


def create_collection_from_texts(
    texts: List[str],
    ids: Optional[List[str]] = None,
    metadatas: Optional[List[Dict[str, Any]]] = None,
    embed_fn: Optional[Callable[[str], List[float]]] = None,
    persist_directory: str = "./05_src/assignment_chat/chroma_persist",
    collection_name: str = "default",
):
    """Create and persist a Chroma collection from `texts`.

    - `embed_fn` must be provided. It receives a string and returns a vector (list of floats).
    - `ids` defaults to simple string indices if not provided.
    - On success, returns the collection object.
    """
    chromadb, Settings = _chromadb_import_check()

    client = chromadb.Client(Settings(chroma_db_impl="duckdb+parquet", persist_directory=persist_directory))
    coll = client.get_or_create_collection(name=collection_name)

    if ids is None:
        """Chroma-backed semantic search scaffold.

        This module provides helper functions to create a Chroma collection from a list
        of documents and to run semantic queries against it. The module is written as a
        scaffold: it will raise a clear error if `chromadb` is not installed, and it
        accepts an `embed_fn` callable so you can plug your preferred embedding method
        (for example, OpenAI embeddings or a local sentence-transformers function).

        Usage outline:

        1. Provide an `embed_fn(text: str) -> List[float]` that returns a vector for a text.
        2. Call `create_collection_from_texts(...)` to build and persist the collection.
        3. Call `semantic_search(...)` with the same `embed_fn` to run queries.

        This keeps the repository free of hard runtime dependencies while showing the
        exact steps needed to integrate ChromaDB for the assignment.
        """
        from typing import Callable, List, Dict, Optional, Any


        def _chromadb_import_check():
            try:
                import chromadb  # type: ignore
                from chromadb.config import Settings  # type: ignore
                return chromadb, Settings
            except Exception as e:
                raise ImportError(
                    "ChromaDB is not installed. To enable Chroma-backed semantic search, "
                    "install chromadb (pip install chromadb) and ensure the optional "
                    "database backends are available. See README for full instructions."
                ) from e


        def create_collection_from_texts(
            texts: List[str],
            ids: Optional[List[str]] = None,
            metadatas: Optional[List[Dict[str, Any]]] = None,
            embed_fn: Optional[Callable[[str], List[float]]] = None,
            persist_directory: str = "./05_src/assignment_chat/chroma_persist",
            collection_name: str = "default",
        ):
            """Create and persist a Chroma collection from `texts`.

            - `embed_fn` must be provided. It receives a string and returns a vector (list of floats).
            - `ids` defaults to simple string indices if not provided.
            - On success, returns the collection object.
            """
            chromadb, Settings = _chromadb_import_check()

            client = chromadb.Client(Settings(chroma_db_impl="duckdb+parquet", persist_directory=persist_directory))
            coll = client.get_or_create_collection(name=collection_name)

            if ids is None:
                ids = [str(i) for i in range(len(texts))]

            if embed_fn is None:
                raise ValueError("embed_fn must be provided to create collection with embeddings")

            # Compute embeddings (batching is left to the caller for large datasets)
            embeddings = [embed_fn(t) for t in texts]

            # Chroma's add() accepts ids, documents, metadatas, embeddings
            coll.add(ids=ids, documents=texts, metadatas=metadatas or [{} for _ in texts], embeddings=embeddings)
            # Persist (some Chroma setups auto-persist; this ensures data is written)
            try:
                client.persist()
            except Exception:
                # Not all chroma client builds need explicit persist(), ignore if missing
                pass

            return coll


        def semantic_search(
            query: str,
            embed_fn: Callable[[str], List[float]],
            top_k: int = 3,
            persist_directory: str = "./05_src/assignment_chat/chroma_persist",
            collection_name: str = "default",
        ):
            """Run a semantic search using Chroma. Returns a list of documents and distances.

            Returns: list of dicts with keys: id, document, metadata, distance
            """
            chromadb, Settings = _chromadb_import_check()
            client = chromadb.Client(Settings(chroma_db_impl="duckdb+parquet", persist_directory=persist_directory))
            coll = client.get_collection(name=collection_name)

            q_emb = embed_fn(query)
            result = coll.query(query_embeddings=[q_emb], n_results=top_k, include=["documents", "metadatas", "distances", "ids"])  # type: ignore

            # result format may vary; normalize to list of dicts
            docs = []
            ids = result.get("ids", [[]])[0]
            documents = result.get("documents", [[]])[0]
            metadatas = result.get("metadatas", [[]])[0]
            distances = result.get("distances", [[]])[0]

            for i in range(len(ids)):
                docs.append({"id": ids[i], "document": documents[i], "metadata": metadatas[i], "distance": distances[i]})

            return docs


        # Fallback: if Chroma is not available you can import the old keyword-based service
        def fallback_semantic_search(query: str, top_k: int = 3):
            try:
                from .semantic_service import semantic_search as kw_search  # type: ignore
                return kw_search(query, top_k)
            except Exception:
                return []
