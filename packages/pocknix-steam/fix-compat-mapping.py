#!/usr/bin/env python3
"""Remove the legacy CompatToolMapping "0" wildcard from Steam's config.vdf."""
import os
import shutil
import sys
import tempfile

def strip_zero(path):
    with open(path, "r", encoding="utf-8", errors="surrogateescape") as f:
        lines = f.readlines()
    out = []
    i = 0
    in_mapping = False
    depth = 0
    removed = 0
    while i < len(lines):
        line = lines[i]
        st = line.strip()
        if not in_mapping:
            if st == '"CompatToolMapping"':
                in_mapping = True
                depth = 0
                out.append(line)
                i += 1
                continue
            out.append(line)
            i += 1
            continue
        if st == "{":
            depth += 1
            out.append(line)
            i += 1
            continue
        if st == "}":
            depth -= 1
            out.append(line)
            i += 1
            if depth <= 0:
                in_mapping = False
            continue
        if depth == 1 and st == '"0"':
            j = i + 1
            block = 0
            while j < len(lines):
                s = lines[j].strip()
                if s == "{":
                    block += 1
                elif s == "}":
                    block -= 1
                    if block == 0:
                        j += 1
                        break
                j += 1
            removed += 1
            i = j
            continue
        out.append(line)
        i += 1
    if removed:
        shutil.copy2(path, path + ".pocknix-bak")
        fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), prefix=".config.vdf.")
        with os.fdopen(fd, "w", encoding="utf-8", errors="surrogateescape") as f:
            f.writelines(out)
        os.replace(tmp, path)
    return removed

if __name__ == "__main__":
    for p in sys.argv[1:]:
        print(f"{p}: removed {strip_zero(p) if os.path.exists(p) else 'missing'}")
