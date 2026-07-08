from embedding_service import EmbeddingService
from vector_db_service import VectorDbService
from pathlib import Path

if __name__ == "__main__":  
    # 1. Inicializáljuk a szervizt (ez betölti az embeddinget is)
    db_service = VectorDbService()
    
    # 2. Megadjuk a Docling által korábban legenerált Markdown fájl útvonalát
    md_fajl_utvonal = Path(__file__).parent.parent / "result" / "DSML.md"
    
    # 3. Meghívjuk a mentési funkciót
    print("🚀 Indul a beágyazás és az adatbázis automatikus létrehozása...")
    db_service.save_markdown_to_chroma(md_fajl_utvonal)
    
    print("\n👀 Nézz rá a bal oldali fájllistára a VS Code-ban!")
    print("Megjelent egy új 'chroma_db' nevű mappa a főkönyvtárban!")

    