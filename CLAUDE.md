# Kutilský koutek – pokyny pro Claude

Statický web (kutilskykoutek.cz), generovaný skriptem `build.py` z `content/` a šablon `templates/`. Podrobně viz `README.md`, zejména kapitolu **Pravidla**.

## Příkazy
- `pip install -r requirements.txt` – závislosti
- `python build.py` – sestavení do `_site/` (musí projít bez chyb)
- `python build.py --serve` – náhled na http://localhost:8000
- `python build.py --next-id n` – další volný kód nového výrobku (číslo = nejvyšší ze všech měřítek + 1)

## Nesmí se porušit
- Kód výrobku (`n-010`, `tt-009`, `h0-009`) = název souboru v `content/products/` = adresa stránky. Je neměnný a nepoužívá se znovu. Pole `code` v souboru se musí rovnat názvu souboru.
- Nový výrobek: `python build.py --next-id <měřítko>`, soubor `content/products/<kód>.json` podle vzoru existujícího, fotky do `media/products/` jako `<kód>-<číslo>.jpg`.
- Nepoužívaný výrobek se nemaže, ale nastaví se `"published": false`.
- Železnice: předpona kódu = měřítko. **Stejné číslo = stejný výrobek ve všech měřítkách** (vzor N: `n-005`, `tt-005`, `h0-005` = europaleta), soubory, fotky a texty jsou ale v každém měřítku vlastní. Čísla bez výrobku v měřítku zůstávají prázdná. Jednorázově přečíslováno 26. 12. 2026, starý kód je v poli `legacy_code` (jen pro přesměrování ze starého webu, nemazat, u nových výrobků prázdné). Dál platí neměnnost kódu bez výjimky.
- Kategorie = druh výrobku (jedna). Osvětlení je štítek `lighting` („S osvětlením“), ne kategorie.
- Cena: konečná, prázdná = „Cena na dotaz“, jednotka `ks` nebo `balení`; cena nahoře a v jediné variantě se shodují.
- Kontakt, `price_notice` a blok `seller` (prodávající, zatím prázdný) jsou jen v `content/site.json`. Nic z toho nepište natvrdo do šablon.
- Obsah webu česky; názvy souborů, složek a kódu bez diakritiky.
- Přidáš-li kategorii nebo pole, uprav `build.py` (`TAGS`) i `admin/config.yml` (administrace) zároveň.

## Nasazení
Push do větve `main` automaticky sestaví a zveřejní web (GitHub Actions). Před pushem do `main` ověř `python build.py`. Větší změny dělej ve větvi a přes pull request.
`redirect-namasinky/` je vygenerované přesměrování starého webu namasinky.tech (`python build.py --redirects`); ručně se needituje.
