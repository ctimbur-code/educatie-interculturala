---
title: "Jurnal"
description: "Istoricul operațiilor asupra vaultului"
tags:
  - "intern"
tip: "intern"
actualizat: "2026-12-24"
---

Se adaugă doar la final. Format: `## [AAAA-LL-ZZ] operație | titlu`.

## [2026-12-24] ingest | Ghid metodologic și două proiecte didactice

- Create: 3 pagini de sursă, 7 module, 48 de activități (223 de secvențe și 48 de evaluări), 2 scenarii, 24 de concepte, 19 tehnici, 2 pagini de resurse.
- Textele literare sunt rezumate, nu reproduse. PDF-urile rămân în afara repozitoriului.
- Neconcordanțele și punctele sensibile sunt în [[observatii-asupra-surselor|Observații asupra surselor]].
- Rămas de făcut: verificarea linkurilor externe, decizia privind drepturile, extragerea fișelor vizuale.

## [2026-12-24] ingest | Texte integrale, ilustrații și PDF-uri

- Tudor a confirmat că textele și ilustrațiile sunt deja publicate și pot fi folosite.
- Adăugate: textul original sub fiecare secvență și etapă, ilustrațiile și fișele în `imagini/`, cele trei PDF-uri în `surse/documente/`.
- Elementele lăsate deoparte sunt în [[observatii-asupra-surselor|Observații asupra surselor]].
- Modificările intră direct în `main`, fără aprobarea manuală a unui pull request (cerut de Tudor).

## [2026-12-24] funcție nouă | Pachete descărcabile

- Fiecare activitate are un buton care descarcă un ZIP: ghidul profesorului, fișele de tipărit, ilustrațiile de proiectat, paginile din ghidul original (cerut de Tudor).
- Câmp nou în frontmatter: `fise`. Pachetele se generează la publicare, din paginile vaultului.
- Fotografiile cu copii și imaginile altor titulari sunt înlocuite în paginile originale cu o trimitere la ghidul complet.
