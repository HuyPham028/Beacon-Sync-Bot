from dotenv import load_dotenv
load_dotenv()  # This loads the variables from .env into os.environ

from vectorstore.uploader import (
    create_or_get_vector_store,
    create_or_get_assistant,
)

# Create or reuse the vector store
vector_store_id = create_or_get_vector_store()

print("Vector Store:", vector_store_id)

# Create or reuse the assistant
assistant_id = create_or_get_assistant(vector_store_id)

print("Assistant:", assistant_id)