"""Turn PDF layout tables into labelled rows without changing their values."""
from __future__ import annotations

import re


def linearize_tables(text: str) -> str:
    lines = text.splitlines()
    output = []
    i = 0
    while i < len(lines):
        if not re.match(r"\s*Table\s+\d+\s*:", lines[i], re.I):
            output.append(lines[i]); i += 1
            continue
        output.append(lines[i]); i += 1
        while i < len(lines) and not lines[i].strip():
            i += 1
        if i >= len(lines):
            break
        parts = list(re.finditer(r"\S.*?(?= {2,}|$)", lines[i]))
        if len(parts) < 2:
            continue
        starts = [part.start() for part in parts]
        headers = [part.group().strip() for part in parts]
        i += 1
        row = None
        def emit():
            if row is not None:
                output.append(" | ".join(f"{h}: {v}" for h,v in zip(headers,row)))
                output.append("")
        while i < len(lines):
            line = lines[i]
            if re.match(r"\s*\d+\.\s+\S|\s*Table\s+\d+", line) or re.search(r"Fictional .*training|Page \d+ of \d+",line):
                break
            if not line.strip():
                i += 1
                continue
            cells = [line[start:(starts[n+1] if n+1 < len(starts) else len(line))].strip()
                     for n,start in enumerate(starts)]
            if row is None and not cells[0]:
                headers = [(h+" "+v).strip() for h,v in zip(headers,cells)]
            elif cells[0] and any(cells[1:]):
                emit()
                row = cells
            elif row is not None:
                row = [(a+" "+b).strip() for a,b in zip(row,cells)]
            else:
                output.append(line)
            i += 1
        emit()
    return "\n".join(output)
