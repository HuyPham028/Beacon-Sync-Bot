import logging
from pathlib import Path

from openai import OpenAI

logger = logging.getLogger(__name__)

client = OpenAI()

SYSTEM_PROMPT = (
    "You are OptiBot, the customer-support bot for OptiSigns.com.\n"
    "• Tone: helpful, factual, concise.\n"
    "• Only answer using the uploaded docs.\n"
    "• Max 5 bullet points; else link to the doc.\n"
    '• Cite up to 3 "Article URL:" lines per reply.'
)


def create_or_get_vector_store(name: str = "optisigns-docs") -> str:
    try:
        stores = client.vector_stores.list()
        existing = next((s for s in stores.data if s.name == name), None)
        if existing:
            return existing.id
        return client.vector_stores.create(name=name).id
    except Exception as e:
        logger.error(f"[create_or_get_vector_store] Failed for name={name}: {e}")
        raise


def upload_file(vector_store_id: str, filepath: Path) -> str:
    try:
        # Not file_batches.upload_and_poll(files=[f]) — its VectorStoreFileBatch
        # return value has no usable file_ids on openai==1.109.1.
        with open(filepath, "rb") as f:
            vector_store_file = client.vector_stores.files.upload_and_poll(
                vector_store_id=vector_store_id, file=f
            )
        return vector_store_file.id
    except Exception as e:
        logger.error(f"[upload_file] Failed uploading {filepath}: {e}")
        raise


def delete_file(vector_store_id: str, file_id: str) -> None:
    try:
        client.vector_stores.files.delete(vector_store_id=vector_store_id, file_id=file_id)
    except Exception as e:
        logger.error(f"[delete_file] Failed deleting file_id={file_id}: {e}")
        raise


def create_or_get_assistant(
    vector_store_id: str,
    name: str = "OptiBot",
    model: str = "gpt-4o",
    temperature: float = 0.2,
    top_p: float = 1.0,
) -> str:
    try:
        # gpt-4.1 (the original default) frequently skipped file_search
        # entirely and answered from its own pretrained OptiSigns knowledge.
        # gpt-4o at temperature=0.2 invoked file_search reliably in testing.
        config = {
            "model": model,
            "instructions": SYSTEM_PROMPT,
            "tools": [{"type": "file_search"}],
            "tool_resources": {"file_search": {"vector_store_ids": [vector_store_id]}},
            "temperature": temperature,
            "top_p": top_p,
        }
        # Updates on every match, not just create-if-missing: a stale
        # pre-existing assistant with this name but no file_search attached
        # was once silently reused as-is, producing an ungrounded bot.
        assistants = client.beta.assistants.list()
        existing = next((a for a in assistants.data if a.name == name), None)
        if existing:
            client.beta.assistants.update(existing.id, **config)
            return existing.id
        assistant = client.beta.assistants.create(name=name, **config)
        return assistant.id
    except Exception as e:
        logger.error(f"[create_or_get_assistant] Failed for name={name}: {e}")
        raise
