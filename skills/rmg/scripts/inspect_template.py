"""Show the structure of a Word template, so you can fill it without breaking its look.

Prints, in order, every paragraph (its style, whether it is a list item, and the start of its text) and every table (rows,
columns and the start of each cell). Read it before filling the template: it tells you which paragraph to copy for one more
bullet, which style a heading uses, and where the banner or the columns are.

The template can change at any time, so read it fresh on every run and never assume its layout. A paragraph that holds
several lines separated by line breaks (a whole Skills block in one paragraph, for example) is shown with its number of
line breaks, so you know to keep those breaks and replace only the text between them.

Usage:
  python inspect_template.py assets/template.docx
  python inspect_template.py assets/template.docx --leftovers finished.docx
      lists sample text from the template that is still in the finished file (it must be empty before you hand over)
Needs python-docx.
"""
import sys


W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def is_list_item(paragraph) -> bool:
    """A bullet or numbered paragraph: numbering set on the paragraph itself, or on its style (or a style it is based on)."""
    if paragraph._p.find(f"{W}pPr/{W}numPr") is not None:
        return True
    style = paragraph.style
    while style is not None:
        if style.element.find(f"{W}pPr/{W}numPr") is not None:
            return True
        style = style.base_style
    return False


def describe(path: str) -> list[str]:
    from docx import Document

    doc = Document(path)
    w = W
    lines: list[str] = []
    paragraphs = {id(p._p): p for p in doc.paragraphs}
    tables = {id(t._tbl): t for t in doc.tables}
    for element in doc.element.body:
        if element.tag == w + "p":
            p = paragraphs.get(id(element))
            if p is None:
                continue
            kind = "list item" if is_list_item(p) else "paragraph"
            text = p.text.strip().replace("\n", " ")
            breaks = len(p._p.findall(f".//{W}br"))
            note = f"  [{breaks} line break(s) inside]" if breaks else ""
            lines.append(f"{kind:<10} style={p.style.name!r:<22} {text[:70]!r}{note}" if text else f"{kind:<10} style={p.style.name!r:<22} (empty)")
        elif element.tag == w + "tbl":
            t = tables.get(id(element))
            if t is None:
                continue
            lines.append(f"table      {len(t.rows)} row(s) x {len(t.columns)} column(s)")
            for r, row in enumerate(t.rows):
                for c, cell in enumerate(row.cells):
                    text = " / ".join(p.text.strip() for p in cell.paragraphs if p.text.strip())
                    breaks = sum(len(p._p.findall(f".//{W}br")) for p in cell.paragraphs)
                    note = f"  [{breaks} line break(s) inside]" if breaks else ""
                    lines.append(f"    cell[{r}][{c}] {text[:70]!r}{note}")
    return lines


def _texts(path: str) -> list[str]:
    """Every paragraph and every line of a multi-line paragraph, in the body and in tables."""
    from docx import Document

    doc = Document(path)
    out: list[str] = []
    for p in doc.element.body.iter(f"{W}p"):
        line = ""
        for e in p.iter():
            if e.tag == f"{W}br":
                out.append(line.strip())
                line = ""
            elif e.tag == f"{W}t":
                line += e.text or ""
        out.append(line.strip())
    return out


def leftovers(template: str, finished: str) -> list[str]:
    """Sample sentences of the template (8 or more words) that are still in the finished file."""
    sample = {line for line in _texts(template) if len(line.split()) >= 8}
    return sorted(sample & set(_texts(finished)))


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) == 3 and args[1] == "--leftovers":
        try:
            left = leftovers(args[0], args[2])
        except Exception as error:  # noqa: BLE001
            print(f"Could not read the files: {error}", file=sys.stderr)
            return 2
        if left:
            print(f"SAMPLE TEXT LEFT: {len(left)} line(s) of the template are still in the finished file. Replace them.")
            for line in left:
                print(f"  {line[:90]}")
            return 1
        print("No sample text left from the template.")
        return 0
    if len(args) != 1:
        print("Usage: python inspect_template.py <template.docx> [--leftovers <finished.docx>]", file=sys.stderr)
        return 2
    try:
        print("\n".join(describe(args[0])))
    except Exception as error:  # noqa: BLE001 - a clear message beats a traceback for a person at a prompt
        print(f"Could not read the template: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
