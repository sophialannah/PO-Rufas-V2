"""Restore the affected text in the consolidated PDF without changing its figures."""

from pathlib import Path
import re

import fitz
from matplotlib import font_manager


PDF = Path(__file__).resolve().parent / "relatorio/PO_RuFaS_V2_Relatorio_Consolidado_Professor.pdf"
WORDS = (
    "métodos resolução formulação instâncias equações comparação programação estratégia acadêmica "
    "restauração região confiança verificação restrições não reparação após Síntese limitações "
    "repositório reúne evidências critérios validação reprodução evidência condições biológicos "
    "aplicação revisão ampliação simulação"
).split()
RESTORE = {word.encode("ascii", "replace").decode("ascii"): word for word in WORDS}
RESTORE.update({"g\x00(x)": "gⱼ(x)", "Δ\x00,ᵢ": "Δₖ,ᵢ"})
PATTERN = re.compile("|".join(re.escape(key) for key in sorted(RESTORE, key=len, reverse=True)))


def main():
    font = Path(font_manager.findfont("DejaVu Sans")).read_bytes()
    unicode_font = fitz.Font(fontbuffer=font)
    patched = 0
    with fitz.open(PDF) as doc:
        for page in doc:
            pending = []
            for block in page.get_text("dict", flags=fitz.TEXTFLAGS_TEXT)["blocks"]:
                for line in block["lines"]:
                    spans = line["spans"]
                    original = "".join(span["text"] for span in spans)
                    corrected = PATTERN.sub(lambda match: RESTORE[match.group()], original)
                    if corrected == original:
                        continue
                    rect = fitz.Rect(line["bbox"])
                    span = spans[0]
                    size = min(span["size"], (page.rect.width - rect.x0 - 55) /
                               unicode_font.text_length(corrected, fontsize=1))
                    missing = [char for char in corrected if not unicode_font.has_glyph(ord(char))]
                    if missing:
                        raise ValueError(f"Glifos ausentes: {missing}")
                    page.add_redact_annot(rect, fill=False)
                    pending.append((span["origin"], corrected, size, fitz.sRGB_to_pdf(span["color"])))
            if pending:
                page.apply_redactions(images=0, graphics=0)
                page.insert_font(fontname="AcademicoUTF8", fontbuffer=font)
                for origin, text, size, color in pending:
                    page.insert_text(origin, text, fontsize=size, fontname="AcademicoUTF8", color=color)
                patched += len(pending)
        if patched:
            doc.subset_fonts()
            temporary = PDF.with_suffix(".tmp.pdf")
            doc.save(temporary, garbage=4, deflate=True)
    if patched:
        temporary.replace(PDF)
    print(f"{patched} linhas restauradas no PDF consolidado.")


if __name__ == "__main__":
    main()
