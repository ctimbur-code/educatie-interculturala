#!/usr/bin/env python3
"""Verifică vaultul din content/: linkuri, frontmatter, pagini orfane, catalog.

Rulare: python3 scripts/lint_vault.py
Iese cu codul 1 dacă găsește probleme. Folosește doar biblioteca standard.
"""
import re
import sys
from collections import Counter
from pathlib import Path

CONTENT = Path(__file__).resolve().parent.parent / "content"
INTERN = "intern"
CAMPURI = ("title", "description", "tags", "tip", "actualizat")
FARA_CATALOG = {"index", "catalog"}
LINK = re.compile(r"!?\[\[([^\]|#\\]+)(?:#[^\]|\\]*)?(?:\\?\|[^\]]*)?\]\]")

FISIER = re.compile(r"(!?)\[([^\]]*)\]\((?!https?:|mailto:|#)([^)\s]+)\)")


def main() -> int:
    probleme: list[str] = []
    pagini = [p for p in CONTENT.rglob("*.md") if ".obsidian" not in p.parts]

    for nume, n in Counter(p.stem for p in pagini).items():
        if n > 1 and nume != "index":
            probleme.append(f"nume de fișier repetat: {nume}")

    # paginile index.md dau titlul folderelor pe site și nu sunt ținte de linkuri
    dupa_nume = {p.stem: p for p in pagini}
    este_intern = {p.stem: p.relative_to(CONTENT).parts[0] == INTERN for p in pagini}
    trimiteri: dict[str, set[str]] = {}

    for p in pagini:
        rel = p.relative_to(CONTENT)
        text = p.read_text(encoding="utf-8")
        antet = re.match(r"---\n(.*?)\n---\n", text, re.S)
        if not antet:
            probleme.append(f"{rel}: lipsește frontmatter")
        else:
            for camp in CAMPURI:
                if not re.search(rf"^{camp}:", antet.group(1), re.M):
                    probleme.append(f"{rel}: lipsește câmpul „{camp}”")

        tinte = {t.strip() for t in LINK.findall(text)}
        trimiteri.setdefault(p.stem, set()).update(tinte)
        for tinta in tinte:
            if tinta not in dupa_nume:
                probleme.append(f"{rel}: link rupt către „{tinta}”")
            elif este_intern[tinta] and not este_intern[p.stem]:
                probleme.append(f"{rel}: pagină publică cu link către pagina internă „{tinta}”")

        for imagine, descriere, cale in FISIER.findall(text):
            if not (p.parent / cale).is_file():
                probleme.append(f"{rel}: fișier lipsă „{cale}”")
            if imagine and not descriere:
                probleme.append(f"{rel}: imagine fără descriere „{cale}”")

    for p in (CONTENT / "activitati").glob("*.md"):
        if p.stem == "index":
            continue
        text = p.read_text(encoding="utf-8")
        if f"/static/pachete/{p.stem}.zip)" not in text:
            probleme.append(f"activitati/{p.name}: lipsește butonul pachetului descărcabil")
        fise = re.search(r"^fise:\n((?:  - .*\n)+)", text, re.M)
        for fisa in re.findall(r'- "?([^"\n]+)', fise.group(1)) if fise else []:
            if f"../imagini/{fisa})" not in text:
                probleme.append(f"activitati/{p.name}: fișa „{fisa}” nu apare în pagină")

    catalog = trimiteri.get("catalog", set())
    for nume in dupa_nume:
        if este_intern[nume] or nume in FARA_CATALOG:
            continue
        if nume not in catalog:
            probleme.append(f"{nume}: lipsește din catalog")
        if not any(nume in t for sursa, t in trimiteri.items() if sursa not in ("catalog", nume)):
            probleme.append(f"{nume}: pagină orfană (doar catalogul trimite la ea)")

    print(f"{len(pagini)} pagini, {sum(map(len, trimiteri.values()))} legături, {len(probleme)} probleme")
    for x in sorted(probleme):
        print(f"- {x}")
    return 1 if probleme else 0


if __name__ == "__main__":
    sys.exit(main())
