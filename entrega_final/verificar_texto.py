"""Check UTF-8 sources and the extracted text of academic deliverables."""

from pathlib import Path
import re
from zipfile import ZipFile
from xml.etree import ElementTree

import fitz


ROOT = Path(__file__).resolve().parent
SOURCE = {ROOT.parent / "README.md", *ROOT.glob("*.md"), *ROOT.glob("*.py"),
          *(path for folder in ("relatorio", "modelagem_matematica", "apresentacao", "manual")
            for path in (ROOT / folder).glob("*.md"))}
SUSPECT = re.compile(r"\ufffd|\x00|[ÃÂ][\u0080-\u00bf]|â[€‚]|\w\?+\w")


def check(label, text):
    errors = []
    for index, line in enumerate(text.splitlines(), 1):
        # In shell/Python sources, query strings can contain legitimate question marks.
        cleaned = re.sub(r"https?://\S+", "", line)
        if SUSPECT.search(cleaned):
            errors.append(f"{label}:{index}: {line}")
    if errors:
        raise ValueError("\n".join(errors))


def main():
    for path in sorted(SOURCE):
        check(path.name, path.read_text(encoding="utf-8"))
    files = [*ROOT.glob("relatorio/*.pdf"), *ROOT.glob("apresentacao/*.pdf")]
    total = 0
    for path in files:
        with fitz.open(path) as document:
            for number, page in enumerate(document, 1):
                text = page.get_text(sort=True)
                if not text.strip():
                    raise ValueError(f"{path.name}: página {number} sem texto extraível")
                check(f"{path.name} página {number}", text)
                if "Consolidado" in path.name and number == 1:
                    for word in ("métodos", "resolução", "formulação", "equações", "reparação"):
                        if word not in text:
                            raise ValueError(f"Resumo: falta {word}")
                total += 1
    office = [*ROOT.glob("relatorio/*.docx"), *ROOT.glob("apresentacao/*.pptx")]
    for path in office:
        with ZipFile(path) as archive:
            for name in archive.namelist():
                if name == "word/document.xml" or re.fullmatch(r"ppt/slides/slide\d+\.xml", name):
                    xml = ElementTree.fromstring(archive.read(name))
                    check(f"{path.name}/{name}", "\n".join(xml.itertext()))
    print(f"{len(SOURCE)} fontes, {len(files)} PDFs ({total} páginas) e {len(office)} arquivos Office verificados.")


if __name__ == "__main__":
    main()
