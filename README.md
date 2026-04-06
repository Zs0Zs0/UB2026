# UB2026 publikacio

Ez a mappa ugy van kialakitva, hogy a `UB2026.md` legyen az egyetlen szerkesztett forras, a publikus nezet pedig GitHub Pages-en jelenjen meg.

## Mi micsoda

- `UB2026.md`: az elsoleges forrasfajl
- `sync_ub2026.py`: ujraszamolja a szakaszok idoadatait es frissiti a Mermaid Gantt blokkot
- `index.html`: publikus, statikus nezet GitHub Pages-hez
- `.nojekyll`: biztosítja, hogy a repo sima statikus fajlkent legyen kiszolgalva

## Napi workflow

1. Modositsd a `UB2026.md` fajlban a `Szakaszadatok` tablat.
2. Futtasd:

```bash
python sync_ub2026.py
```

3. Ellenorizd a valtozasokat.
4. Commitold es pushold a repoba.

## GitHub Pages beallitas

1. Tedd fel ezt a mappat egy GitHub repoba.
2. Nyisd meg a repo `Settings` oldalat.
3. Valaszd a `Pages` menupontot.
4. A `Build and deployment` resznel allitsd be:
   - `Source`: `Deploy from a branch`
   - `Branch`: `main`
   - `Folder`: `/ (root)`
5. Mentsd el a beallitast.
6. A GitHub ad egy publikus Pages URL-t.

## Publikus nezet frissitese

Minden alkalommal, amikor a `UB2026.md` valtozik:

```bash
python sync_ub2026.py
git add .
git commit -m "Update UB2026 plan"
git push
```

A Pages oldal a push utan automatikusan frissul.

## Fontos megjegyzesek

- A publikus view a `UB2026.md` fajlt tolti be, nincs kulon masodik adatforras.
- A `Vege` es `Idotartam` oszlopot a script szamolja ujra.
- Ha a repo publikus, a Pages a legegyszerubb megoldas a csapat szamara.
- Ha a repo privat, a Pages elerhetosege GitHub jogosultsagtol vagy csomagtol fugghet.