from document_processing import documentprocessingclass
from pathlib import Path

class SystemClass():
    

    def __init__(self):
        self.documentum_processer = documentprocessingclass()
        self.path: Path = Path(__file__).parent.parent / "result"

    def work(self, *args):
        for file in args:
            doc = self.documentum_processer.Processing(file)

            file_url = (self.path / file).with_suffix(".md") # itt lecseréli a pdf-et md-re

            with open(file_url, mode="a", encoding="utf-8") as fajl:
                fajl.write(doc)
        
if __name__ == "__main__":
    x = SystemClass()

    x.work("DSML.pdf")