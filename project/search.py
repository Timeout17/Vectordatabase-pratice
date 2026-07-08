from pathlib import Path
from langchain_chroma import Chroma
from embedding_service import EmbeddingService 

class BookSearcher:
    def __init__(self):
        db_path = str(Path(__file__).parent.parent / "chroma_db")
        
        embedding_manager = EmbeddingService()
        embedding_function = embedding_manager.get_embedding_function()
        
        self.db = Chroma(persist_directory=db_path, embedding_function=embedding_function)

    def search(self, query_text: str, top_k: int = 3):
        
        results = self.db.similarity_search(query_text, k=top_k)
        
        if not results:
            print("❌ Nem találtam semmit a könyvben erre a kifejezésre.")
            return
        
        for i, doc in enumerate(results, 1):
            print(f"--- [{i}. TALÁLAT] ---")
            
            if doc.metadata:
                print(f"📍 Helye: {doc.metadata}")
                
            print(f"📝 Szöveg:\n{doc.page_content}\n")

if __name__ == "__main__":
    searcher = BookSearcher()

    kerdes = "Statistical Learning Introduction"
    
    searcher.search(kerdes)
