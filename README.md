# Educație interculturală

Materiale de educație interculturală și conviețuire pașnică, publicate ca site cu [Quartz 5](https://quartz.jzhao.xyz).

Site: https://nudoarmetudor.github.io/educatie-interculturala

## Ce se află unde

- `content/`: vaultul Obsidian. Tot ce este aici devine pagină pe site, în afară de `content/intern/`.
- `quartz.config.yaml`: titlul, limba, culorile, fonturile și componentele site-ului.
- `quartz/styles/custom.scss`: tema vizuală, după identitatea PRO DIDACTICA.
- `quartz/static/parteneri/`: logourile partenerilor, extrase din coperta ghidului metodologic.
- `scripts/pachete.py`: generează, la fiecare publicare, pachetul ZIP al fiecărei activități (ghidul profesorului, fișe, ilustrații, paginile din ghidul original). Local: `pip install -r scripts/requirements-pachete.txt`, apoi `python3 scripts/pachete.py`.
- `.github/workflows/deploy.yml`: construiește site-ul la fiecare pull request și îl publică la fiecare modificare din `main`.

Codul Quartz nu este în depozit: îl descarcă [acțiunea oficială](https://quartz.jzhao.xyz/github-action), la versiunea fixată în `deploy.yml`.

## Drepturi

Licența MIT din `LICENSE` acoperă doar configurarea și stilurile site-ului. Textele, ilustrațiile și documentele din `content/`, precum și logourile, aparțin titularilor lor.

## Previzualizare locală

Este nevoie de Node.js 22.22 sau mai nou. Dintr-un folder alăturat depozitului:

```shell
git clone --depth 1 -b v5.6.0 https://github.com/jackyzha0/quartz.git quartz-local
cd quartz-local && npm ci
cp -R ../educatie-interculturala/quartz/static/. quartz/static/
cp ../educatie-interculturala/quartz/styles/custom.scss quartz/styles/custom.scss
npx quartz build --serve --config ../educatie-interculturala/quartz.config.yaml --directory ../educatie-interculturala/content
```

Logourile din subsol apar doar pe site-ul publicat, fiindcă adresele lor includ numele depozitului.
