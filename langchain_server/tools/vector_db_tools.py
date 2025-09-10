from langchain_core.tools import tool
import os
import chromadb
from chromadb.utils import embedding_functions
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any

# This module will no longer initialize its own ChromaDB client or load .env for path.
# It will expect client and ef to be passed to its tool functions.

class QueryVectorDBToolInput(BaseModel):
    query_text: str = Field(description="The text to search for.")
    collection_name: str = Field(description="The name of the ChromaDB collection to query.")
    num_results: int = Field(default=3, description="The number of results to return.")
    query_filter: Optional[Dict[str, Any]] = Field(default=None, description="A dictionary for metadata filtering.")


@tool(args_schema=QueryVectorDBToolInput)
def query_vector_db_tool(
    client: chromadb.ClientAPI,  # Correct type hint for ChromaDB client
    ef: embedding_functions.EmbeddingFunction,
    query_text: str,
    collection_name: str,
    num_results: int = 3,
    query_filter: Optional[Dict[str, Any]] = None
) -> dict:
    """
    Queries a ChromaDB collection for relevant documents/chunks.
    Input:
        query_text (string): Text to search for.
        collection_name (string): Name of the collection.
        num_results (int, optional): Number of results (default 3).
        query_filter (dict, optional): Metadata filter.
    Output: List of results or error.
    """
    if not query_text:
        return {"error": "Query text cannot be empty."}
    if not collection_name:
        return {"error": "Collection name cannot be empty."}

    # client, ef are now passed as arguments
    if not client or not ef:
        return {"error": "ChromaDB client or embedding function was not provided to the tool."}

    try:
        # Use get_or_create_collection to ensure the collection exists before querying
        collection = client.get_or_create_collection(name=collection_name, embedding_function=ef)
        # print(f"Vector DB Tool: Ensured collection '{collection_name}' exists for querying.") # Optional: for verbose logging
    except Exception as e:
        # This exception should ideally not be for "collection not found" anymore,
        # but other issues like DB connection problems or invalid collection name format.
        print(f"Vector DB Tool: Error getting or creating collection '{collection_name}': {e}")
        return {"error": f"Error accessing or creating collection '{collection_name}': {str(e)}"}

    try:
        # If collection is None (though get_or_create_collection should create it or error out before this)
        if not collection:
             return {"error": f"Collection '{collection_name}' could not be accessed or created."}

        query_params = {
            "query_texts": [query_text],
            "n_results": num_results,
            "include": ["metadatas", "documents", "distances"] # distances are often more useful than scores from DefaultEF
        }
        if query_filter:
            query_params["where"] = query_filter
        
        results_data = collection.query(**query_params)

        # Process results: ChromaDB query returns lists for each included field, even for a single query_text
        processed_results = []
        ids = results_data.get("ids", [[]])[0]
        documents = results_data.get("documents", [[]])[0]
        metadatas = results_data.get("metadatas", [[]])[0]
        distances = results_data.get("distances", [[]])[0] # Lower distance is better

        for i in range(len(ids)):
            processed_results.append({
                "id": ids[i],
                "text": documents[i] if documents and i < len(documents) else None,
                "metadata": metadatas[i] if metadatas and i < len(metadatas) else None,
                "distance": distances[i] if distances and i < len(distances) else None, # Chroma's distance (e.g., L2)
            })
        
        return {"results": processed_results}

    except Exception as e:
        tb_str = traceback.format_exc()
        error_detail = f"Vector DB Tool: Error querying collection '{collection_name}': {type(e).__name__} - {e}\nTraceback:\n{tb_str}"
        print(error_detail)
        return {"error": f"Error during ChromaDB query: {str(e)}"}

vector_db_tools_list = [
    query_vector_db_tool,
]

# Need to import traceback for the detailed error message
import traceback


import traceback

class AddTextToVectorDBToolInput(BaseModel):
    text_content: str = Field(description="The text content to add.")
    collection_name: str = Field(description="The name of the ChromaDB collection.")
    document_id: str = Field(description="A unique ID for this document within the collection.")
    metadata: Optional[Dict[str, Any]] = Field(default=None, description="Metadata to associate with the text content.")

@tool(args_schema=AddTextToVectorDBToolInput)
def add_text_to_vector_db_tool(
    client: chromadb.ClientAPI,  # Correct type hint for ChromaDB client
    ef: embedding_functions.EmbeddingFunction,
    text_content: str,
    collection_name: str,
    document_id: str,  # e.g., URL or a unique ID for the content
    metadata: Optional[Dict[str, Any]] = None
) -> dict:
    """
    Adds text content to a ChromaDB collection. Creates collection if needed.
    Input:
        text_content (string): Content to add.
        collection_name (string): Collection name.
        document_id (string): Unique ID for the document.
        metadata (dict, optional): Associated metadata.
    Output: Success status or error.
    """
    if not text_content:
        return {"error": "Text content cannot be empty."}
    if not collection_name:
        return {"error": "Collection name cannot be empty."}
    if not document_id:
        return {"error": "Document ID cannot be empty."}

    # client, ef are now passed as arguments
    if not client or not ef:
        return {"error": "ChromaDB client or embedding function was not provided to the tool."}

    try:
        collection = client.get_or_create_collection(name=collection_name, embedding_function=ef)
    except Exception as e:
        print(f"Vector DB Tool: Error getting or creating collection '{collection_name}' for add: {e}")
        return {"error": f"Error accessing or creating collection '{collection_name}' for add: {str(e)}"}

    try:
        current_metadata = metadata or {}
        # Ensure source is in metadata if not provided, using document_id as a fallback
        if "source" not in current_metadata:
            current_metadata["source"] = document_id
        
        collection.add(
            documents=[text_content],
            metadatas=[current_metadata],
            ids=[document_id]
        )
        # print(f"Vector DB Tool: Added document '{document_id}' to collection '{collection_name}'.") # Verbose
        return {"status": "success", "document_id": document_id, "collection_name": collection_name}
    except Exception as e:
        tb_str = traceback.format_exc()
        error_detail = f"Vector DB Tool: Error adding document '{document_id}' to collection '{collection_name}': {type(e).__name__} - {e}\nTraceback:\n{tb_str}"
        print(error_detail)
        return {"error": f"Error adding document to ChromaDB: {str(e)}. Traceback: {tb_str}"}

# Add the new tool to the list if it's intended to be generally available
# For now, data_retrieval_agent will call it directly if needed.
# If it were to be planned by routing_agent, it should be in a shared list.
# Let's add it to this module's list for now.
vector_db_tools_list.append(add_text_to_vector_db_tool)