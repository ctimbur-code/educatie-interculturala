#!/usr/bin/env python3
"""Generează câte un pachet ZIP pentru fiecare activitate, din paginile vaultului.

Rulare: python3 scripts/pachete.py [nume-activitate ...]
Rezultatul ajunge în quartz/static/pachete/ (nu intră în git) și este servit de site
la /static/pachete/<nume-activitate>.zip.

Dependențe: pip install -r scripts/requirements-pachete.txt; fontul Open Sans.
"""
import html
import re
import sys
import tempfile
import zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import markdown
import yaml
from PIL import Image, ImageDraw, ImageFont
from pypdf import PdfReader, PdfWriter
from weasyprint import HTML

RADACINA = Path(__file__).resolve().parent.parent
CONTENT = RADACINA / "content"
GHID = CONTENT / "surse/documente/ghid-hai-sa-coloram-pacea.pdf"
PARTENERI = RADACINA / "quartz/static/parteneri"
IESIRE = RADACINA / "quartz/static/pachete"
SITE = "https://" + yaml.safe_load((RADACINA / "quartz.config.yaml").read_text(encoding="utf-8"))["configuration"]["baseUrl"]

# Imagini din ghid pe care nu le redistribuim (fotografii cu copii, materiale ale altor
# titulari; vezi content/intern/observatii-asupra-surselor.md): pagină -> numele din PDF.
IMAGINI_OMISE = {
    8: {"Image69.jpg"},
    11: {"Image103.jpg"},
    12: {"Image106.jpg", "Image107.jpg"},
    50: {"Image282.jpg"},
    62: {"Image325.jpg"},
    64: {"Image332.jpg"},
    65: {"Image335.jpg"},
}

SECTIUNI_TEORIE = ("Pentru profesor: înainte de activitate", "Pe înțelesul copiilor")

IMAGINE = re.compile(r"!\[([^\]]*)\]\(\.\./imagini/([^)\s]+)\)")
WIKILINK = re.compile(r"\[\[([^\]|#\\]+)(?:#[^\]|\\]*)?(?:\\?\|([^\]]*))?\]\]")

STIL = """
@page { size: A4; margin: 18mm 18mm 20mm;
  @bottom-left { content: string(titlu); font: 8pt "Open Sans"; color: #6b6b6b }
  @bottom-right { content: counter(page) " / " counter(pages); font: 8pt "Open Sans"; color: #6b6b6b } }
body { font: 10pt/1.5 "Open Sans", sans-serif; color: #222; margin: 0 }
h1 { string-set: titlu content(); color: #1e6640; font-size: 22pt; line-height: 1.2; margin: 5mm 0 2mm }
h2 { color: #1e6640; font-size: 14pt; margin: 8mm 0 3mm; padding-bottom: 1.5mm; border-bottom: .3mm solid #1e6640; break-after: avoid }
h3 { color: #1e6640; font-size: 12pt; margin: 7mm 0 1mm; break-after: avoid }
h3 + p { break-after: avoid }
h4 { font-size: 10pt; margin: 3mm 0 1mm; break-after: avoid }
p { margin: 0 0 2.5mm; orphans: 3; widows: 3 }
ul, ol { margin: 0 0 3mm; padding-left: 5mm }
a { color: #1e6640; overflow-wrap: anywhere }
.logouri img { height: 10mm; margin-right: 8mm; vertical-align: middle }
.date { background: #eef4f0; border-left: 1.2mm solid #1e6640; padding: 3mm 4mm; margin: 4mm 0 }
.date p { margin: 0 }
table { width: 100%; border-collapse: collapse; font-size: 9pt }
th { background: #1e6640; color: #fff; text-align: left }
th, td { padding: 1.6mm 2.5mm; vertical-align: top; border-bottom: .2mm solid #ccc }
tr { break-inside: avoid }
.imagini { margin: 2mm 0 3mm }
.imagini figure { display: inline-block; vertical-align: top; margin: 0 4mm 3mm 0; max-width: 52mm; break-inside: avoid }
.imagini img { max-width: 52mm; max-height: 48mm }
figcaption { font-size: 7.5pt; line-height: 1.3; color: #555 }
.original { border-left: .6mm solid #9fc0ad; padding-left: 4mm; margin: 2mm 0 4mm; font-size: 9pt; color: #333 }
.original h4 { color: #1e6640; font-size: 8.5pt; margin-top: 0 }
.mentiune { font-size: 8pt; color: #555; margin-top: 8mm; border-top: .2mm solid #ccc; padding-top: 3mm }
"""

STIL_PLANSE = """
@page { size: A4; margin: 12mm 14mm }
@page lat { size: A4 landscape; margin: 12mm 14mm }
body { font: 9pt/1.35 "Open Sans", sans-serif; color: #555; margin: 0 }
section { text-align: center; break-after: page }
section:last-child { break-after: auto }
section.lat { page: lat }
p { margin: 0 0 4mm }
p.jos { margin: 4mm 0 0; font-size: 7pt }
"""


def pagini_din(interval: str) -> list[int]:
    capete = [int(x) for x in re.split(r"[–-]", interval)]
    return list(range(capete[0], capete[-1] + 1))


def adrese() -> dict[str, str]:
    """Adresa publică a fiecărei pagini din vault."""
    return {
        p.stem: f"{SITE}/{p.relative_to(CONTENT).with_suffix('')}"
        for p in CONTENT.rglob("*.md")
        if p.stem != "index"
    }


def citeste(cale: Path) -> tuple[dict, str]:
    _, antet, corp = cale.read_text(encoding="utf-8").split("---\n", 2)
    return yaml.safe_load(antet), corp


def html_din(text: str, linkuri: dict[str, str]) -> str:
    text = WIKILINK.sub(lambda m: f"[{m[2] or m[1]}]({linkuri[m[1]]})", text)
    return markdown.markdown(text, extensions=["tables", "sane_lists"])


def corp_html(text: str, linkuri: dict[str, str]) -> str:
    """Transformă secțiunea din vault: imagini alăturate, textul original desfășurat, linkuri vizibile."""
    bucati: list[str] = []
    for bloc in re.split(r"\n{2,}", text.strip()):
        if bloc.startswith("> [!"):
            linii = [re.sub(r"^> ?", "", x) for x in bloc.split("\n")]
            titlu = re.sub(r"^\[![^\]]*\][-+]?\s*", "", linii[0])
            interior = html_din("\n".join(linii[1:]), linkuri)
            bucati.append(f'<div class="original"><h4>{html.escape(titlu)}</h4>{interior}</div>')
        elif IMAGINE.match(bloc):
            figuri = "".join(
                f'<figure><img src="content/imagini/{nume}" alt=""><figcaption>{html.escape(alt)}</figcaption></figure>'
                for alt, nume in IMAGINE.findall(bloc)
            )
            bucati.append(f'<div class="imagini">{figuri}</div>')
        else:
            if bloc.startswith("**Resurse online:**"):
                # pe hârtie adresa trebuie să se poată citi
                bloc = re.sub(r"\[([^\]]*)\]\((https?:[^)\s]+)\)", r"\1: [\2](\2)", bloc).replace("link: ", "")
            bucati.append(html_din(bloc, linkuri))
    return "\n".join(bucati)


def tabel_materiale(desfasurare: str, linkuri: dict[str, str]) -> str:
    randuri = []
    for secventa in re.split(r"^### ", desfasurare, flags=re.M)[1:]:
        titlu = secventa.split("\n", 1)[0]
        materiale = re.search(r"^\*\*Materiale:\*\* (.+)$", secventa, re.M)
        if materiale:
            randuri.append(f"<tr><td>{html.escape(titlu)}</td><td>{html_din(materiale[1], linkuri)}</td></tr>")
    if not randuri:
        return ""
    return (
        "<h2>De pregătit</h2><table><thead><tr><th>Secvența</th><th>Materiale</th></tr></thead>"
        f"<tbody>{''.join(randuri)}</tbody></table>"
    )


def teorie(sectiuni: dict[str, str], linkuri: dict[str, str]) -> str:
    """Secțiunile de pregătire; activitățile care nu le au încă rămân fără ele."""
    return "".join(
        f"<h2>{html.escape(titlu)}</h2>{corp_html(sectiuni[titlu], linkuri)}" for titlu in SECTIUNI_TEORIE if titlu in sectiuni
    )


def tehnici(text: str, linkuri: dict[str, str]) -> str:
    rand = re.search(r"^\*\*Tehnici:\*\* (.+)$", text, re.M)
    bucati = []
    for nume, _ in WIKILINK.findall(rand[1]) if rand else []:
        antet, corp = citeste(CONTENT / "tehnici" / f"{nume}.md")
        explicatie = corp.split("## Unde apare")[0]
        bucati.append(f"<h3>{html.escape(antet['title'])}</h3>{corp_html(explicatie, linkuri)}")
    return "<h2>Tehnicile folosite</h2>" + "".join(bucati) if bucati else ""


def pregateste(nume: str, dosar: Path) -> tuple[Path, bool]:
    """Taie marginile de tabel rămase la decupare și mărește imaginea, ca să se tipărească neted."""
    with Image.open(CONTENT / "imagini" / nume) as sursa:
        img = Image.new("RGB", sursa.size, "white")
        rgba = sursa.convert("RGBA")
        img.paste(rgba, mask=rgba.getchannel("A"))
    if min(img.size) > 60:
        img = img.crop((3, 3, img.width - 3, img.height - 3))
    raport = 1800 / max(img.size)
    if raport > 1:
        img = img.resize((round(img.width * raport), round(img.height * raport)), Image.Resampling.LANCZOS)
    cale = dosar / f"{Path(nume).stem}.jpg"
    img.save(cale, quality=85)
    return cale, img.width > img.height * 1.15


def planse(imagini: list[tuple[str, str]], titlu: str, eticheta: str, dosar: Path, peisaj: bool = False) -> bytes:
    """O imagine pe pagină, cât încape. `peisaj` ține toate paginile culcate, pentru proiector."""
    pagini = []
    for alt, nume in imagini:
        cale, lat = pregateste(nume, dosar)
        lat = lat or peisaj
        latime, inaltime = (265, 160) if lat else (180, 245)
        pagina = re.match(r"p(\d+)-", nume)
        sursa = f"Ghidul „Hai să colorăm Pacea!”, Victoria Stratan, 2023, p. {int(pagina[1])}" if pagina else ""
        with Image.open(cale) as img:
            scara = min(latime / img.width, inaltime / img.height)
            w, h = img.width * scara, img.height * scara
        pagini.append(
            f'<section class="{"lat" if lat else ""}"><p>{html.escape(titlu)} · {html.escape(alt)}</p>'
            f'<img src="{cale.as_uri()}" style="width:{w:.1f}mm;height:{h:.1f}mm">'
            f'<p class="jos">{sursa}</p></section>'
        )
    document = (
        f'<html lang="ro"><head><title>{html.escape(titlu)}: {eticheta}</title>'
        f"<style>{STIL_PLANSE}</style></head><body>{''.join(pagini)}</body></html>"
    )
    return HTML(string=document, base_url=str(RADACINA)).write_pdf()


def inlocuitor(marime: tuple[int, int], pagina: int) -> Image.Image:
    img = Image.new("RGB", (max(marime[0], 300), max(marime[1], 200)), "#eeeeee")
    text = f"Imaginea se află\nîn ghidul complet,\np. {pagina}"
    font = ImageFont.load_default(size=img.width // 14)
    ImageDraw.Draw(img).multiline_text(
        (img.width / 2, img.height / 2), text, fill="#444444", font=font, anchor="mm", align="center"
    )
    return img


def pagini_originale(pagini: list[int], cale: Path) -> None:
    scriitor = PdfWriter()
    scriitor.append(PdfReader(GHID), pages=[p - 1 for p in pagini], import_outline=False)
    for nr, pagina in zip(pagini, scriitor.pages):
        omise = IMAGINI_OMISE.get(nr, set())
        gasite = [i for i in pagina.images if i.name in omise]
        if len(gasite) != len(omise):
            raise SystemExit(f"p. {nr}: nu găsesc imaginile {omise}")
        for imagine in gasite:
            imagine.replace(inlocuitor(imagine.image.size, nr), quality=85)
    scriitor.compress_identical_objects(remove_unreferenced=True)
    scriitor.write(cale)


def pachet(cale: Path) -> str:
    linkuri = adrese()
    antet, corp = citeste(cale)
    nume, titlu = cale.stem, antet["title"]
    sectiuni = dict(re.findall(r"^## (.+?)\n(.*?)(?=^## |\Z)", corp, re.M | re.S))
    imagini = IMAGINE.findall(corp)
    fise = [(alt, n) for alt, n in imagini if n in antet.get("fise", [])]
    ilustratii = [(alt, n) for alt, n in imagini if n not in antet.get("fise", [])]
    modul = next(p for p in linkuri if p.startswith(f"modul-{antet['modul']}-"))
    titlu_modul = citeste(CONTENT / "module" / f"{modul}.md")[0]["title"]
    ore = "1 oră" if antet["ore"] == 1 else f"{antet['ore']} ore"

    continut = [("ghidul-profesorului", "ghidul profesorului, pas cu pas (acest document)")]
    if fise:
        continut.append(("fise-de-tiparit", "fișe și planșe, câte una pe pagina A4"))
    if ilustratii:
        continut.append(("ilustratii-de-proiectat", "ilustrațiile activității, pentru proiector sau panou"))
    continut.append(("paginile-din-ghidul-original", f"paginile {antet['pagini']} din ghidul metodologic"))

    lista = "".join(f"<li><strong>{i}-{f}.pdf</strong>: {d}</li>" for i, (f, d) in enumerate(continut, 1))
    logouri = "".join(f'<img src="{(PARTENERI / f).as_uri()}" alt="">' for f in ("swiss-solidarity.png", "pro-didactica.png", "pestalozzi.png"))
    document = f"""<html lang="ro"><head><title>{html.escape(titlu)}: ghidul profesorului</title><style>{STIL}</style></head><body>
<div class="logouri">{logouri}</div>
<h1>{html.escape(titlu)}</h1>
<p>{html.escape(antet['description'])}</p>
<div class="date"><p><strong>Modul:</strong> {html.escape(titlu_modul)}</p>
<p><strong>Durată:</strong> {ore} · <strong>Vârstă:</strong> de la {antet['varsta_minima']} ani (vezi fiecare secvență)</p>
<p><strong>Pagina activității:</strong> <a href="{linkuri[nume]}">{linkuri[nume]}</a></p></div>
<h2>Ce conține pachetul</h2><ul>{lista}</ul>
<h2>Competențe vizate</h2>{corp_html(sectiuni['Competențe vizate'], linkuri)}
{teorie(sectiuni, linkuri)}
{tabel_materiale(sectiuni['Desfășurare'], linkuri)}
<h2>Desfășurare</h2>{corp_html(sectiuni['Desfășurare'], linkuri)}
<h2>Din joc în învățare</h2>{corp_html(sectiuni['Din joc în învățare'], linkuri)}
{tehnici(sectiuni['Legături'], linkuri)}
<div class="mentiune"><p>Sursa: Victoria Stratan, „Educație interculturală și conviețuire pașnică pentru copiii/tinerii refugiați din Ucraina. «Hai să colorăm Pacea!»”, Chișinău, 2023, p. {antet['pagini']}. Rezumatele și tabelul de materiale sunt ale redacției; „Textul integral din ghid” este extras automat din original.</p>
<p>Ghidul complet: <a href="{SITE}/surse/documente/{GHID.name}">{SITE}/surse/documente/{GHID.name}</a></p>
<p>Materiale elaborate în cadrul proiectelor implementate de Centrul Educațional PRO DIDACTICA, cu sprijinul financiar al Swiss Solidarity și al Fundației pentru Copii „Pestalozzi” (Elveția).</p></div>
</body></html>"""

    with tempfile.TemporaryDirectory() as temp:
        dosar = Path(temp)
        fisiere = {"ghidul-profesorului": HTML(string=document, base_url=str(RADACINA) + "/").write_pdf()}
        if fise:
            fisiere["fise-de-tiparit"] = planse(fise, titlu, "fișe de tipărit", dosar)
        if ilustratii:
            fisiere["ilustratii-de-proiectat"] = planse(ilustratii, titlu, "ilustrații", dosar, peisaj=True)
        pagini_originale(pagini_din(antet["pagini"]), dosar / "original.pdf")
        fisiere["paginile-din-ghidul-original"] = (dosar / "original.pdf").read_bytes()

    IESIRE.mkdir(parents=True, exist_ok=True)
    arhiva = IESIRE / f"{nume}.zip"
    with zipfile.ZipFile(arhiva, "w", zipfile.ZIP_DEFLATED) as z:
        for i, (fisier, _) in enumerate(continut, 1):
            z.writestr(f"{nume}/{i}-{fisier}.pdf", fisiere[fisier])
    return f"{arhiva.name}: {len(fisiere)} fișiere, {arhiva.stat().st_size / 1e6:.1f} MB"


def main() -> None:
    cerute = set(sys.argv[1:])
    activitati = [p for p in sorted((CONTENT / "activitati").glob("*.md")) if p.stem != "index"]
    if lipsa := cerute - {p.stem for p in activitati}:
        raise SystemExit(f"Activități inexistente: {', '.join(sorted(lipsa))}")
    with ProcessPoolExecutor() as executor:
        for rezultat in executor.map(pachet, [p for p in activitati if not cerute or p.stem in cerute]):
            print(rezultat)


if __name__ == "__main__":
    main()
