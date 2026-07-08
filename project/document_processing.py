from docling.document_converter import DocumentConverter
from pathlib import Path


class documentprocessingclass():
    
    path: Path = Path(__file__).parent.parent / "data"

    def Processing(self, file: str):
        converter = DocumentConverter()
        source: Path = self.path / file

        if source.exists():
            doc = converter.convert(source).document
        else:
            raise "A falj nem letezik"
        return doc.export_to_markdown()


if __name__ == "__main__":
    x = documentprocessingclass()

    x.Processing("DSML.pdf")

    