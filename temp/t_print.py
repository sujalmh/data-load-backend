import sqlite3
import pandas as pd
import io
import json
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from langchain_google_genai import GoogleGenerativeAI
from langchain_core.messages import AIMessage
from pydantic import BaseModel
from pydantic import BaseModel, Field
from typing import List, Union, Literal, Optional

# --- PYDANTIC MODELS FOR STRUCTURED RESPONSE ---

class ColumnSchema(BaseModel):
    """Defines the schema for a single column in a structured table."""
    name: str
    type: str
    primary: Optional[bool] = False

class TableDetails(BaseModel):
    """Holds all the details for a single table extracted from a structured file."""
    tableName: str
    schema_details: "ColumnSchema"
    rowsInserted: int
    sqlCommands: List[str]

class StructuredIngestionDetails(BaseModel):
    """Details for a successfully ingested structured file, supporting multiple tables."""
    type: Literal["structured"]
    tables: List[TableDetails]

class SemiStructuredIngestionDetails(BaseModel):
    """Details for a successfully ingested semi-structured file."""
    type: Literal["semi-structured"]
    structuredData: dict
    unstructuredData: dict

class UnstructuredIngestionDetails(BaseModel):
    """Details for a successfully ingested unstructured file."""
    type: Literal["unstructured"]
    collection: str
    chunksCreated: int
    embeddingsGenerated: int
    chunkingMethod: str
    embeddingModel: str

# A union of all possible ingestion detail types
IngestionDetails = Union[StructuredIngestionDetails, SemiStructuredIngestionDetails, UnstructuredIngestionDetails]

class FileIngestionResult(BaseModel):
    """Represents the result of processing a single file."""
    fileName: str
    fileSize: int
    status: Literal["success", "failed"]
    ingestionDetails: Optional[IngestionDetails] = None
    error: Optional[str] = None

# --- CONFIGURATION ---
# In a real application, you would initialize your actual LLM here.
# For example:
from dotenv import load_dotenv
import os
load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")
llm = GoogleGenerativeAI(model="gemini-2.0-flash", google_api_key=api_key)

DB_PATH = "sql.db" # Use in-memory SQLite database for this example

# --- DATABASE HELPER FUNCTIONS ---

def get_db_connection():
    """Establishes a connection to the SQLite database."""
    return sqlite3.connect(DB_PATH)

connection = get_db_connection()

def get_table_schema(conn, table_name):
    """Retrieves the schema for a single table."""
    cursor = conn.cursor()
    schema_info = f"Table: {table_name}\n"
    cursor.execute(f"PRAGMA table_info({table_name});")
    columns = cursor.fetchall()
    for col in columns:
        schema_info += f"  - {col[1]} ({col[2]})\n"
    return schema_info

def get_table_schema_json(conn, table_name):
    """Retrieves the schema for a single table."""
    cursor = conn.cursor()
    cursor.execute(f"PRAGMA table_info({table_name});")
    columns = cursor.fetchall()
    column_schemas = []
    for col in columns:
        column_schemas.append({
            col[1]: col[2],
        })
    return {
        "tableName": table_name,
        "schema_details": column_schemas
    }

print(get_table_schema_json(connection, "industry_weight_data"))