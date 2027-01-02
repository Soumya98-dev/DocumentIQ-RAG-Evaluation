import glob

from app.config import KNOWLEDGE_BASE_PATH
import glob
import tiktoken

from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter


def read_knowledge_base() -> str:

    files = glob.glob(str(KNOWLEDGE_BASE_PATH / "**/*.md"), recursive=True)
    print(f"Found {len(files)} in the knowledge base")

    entire_knowledge_base = ""

    for file_path in files:
        with open(file_path, "r", encoding="utf-8") as f:
            entire_knowledge_base += f.read()
            entire_knowledge_base += "\n\n"

    # print(f"Total characters in knowledge base: {len(entire_knowledge_base)}: ,")
    # print(entire_knowledge_base)

    return entire_knowledge_base
