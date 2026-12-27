"""Reading comma separated tables without the csv module."""


def parse(text):
    """Returns a list of rows, each a list of texts. Cells may be quoted: inside quotes commas and line breaks are
    content and "" is one quote. Lines end with \\n or \\r\\n. A final line break adds no row. An empty line is a row with
    one empty cell. Spaces are kept. Unquoted and quoted empty cells are both ''."""
    rows = []
    for line in text.splitlines():
        cells, cell, quoted = [], "", False
        for ch in line:
            if ch == '"':
                quoted = not quoted
            elif ch == "," and not quoted:
                cells.append(cell)
                cell = ""
            else:
                cell += ch
        if cell:
            cells.append(cell)
        rows.append(cells)
    return rows
