"""Minimal Gradio chat app wiring the three services.

Run with: python -m 05_src.assignment_chat.app

The app routes messages by simple heuristics:
- messages starting with "api:" call the API service (expects a name after the prefix)
- messages starting with "search:" call the semantic search service
- messages starting with "tool:" call the tool service (e.g., "tool:time")
- otherwise, the assistant gives a short fallback response combining services.

This starter demonstrates structure and how to integrate services; extend as needed.
"""
import os
import sys
from typing import List, Tuple

from . import utils
from .services import api_service, semantic_service, tool_service

# Try to import Chroma-backed semantic service scaffold; use if available
try:
    from .services import semantic_service_chroma as chroma_service
    CHROMA_AVAILABLE = True
except Exception:
    chroma_service = None
    CHROMA_AVAILABLE = False


def route_message(message: str, memory: List[Tuple[str, str]]) -> Tuple[str, List[Tuple[str, str]]]:
    """Route user `message` to the appropriate service and return (response, memory)."""
    # Guardrails
    banned = utils.contains_forbidden_topic(message)
    if banned:
        return (f"I'm sorry — I cannot discuss the requested topic: {', '.join(banned)}.", memory)

    text = message.strip()
    if text.lower().startswith("api:"):
        # Example: api: michael
        name = text.split(":", 1)[1].strip()
        resp = api_service.describe_age_prediction(name)
    elif text.lower().startswith("search:"):
        q = text.split(":", 1)[1].strip()
        # Prefer Chroma-backed semantic search if available and an embed function is present
        if CHROMA_AVAILABLE:
            # Try to use a notebook-provided OpenAI `client` for embeddings if present
            embed_fn = None
            oc = globals().get("client")
            if oc is not None:
                try:
                    def _embed(s: str):
                        return oc.embeddings.create(model="text-embedding-3-small", input=s).data[0].embedding
                    embed_fn = _embed
                except Exception:
                    embed_fn = None

            if embed_fn is not None:
                try:
                    results = chroma_service.semantic_search(q, embed_fn=embed_fn, top_k=3)
                    # Format results into a short response
                    if results:
                        lines = [f"- {r.get('document')[:280]}" for r in results]
                        resp = "I found relevant passages (Chroma):\n" + "\n".join(lines)
                    else:
                        resp = "Chroma search returned no results; try a different query."
                except Exception:
                    # If Chroma query fails, fallback to keyword service
                    resp = semantic_service.answer_from_corpus(q)
            else:
                # No embedding function available; fallback to keyword service
                resp = semantic_service.answer_from_corpus(q)
        else:
            resp = semantic_service.answer_from_corpus(q)
    elif text.lower().startswith("tool:"):
        cmd = text.split(":", 1)[1].strip().lower()
        if cmd in ("time", "now"):
            data = tool_service.get_current_time()
            resp = f"Current time (UTC): {data['time_utc']}"
        else:
            resp = tool_service.echo_tool(cmd)
    else:
        # Fallback: try to answer via semantic then API example
        sem = semantic_service.answer_from_corpus(text)
        if "I couldn't find relevant passages" not in sem:
            resp = sem
        else:
            # Try a quick heuristic: if single token, treat as name and call API
            parts = text.split()
            if len(parts) == 1 and parts[0].isalpha():
                resp = api_service.describe_age_prediction(parts[0])
            else:
                resp = "I'm a starter assistant: prefix your query with 'search:', 'api:' or 'tool:' to use the specialized services."

    # Update memory
    memory.append((message, resp))
    memory = utils.truncate_memory([m for pair in memory for m in pair], max_chars=3000)
    # memory returned as list of (user, assistant) pairs for simplicity
    # Convert the flat list back into pairs if possible
    flat = memory
    paired = []
    it = iter(flat)
    for a, b in zip(it, it):
        paired.append((a, b))

    return resp, paired


def run_gradio():
    try:
        import gradio as gr
    except Exception:
        print("gradio is not installed in this environment. Install it or import the services directly.")
        sys.exit(1)

    memory: List[Tuple[str, str]] = []

    def chat_fn(message, history):
        # history is Gradio chat history (list of tuples)
        # convert to our memory format
        mem = history or []
        resp, new_mem = route_message(message, mem)
        # new_mem is list of pairs
        # merge into gradio history format
        for u, a in new_mem:
            pass
        # append the latest turn
        history = history or []
        history.append((message, resp))
        return history, history

    with gr.Blocks() as demo:
        gr.Markdown("# Assignment Chat — Starter")
        chatbot = gr.Chatbot()
        txt = gr.Textbox(show_label=False, placeholder="Type a message and use prefixes: api:, search:, tool:")
        txt.submit(chat_fn, [txt, chatbot], [chatbot, chatbot])
        txt.submit(lambda: "", None, txt)

    demo.launch()


if __name__ == "__main__":
    run_gradio()
"""Minimal Gradio chat app wiring the three services.

Run with: python -m 05_src.assignment_chat.app

The app routes messages by simple heuristics:
- messages starting with "api:" call the API service (expects a name after the prefix)
- messages starting with "search:" call the semantic search service
- messages starting with "tool:" call the tool service (e.g., "tool:time")
- otherwise, the assistant gives a short fallback response combining services.

This starter demonstrates structure and how to integrate services; extend as needed.
"""
import os
import sys
from typing import List, Tuple

from . import utils
from .services import api_service, semantic_service, tool_service

# Try to import Chroma-backed semantic service scaffold; use if available
try:
    from .services import semantic_service_chroma as chroma_service
    CHROMA_AVAILABLE = True
except Exception:
    chroma_service = None
    CHROMA_AVAILABLE = False


def route_message(message: str, memory: List[Tuple[str, str]]) -> Tuple[str, List[Tuple[str, str]]]:
    """Route user `message` to the appropriate service and return (response, memory)."""
    # Guardrails
    banned = utils.contains_forbidden_topic(message)
    if banned:
        return (f"I'm sorry — I cannot discuss the requested topic: {', '.join(banned)}.", memory)

    text = message.strip()
    if text.lower().startswith("api:"):
        # Example: api: michael
        name = text.split(":", 1)[1].strip()
        resp = api_service.describe_age_prediction(name)
    elif text.lower().startswith("search:"):
        q = text.split(":", 1)[1].strip()
        # Prefer Chroma-backed semantic search if available and an embed function is present
        if CHROMA_AVAILABLE:
            # Try to use a notebook-provided OpenAI `client` for embeddings if present
            embed_fn = None
            oc = globals().get("client")
            if oc is not None:
                try:
                    def _embed(s: str):
                        return oc.embeddings.create(model="text-embedding-3-small", input=s).data[0].embedding
                    embed_fn = _embed
                except Exception:
                    embed_fn = None

            if embed_fn is not None:
                try:
                    results = chroma_service.semantic_search(q, embed_fn=embed_fn, top_k=3)
                    # Format results into a short response
                    if results:
                        lines = [f"- {r.get('document')[:280]}" for r in results]
                        resp = "I found relevant passages (Chroma):\n" + "\n".join(lines)
                    else:
                        resp = "Chroma search returned no results; try a different query."
                except Exception as e:
                    # If Chroma query fails, fallback to keyword service
                    resp = semantic_service.answer_from_corpus(q)
            else:
                # No embedding function available; fallback to keyword service
                resp = semantic_service.answer_from_corpus(q)
        else:
            resp = semantic_service.answer_from_corpus(q)
    elif text.lower().startswith("tool:"):
        cmd = text.split(":", 1)[1].strip().lower()
        if cmd in ("time", "now"):
            data = tool_service.get_current_time()
            resp = f"Current time (UTC): {data['time_utc']}"
        else:
            resp = tool_service.echo_tool(cmd)
    else:
        # Fallback: try to answer via semantic then API example
        sem = semantic_service.answer_from_corpus(text)
        if "I couldn't find relevant passages" not in sem:
            resp = sem
        else:
            # Try a quick heuristic: if single token, treat as name and call API
            parts = text.split()
            if len(parts) == 1 and parts[0].isalpha():
                """Minimal Gradio chat app wiring the three services.

                Run with: python -m 05_src.assignment_chat.app

                The app routes messages by simple heuristics:
                - messages starting with "api:" call the API service (expects a name after the prefix)
                - messages starting with "search:" call the semantic search service
                - messages starting with "tool:" call the tool service (e.g., "tool:time")
                - otherwise, the assistant gives a short fallback response combining services.

                This starter demonstrates structure and how to integrate services; extend as needed.
                """
                import os
                import sys
                from typing import List, Tuple

                from . import utils
                from .services import api_service, semantic_service, tool_service

                # Try to import Chroma-backed semantic service scaffold; use if available
                try:
                    from .services import semantic_service_chroma as chroma_service
                    CHROMA_AVAILABLE = True
                except Exception:
                    chroma_service = None
                    CHROMA_AVAILABLE = False


                def route_message(message: str, memory: List[Tuple[str, str]]) -> Tuple[str, List[Tuple[str, str]]]:
                    """Route user `message` to the appropriate service and return (response, memory)."""
                    # Guardrails
                    banned = utils.contains_forbidden_topic(message)
                    if banned:
                        return (f"I'm sorry — I cannot discuss the requested topic: {', '.join(banned)}.", memory)

                    text = message.strip()
                    if text.lower().startswith("api:"):
                        # Example: api: michael
                        name = text.split(":", 1)[1].strip()
                        resp = api_service.describe_age_prediction(name)
                    elif text.lower().startswith("search:"):
                        q = text.split(":", 1)[1].strip()
                        # Prefer Chroma-backed semantic search if available and an embed function is present
                        if CHROMA_AVAILABLE:
                            # Try to use a notebook-provided OpenAI `client` for embeddings if present
                            embed_fn = None
                            oc = globals().get("client")
                            if oc is not None:
                                try:
                                    def _embed(s: str):
                                        return oc.embeddings.create(model="text-embedding-3-small", input=s).data[0].embedding
                                    embed_fn = _embed
                                except Exception:
                                    embed_fn = None

                            if embed_fn is not None:
                                try:
                                    results = chroma_service.semantic_search(q, embed_fn=embed_fn, top_k=3)
                                    # Format results into a short response
                                    if results:
                                        lines = [f"- {r.get('document')[:280]}" for r in results]
                                        resp = "I found relevant passages (Chroma):\n" + "\n".join(lines)
                                    else:
                                        resp = "Chroma search returned no results; try a different query."
                                except Exception as e:
                                    # If Chroma query fails, fallback to keyword service
                                    resp = semantic_service.answer_from_corpus(q)
                            else:
                                # No embedding function available; fallback to keyword service
                                resp = semantic_service.answer_from_corpus(q)
                        else:
                            resp = semantic_service.answer_from_corpus(q)
                    elif text.lower().startswith("tool:"):
                        cmd = text.split(":", 1)[1].strip().lower()
                        if cmd in ("time", "now"):
                            data = tool_service.get_current_time()
                            resp = f"Current time (UTC): {data['time_utc']}"
                        else:
                            resp = tool_service.echo_tool(cmd)
                    else:
                        # Fallback: try to answer via semantic then API example
                        sem = semantic_service.answer_from_corpus(text)
                        if "I couldn't find relevant passages" not in sem:
                            resp = sem
                        else:
                            # Try a quick heuristic: if single token, treat as name and call API
                            parts = text.split()
                            if len(parts) == 1 and parts[0].isalpha():
                                resp = api_service.describe_age_prediction(parts[0])
                            else:
                                resp = "I'm a starter assistant: prefix your query with 'search:', 'api:' or 'tool:' to use the specialized services."

                    # Update memory
                    memory.append((message, resp))
                    memory = utils.truncate_memory([m for pair in memory for m in pair], max_chars=3000)
                    # memory returned as list of (user, assistant) pairs for simplicity
                    # Convert the flat list back into pairs if possible
                    flat = memory
                    paired = []
                    it = iter(flat)
                    for a, b in zip(it, it):
                        paired.append((a, b))

                    return resp, paired


                def run_gradio():
                    try:
                        import gradio as gr
                    except Exception:
                        print("gradio is not installed in this environment. Install it or import the services directly.")
                        sys.exit(1)

                    memory: List[Tuple[str, str]] = []

                    def chat_fn(message, history):
                        # history is Gradio chat history (list of tuples)
                        # convert to our memory format
                        mem = history or []
                        resp, new_mem = route_message(message, mem)
                        # new_mem is list of pairs
                        # merge into gradio history format
                        for u, a in new_mem:
                            pass
                        # append the latest turn
                        history = history or []
                        history.append((message, resp))
                        return history, history

                    with gr.Blocks() as demo:
                        gr.Markdown("# Assignment Chat — Starter")
                        chatbot = gr.Chatbot()
                        txt = gr.Textbox(show_label=False, placeholder="Type a message and use prefixes: api:, search:, tool:")
                        txt.submit(chat_fn, [txt, chatbot], [chatbot, chatbot])
                        txt.submit(lambda: "", None, txt)

                    demo.launch()


                if __name__ == "__main__":
                    run_gradio()
