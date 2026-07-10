from document_processing import documentprocessingclass
from pathlib import Path

class SystemClass():
    

    def __init__(self):
        self.documentum_processer = documentprocessingclass()
        self.path: Path = Path(__file__).parent.parent / "result"

    def work(self, file_absolute_path: str):
        doc = self.documentum_processer.Processing(file_absolute_path)

        tiszta_filenev = Path(file_absolute_path).stem # csak a fájl nevet adj vissza, kiterjesztés nélkül

        file_url = self.path / f"{tiszta_filenev}.md"

        with open(file_url, mode="a", encoding="utf-8") as fajl:
            fajl.write(doc)

        print(f"--> SIKER: A fájl mentve a RESULT mappába: {file_url}")