import sys
import os
import requests # ez kell ahhoz, hogy post küldéseket tudjuk küldeni
from PyQt6.QtWidgets import (QApplication, QMainWindow, QPushButton, QVBoxLayout, 
                                 QWidget, QFileDialog, QLineEdit, QTextEdit, QLabel)

class ZseniRagAblak(QMainWindow): # ez az ablak a MainWindow-tól örököl
    def __init__(self):
        super().__init__() # először a MainWindonak a dolagait töltjük fel, aztán mieink
        
        # 1. Az ablak alapbeállításai (Cím és Méret)
        self.setWindowTitle("Docling + ChromaDB Kicsi Prototípus") # Az ablak legtetején lévő szöveg 
        self.setGeometry(150, 150, 500, 450) # 500 pixel széles, 450 pixel magas
        # el helyezi a képernyőt, ilyen széles és ilyen magas lesz

        # A háttérben futó FastAPI szerverünk címe és kapuja
        self.backend_url = "http://127.0.0.1:8000"
        # itt mentjuk el a backendnek a hostját


        ##################################################################
        ################ MINDENT ITT ÉPÍTÜNKK FEL ########################
        ##################################################################


        # 2. A grafikus elemek (Widgetek) létrehozása
        # --- 1. SZEKCIÓ: FÁJL FELTÖLTÉS ---
        self.feltolto_gomb = QPushButton("1. Lépés: PDF Feltöltése a RAG-be")
        self.statusz_felirat = QLabel("Állapot: Várakozás fájlra...")
        self.statusz_felirat.setStyleSheet("color: gray;") # Szürke szövegszín az elején



        # --- 2. SZEKCIÓ: KERESÉS ---
        self.kereso_cimke = QLabel("2. Lépés: Kérdezz a dokumentumból:")
        self.kereso_mezo = QLineEdit()
        self.kereso_mezo.setPlaceholderText("Írd ide a kérdésed...")
        
        self.kereso_gomb = QPushButton("Keresés indítása")

        # --- 3. SZEKCIÓ: EREDMÉNYEK ---
        self.eredmeny_cimke = QLabel("ChromaDB / BookSearcher eredménye:")
        self.eredmeny_doboz = QTextEdit()
        self.eredmeny_doboz.setReadOnly(True) # A felhasználó ne tudjon beleírni

        """
        QPushButton(...) létrehozz egy kattintható gombot a képernyőn
        QLabel(...) létrehoz egy nem katintható, és és nem editálható szöveet,
        QLineEdit(...) egysoros beviteli mező
        setPlaceholderText(...) a halványszürke háttéreltűnik amint elkezdünk gépelni
        QTextEdit(...) egy nagy több soros szövegdoboz
        amit a setReadOnly(True) letíltunk, hogy a felhasználó ne tudjon bele írni
        """

        # 3. ELRENDEZÉS (Layout) - Egymás alá pakoljuk a dolgokat, mint egy szatyorba
        fo_elrendezes = QVBoxLayout() # QVBoxLayout -> Vertical Layout (Függőleges Elrendező)
        # az addWidget() parancsokkal belepakoljuk, és ezek felültől lefelé haladnak
        fo_elrendezes.addWidget(self.feltolto_gomb)
        fo_elrendezes.addWidget(self.statusz_felirat)
        fo_elrendezes.addSpacing(15) # Kis üres térköz a két szekció között
        # addSpacing kis 15 pixeles térköz
        fo_elrendezes.addWidget(self.kereso_cimke)
        fo_elrendezes.addWidget(self.kereso_mezo)
        fo_elrendezes.addWidget(self.kereso_gomb)
        fo_elrendezes.addSpacing(15)
        fo_elrendezes.addWidget(self.eredmeny_cimke)
        fo_elrendezes.addWidget(self.eredmeny_doboz)

        # A PyQt megköveteli, hogy az elrendezést rátegyük egy üres lapra (QWidget)
        kozponti_lap = QWidget()
        kozponti_lap.setLayout(fo_elrendezes)
        self.setCentralWidget(kozponti_lap)

        # ezzel rakjuk rá az albakra azokat amiket csináltunk

        # 4. ESEMÉNYEK ÖSSZEKÖTÉSE (Gombnyomások kezelése)
        self.feltolto_gomb.clicked.connect(self.fajl_feltoltese) 
        self.kereso_gomb.clicked.connect(self.kereses_inditasa)
        self.kereso_mezo.returnPressed.connect(self.kereses_inditasa) # Enter billentyűre is keres
        # a gomboknak itt adunk értelmet


    def fajl_feltoltese(self):
        """Kinyitja a fájlválasztót és átlöki a PDF-et a backend /upload kapuján"""
        fajl_utvonal, _ = QFileDialog.getOpenFileName(self, "Válassz ki egy PDF-et", "", "PDF Fájlok (*.pdf)")
        # ez nekünk megnyitja a klasszikus windosnak a fájlkezelőjét 
        # a zárójelben lévő (*.pdf) pedig megszűri és csak a pdf-ek fognak látszódni
        # el mentjük a fájlt út vonalat, a _-ba pedig a szűrőt mentjük, de az nekünk nem kell
        if fajl_utvonal:
            fajl_neve = os.path.basename(fajl_utvonal)
            # le vágja a nagyon hosszú útvonal nevet, és csak a fájl nevet hadja meg
            
            # Frissítjük a feliratot, hogy lássa a felhasználó, dolgozunk
            self.statusz_felirat.setText(f"Állapot: '{fajl_neve}' feldolgozása... (Docling fut)")
            self.statusz_felirat.setStyleSheet("color: blue;")
            QApplication.processEvents() # Kényszerítjük a PyQt-t, hogy AZONNAL rajzolja át a szöveget
            # ez azzonal ki rajzolja a kék vonalat, hogy ne legyen le fagyás
            try:
                # Megnyitjuk a fájlt binárisan ("rb"), mert bájtokat küldünk a hálózaton
                with open(fajl_utvonal, "rb") as f: # mivel a pdf-eket binárisak ezért így kell őket megnyitni
                    # Becsomagoljuk a csomagot a backend által elvárt "file" kulcsszóval
                    csomag = {"file": (fajl_neve, f, "application/pdf")}  # itt becsomagoljuk a fájlonkat
                    # a fajl_neve -> maga a file név
                    # f -> ez az adat maga
                    # application/pdf -> ennek meg ott kell lennie mert ez a szabvány

                    # Elindítjuk a POST futószalagot befelé a Kormányablakba
                    valasz = requests.post(f"{self.backend_url}/upload", files=csomag) # elindítjuk a backend felé
                
                # Ha a szerver 200 OK-val válaszolt, akkor minden szuper
                if valasz.status_code == 200:
                    self.statusz_felirat.setText(f"Siker! '{fajl_neve}' feldolgozva a result mappába!")
                    self.statusz_felirat.setStyleSheet("color: green;")
                else:
                    self.statusz_felirat.setText(f"Szerver hiba történt: {valasz.text}")
                    self.statusz_felirat.setStyleSheet("color: red;")
                    
            except Exception as e:
                self.statusz_felirat.setText("Nem sikerült elérni a backendet! Fut a backend.py?")
                self.statusz_felirat.setStyleSheet("color: red;")

    def kereses_inditasa(self):
        """Kiveszi a kérdést a mezőből és elküldi a backend /query kapujára"""
        kereses_szoveg = self.kereso_mezo.text().strip()
        if not kereses_szoveg:
            return # Ha üres a mező, meg sem mozdulunk

        self.eredmeny_doboz.setText("Keresés folyamatban a vektoradatbázisban...")
        QApplication.processEvents()

        try:
            # A backendünk egy QueryModel JSON csomagot vár: {"prompt": "a kérdésed"}
            csomag = {"prompt": kereses_szoveg}
            valasz = requests.post(f"{self.backend_url}/query", json=csomag)
            
            if valasz.status_code == 200:
                adat = valasz.json()
                # Kiszedjük a 'result' kulcsból azt, amit a te BookSearcher.search függvényed visszaadott
                talalatok = adat.get("result", "Nincs találat.")
                
                # Kirakjuk a válasz szövegét a nagy fehér dobozba
                self.eredmeny_doboz.setText(str(talalatok))
            else:
                self.eredmeny_doboz.setText(f"Hiba a keresés során: {valasz.text}")
                
        except Exception as e:
            self.eredmeny_doboz.setText(f"Kapcsolódási hiba: {str(e)}")

# 5. INDÍTÓ MOTOR (Főprogramként való futtatás)
if __name__ == "__main__":
    app = QApplication(sys.argv)
    ablak = ZseniRagAblak()
    ablak.show() # Megjelenítjük az ablakot
    sys.exit(app.exec() if hasattr(app, 'exec') else app.exec_()) # Kezeli a PyQt5/PyQt6 leállítási különbséget
