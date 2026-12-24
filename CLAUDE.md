# Schema vaultului

Vault Obsidian de educație interculturală, întreținut după modelul „LLM Wiki”: sursele brute rămân neschimbate, wiki-ul este scris și actualizat de LLM, iar acest fișier stabilește regulile. Vaultul este în `content/` și este publicat cu Quartz.

Limba de lucru: română, cu diacritice corecte (ș, ț cu virgulă).

## Structura

| Folder | Conține | Public |
|---|---|---|
| `content/index.md` | pagina de pornire pentru cititori | da |
| `content/catalog.md` | lista tuturor paginilor; de aici începe orice căutare | da |
| `content/surse/` | câte o pagină pentru fiecare document-sursă | da |
| `content/module/` | cele șapte module ale ghidului | da |
| `content/activitati/` | câte o pagină pentru fiecare activitate din ghid | da |
| `content/scenarii/` | scenarii complete, de o oră | da |
| `content/concepte/` | noțiuni care leagă activitățile | da |
| `content/tehnici/` | metode didactice | da |
| `content/resurse/` | liste transversale (linkuri, vârste) | da |
| `content/imagini/` | ilustrații și fișe decupate din surse, `p<pagina>-<nr>-<activitate>.webp` | da |
| `content/surse/documente/` | PDF-urile originale; nu se modifică | da |
| `content/intern/` | jurnal, observații, evidența surselor brute | **nu** |

## Reguli de scriere

1. **Fidelitate.** Orice afirmație preluată are pagina sursei. Ce adaugă redacția se marchează ca atare. Nu completa din memorie ce lipsește din surse; notează lacuna.
2. **Drepturi.** Repozitoriul este public. Textele și ilustrațiile din ghid și din cele două proiecte pot fi folosite (confirmat de Tudor, 24.12.2026). Citează pagina și autorul. Pentru orice sursă nouă, cere confirmarea înainte de a încărca PDF-ul, imaginile sau textul integral.
3. **Contradicții.** Nu le rezolva pe tăcute. Notează-le în `intern/observatii-asupra-surselor.md` și, dacă afectează utilizarea, printr-un `> [!note]` în pagină.
4. **Copii refugiați.** Semnalează conținutul care poate răni (pierdere, evacuare, zgomote bruște). Fără date personale sau fotografii ale copiilor.
5. **Limbaj.** Propoziții scurte, clare pentru un pedagog. „Copii refugiați”, nu „refugiații”; „romi”, nu forme peiorative.

## Format

- Nume de fișiere: litere mici, fără diacritice, cu cratime, unice în tot vaultul. Excepție: `index.md` din fiecare folder, care dă titlul folderului pe site.
- Linkuri interne: `[[nume-fisier|Titlu]]`; în tabele, `[[nume-fisier\|Titlu]]`.
- Imagini: `![Descriere în română](../imagini/nume.webp)`; descrierea este obligatorie.
- Textul original stă sub rezumat, într-un bloc pliat `> [!quote]- Textul integral din ghid (p. N)`, neschimbat, cu greșelile din original.
- Frontmatter obligatoriu: `title`, `description`, `tags`, `tip`, `actualizat`. Valori pentru `tip`: `activitate`, `modul`, `scenariu`, `concept`, `tehnica`, `resursa`, `sursa`, `index`, `intern`.
- Activitățile au în plus `modul`, `ore`, `varsta_minima`, `pagini`, `surse`.
- Opțional, `fise`: imaginile din pagină care se tipăresc sau se decupează. Intră în pachet la „fișe de tipărit”; celelalte intră la „ilustrații de proiectat”.
- Sub caseta „Pe scurt”, fiecare activitate are butonul `[Descarcă pachetul activității (ZIP)](https://ctimbur-code.github.io/educatie-interculturala/static/pachete/<nume-fisier>.zip)` și un rând cu ce conține. Pachetul se generează din pagină la publicare (`scripts/pachete.py`); nu se încarcă manual. Imaginile din ghid care nu se redistribuie sunt în `IMAGINI_OMISE`, în același script.
- Teoria: activitatea are, înainte de „Desfășurare”, secțiunile `## Pentru profesor: înainte de activitate` și `## Pe înțelesul copiilor` (5–7 ani, 8–11 ani, întrebare de discuție). Intră și în pachet, cu aceste titluri exacte. Teoria completă stă în `concepte/`: definiție, ce înseamnă, ce nu este, egalitate și nediscriminare, ce face profesorul, pe înțelesul copiilor, o întrebare grea, surse deschise și citate cu link.
- Fiecare activitate are, între „Desfășurare” și „Legături”, secțiunea `## Din joc în învățare`: întrebări pentru „Ne gândim”, „Înțelegem”, „Aplicăm”. Intră și în pachet.
- Paginile publice nu trimit către `intern/`.

## Operații

**Ingest (sursă nouă)**
1. Citește documentul integral și trece-l în `intern/surse-brute/README.md` (nume, pagini, SHA-256).
2. Creează pagina din `surse/`.
3. Actualizează paginile existente afectate înainte de a crea altele noi.
4. Actualizează `catalog.md`, listele din `resurse/` și `intern/jurnal.md`.

**Întrebare**
1. Pornește de la `catalog.md`, citește paginile relevante, răspunde cu linkuri și pagini din sursă.
2. Dacă răspunsul este util și altora, propune o pagină nouă.

**Verificare**
1. Rulează `python3 scripts/lint_vault.py`.
2. Caută contradicții, afirmații fără sursă, noțiuni frecvente fără pagină proprie.
3. Notează rezultatul în jurnal.
