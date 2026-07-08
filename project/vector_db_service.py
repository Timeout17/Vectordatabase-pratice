from pathlib import Path
from langchain_chroma import Chroma
from langchain_text_splitters import MarkdownHeaderTextSplitter
from embedding_service import EmbeddingService

class VectorDbService():
    
    def __init__(self):
        self.db_path = str(Path(__file__).parent.parent / "chroma_db") # amit mi kívűl létrehoztunk
        
        embedding_manager = EmbeddingService()
        self.embedding_function = embedding_manager.get_embedding_function()


    def save_markdown_to_chroma(self, markdown_path: Path):
        with open(markdown_path, "r", encoding="utf-8") as file:
            text = file.read()

        splitter = MarkdownHeaderTextSplitter(headers_to_split_on=[ # ez fogja nekünk #.. mentén darabolni
            ("#", "Header 1"), ("##", "Header 2"), ("###", "Header 3")
        ])

        chunks = splitter.split_text(text)

        db = Chroma.from_documents(
            documents=chunks,
            embedding=self.embedding_function,
            persist_directory=self.db_path
        )

    