import os
import shutil
from fastapi import FastAPI, UploadFile, File, HTTPException
# UploadFile: Speciális osztálya a fastAPI-nak, arra tervezték, hogy 
# a hálózaton beérkező nagy fájlokat okosan kezelje
# Nem olvassa be az egészet, hanem ilyen stream-be rakja, és onnan olvas majd be

# File: Ez egy függvény a FastAPI-ból, ezzel tudjuk jelezni a pythonnak, hogy ez
# ez fájl lesz, nem csak egy szöveg
from pydantic import BaseModel
# pydantic olyan beépetett python könyvtár amelynek egyetlen feladata van az: adatok ellenőrzése és tisztítésa
# BaseModel: alapmodel, egy olyan gyári sablon, amikből saját adatstuktúrúkat tudunk csinálni
from System import SystemClass
from search import BookSearcher


app = FastAPI(title="Docling RAG API Wrapper")

class QueryModel(BaseModel): #<- (...)-ben lévő dolgoktól örököl
    prompt: str # ebbe fog megérkezni a front-endtől a csomag

@app.get("/")
def hello():
    return {"status": "succes", "result": "Hello World"}

@app.post("/query")
# adatokat fugunk ezzel küldeni
def search_rag(request: QueryModel):# requesttel fogounk hivatkozni a beérkező csomagra
    try:
        print(f"--> Keresés indítása a következő prompttal: {request.prompt}")
        
        searcher = BookSearcher()
        talalatok = searcher.search(request.prompt)

        print(f"--> Keresés sikeres! Visszakapott adat típusa: {type(talalatok)}")
        return {"status": "succes", "result": talalatok}
        
    except Exception as e:
        # Ha a te kódod elhasal, elkapjuk a hibát és kiírjuk a terminálba, valamint visszaküldjük a frontendnek
        import traceback
        error_details = traceback.format_exc()
        print(f"❌ BACKEND HIBA:\n{error_details}")
        
        raise HTTPException(status_code=500, detail=f"Hiba a BookSearcher-ben: {str(e)}")


@app.post("/upload")
# most a frontend egy fájlt küld be nekünk feldolgozásra
def upload_document(file: UploadFile = File(...)): # ... ez azt jelenti, hogy a mező kötelező
    BASE_DIR = os.path.dirname(os.path.abspath(__file__)) # Megkeresi a project mappát
    # __file__ -> aktuális fájl
    # itt az aktuálisan futtó python fájlnak az abszolút útvonalást keresi adja meg
    # itt a dirname miatt csak a mappa marad meg a project lesz az utolsó, a backend.py már nem lesz ott
    # például: C:\Users\local_user\...\konyvajanlo\project.
    DATA_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "data")) # Felugrik a konyvajanlo/data mappára
    # itt a .. miatt kiugrik a project mappából, és a konyvajalo mappaban lesz
    # onnan tudja, hogy a konyvajaloba kell menni, hogy a BASE_DIR-t neki megadtuk
    # a data miatt, ha meglátja akkor belép oda
    # maid itt is az abspath()-al egybefűzzük őket
    file_path = os.path.join(DATA_DIR, file.filename) # Összerakja a teljes, fix útvonalat
    # azért alkalamzzuk ezt a os.path.join mert okosan összefűzi őket
    # file.filename ez pedig szóról szóra vissza adja, tehát az elérési út /data/...pdf lesz

    with open(file_path, "wb") as buffer: 
        # megnyitjuk a fájlunkat wb-ként, mivel a pdf-eket, meg az ilyen
        # fájlokat binárisan tárolja majd, ezért így kell el rakni
        shutil.copyfileobj(file.file, buffer)
        # át másoljuk az streamen abból a fájlból amit mi megadtunk a a bufferbe
        """
        Mi történik itt? 
        A shutil elkezdi a hálózatról érkező bájtokat darabonként átlapátolni a fizikai fájlba. 
        Amikor ez a sor lefut, a PDF már ott csücsül a merevlemezeden.
        """
    print("El kezdtem ezen dolgozni")
    system = SystemClass()

    system.work(file_path)
    print("töröltem amit kell")

    os.remove(file_path)
    print("vissza adtam amit kell")
    return {"status": "success", "detail": "Feldolgozva!"}

if __name__ == "__main__":
    import uvicorn
    # azért kell, hogy elindítsa a szervert, a portokon
    uvicorn.run(app, host="127.0.0.1", port=8000)
