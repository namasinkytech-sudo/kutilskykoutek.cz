# Kutilský koutek – kutilskykoutek.cz

Web s 3D tisky pro modelovou železnici a dalšími výrobky. Nástupce webu namasinky.tech.

Web se sestavuje automaticky: výrobky jsou uložené jako data (jeden soubor na výrobek), skript `build.py` z nich vytvoří stránky a zmenšeniny fotek. GitHub Actions web po každé změně sestaví a zveřejní. Výrobky se přidávají přes administraci na **kutilskykoutek.cz/admin**.

## Struktura

```
content/site.json            texty webu, e-mail, sekce a měřítka (kruhy)
content/products/*.json      výrobky – jeden soubor = jeden výrobek
media/products/              originální fotky výrobků
templates/                   šablony stránek (Jinja2)
static/                      CSS, JavaScript, favicon
admin/                       administrace (Sveltia CMS)
build.py                     generátor webu
.github/workflows/deploy.yml automatické sestavení a nasazení
redirect-namasinky/          přesměrování pro starý web namasinky.tech
```

Adresy stránek:

| Stránka | Adresa |
|---|---|
| Úvod (kruhy sekcí) | `/` |
| Modelová železnice (kruhy N / TT / H0) | `/zeleznice/` |
| Sortiment měřítka s filtrem | `/zeleznice/tt/` |
| Detail výrobku | `/zeleznice/tt/tt-006/` |
| 3D tisky | `/3d-tisky/` |
| O nás | `/o-nas/` |

Sekce nebo měřítko se na webu zobrazí, až když obsahuje aspoň jeden zveřejněný výrobek. Sekce 3D tisky se proto objeví sama po přidání prvního výrobku.

## Jednorázové nastavení

### 1. GitHub Pages
V repozitáři **Settings → Pages**:
- **Source:** GitHub Actions
- **Custom domain:** `kutilskykoutek.cz`, po ověření DNS zapnout **Enforce HTTPS**

### 2. DNS na Wedosu
U domény kutilskykoutek.cz nastavit:

| Typ | Název | Hodnota |
|---|---|---|
| A | (prázdné) | 185.199.108.153 |
| A | (prázdné) | 185.199.109.153 |
| A | (prázdné) | 185.199.110.153 |
| A | (prázdné) | 185.199.111.153 |
| CNAME | www | namasinkytech-sudo.github.io |

Doporučeno: ověřit doménu v GitHubu (profil → Settings → Pages → Add a domain), aby ji nikdo jiný nemohl použít.

### 3. Přihlášení do administrace
1. Na GitHubu (účet s přístupem k repozitáři): **Settings → Developer settings → Personal access tokens → Fine-grained tokens → Generate new token**.
2. Repository access: jen `kutilskykoutek.cz`. Permissions: **Contents – Read and write**.
3. Na kutilskykoutek.cz/admin kliknout na **Sign In with Token** a vložit token.

Token je uložený jen v prohlížeči, kde ses přihlásil. Nikam ho nezapisuj a nikomu neposílej.

## Přidání výrobku
1. kutilskykoutek.cz/admin → **Výrobky → Nový**.
2. Vyplnit **Kód výrobku** (viz Pravidla níže), název, sekci, **měřítko** (u železnice povinné), kategorii.
3. Nahrát fotky – první fotka je hlavní. Fotky se při nahrání převedou na WebP (max. 2048 px), zmenšeniny vytvoří web sám.
4. Krátký popis (karta), popis na detailu, cenu nebo varianty. Prázdná cena = „Cena na dotaz“.
5. **Publish** – za 1–2 minuty je výrobek na webu.

## Pravidla

Pravidla hlídá `build.py`: porušení kódu výrobku web nesestaví (zůstane běžet předchozí verze), ostatní věci jen vypíše jako upozornění.

**1. Kód výrobku** (= název souboru `content/products/<kód>.json` = adresa stránky)
- Tvar `předpona-číslo`, třímístné číslo: `n-010`, `tt-009`, `h0-007`. U železnice je předpona vždy měřítko.
- **Číslování železnice:** stejné číslo = stejný výrobek ve všech měřítkách (vzorem je N: `005` je europaleta v `n-005`, `tt-005` i `h0-005`). Každé měřítko má přesto vlastní soubor, fotky a texty. Čísla bez výrobku v daném měřítku (např. `h0-003`, `h0-004`) zůstávají prázdná a použijí se, až tam výrobek vznikne. Výrobky bez protějšku v N dostaly vlastní čísla (`tt-012` kontejner stavební, `h0-013` lampa pouliční, `tt-014` kontejner na tříděný odpad).
- **Přečíslování 26. 12. 2026** (jednorázově, před spuštěním webu): 10 výrobků dostalo nový kód (H0: 003→005, 004→006, 005→013, 006→007; TT: 002→012, 003→002, 004→005, 005→006, 006→007, 007→014). Starý kód je v poli `legacy_code`; podle něj vede stará adresa ze starého webu namasinky.tech na správný nový výrobek. Od teď platí neměnnost bez výjimky.
- Další volný kód nového výrobku: `python build.py --next-id n` (vrací nejvyšší číslo ze všech měřítek + 1; stejné číslo použijte i v ostatních měřítkách, pokud výrobek v nich vznikne; počítá i s dříve smazanými výrobky, je-li dostupná historie gitu). V administraci je to nejvyšší číslo v seznamu + 1.
- Kód se **nikdy nemění a nepoužívá znovu**. Adresa stránky se po zveřejnění měnit nesmí (GitHub Pages neumí přesměrování).
- Výrobek, který už se nenabízí, **nemažte** – vypněte **Zveřejněno**. Kód zůstane obsazený.
- Nové sekce (např. litofanie) dostanou vlastní předponu (např. `lit-001`) se stejným pravidlem.

**2. Kategorie a štítky**
- Výrobek má jednu kategorii (druh výrobku): Budovy, Doplňky a rekvizity, Kolejová infrastruktura (dále Vegetace a terén, Vozidla; u 3D tisků Tematické, Užitkové).
- Osvětlení **není kategorie**, ale štítek **S osvětlením**. Dává se výrobku z jakékoli kategorie, který je osvětlený nebo se s osvětlením dodává (např. stavební buňky, pouliční lampa).
- Nové kategorie se přidávají vždy na dvou místech: `TAGS` v `build.py` a volby v `admin/config.yml`.

**3. Ceny**
- Cena je vždy konečná (nejsme plátci DPH). Větu o cenách ve vlastní patičce a u tlačítka Poptat řídí `price_notice` v `content/site.json`.
- Tři režimy: prázdná cena = „Cena na dotaz“, cena za kus (jednotka `ks`), cena za balení (jednotka `balení`, počet kusů v názvu varianty, např. „20 ks“).
- Cena nahoře (karta) a cena v jediné variantě se musí shodovat, jinak build vypíše upozornění.

**4. Pořadí** – pole `Pořadí` (`order`), menší číslo = výš. Pořadí je společné pro celý web, každé číslo jen jednou.

**5. Jazyk** – texty webu česky. Názvy souborů, složek a kódu bez diakritiky.

**6. Kontakt a prodávající** – e-mail, věta o cenách a blok **Prodávající** (jméno, IČO, adresa) jsou jen v `content/site.json` (v administraci: Nastavení webu). Blok Prodávající je prázdný; po zřízení živnosti ho vyplňte a objeví se v patičce.

**7. Fotky** – originály v `media/products/`, pojmenované `<kód>-<číslo>.jpg` (např. `n-010-1.jpg`). První fotka je hlavní.

## Náhled na vlastním počítači
Potřeba Python 3:
```
pip install -r requirements.txt
python build.py --serve
```
Web běží na http://localhost:8000.

## Přesměrování ze starého webu
`python build.py --redirects` vytvoří složku `redirect-namasinky/` se stránkami pro starý web. Každá stará adresa (např. `products/tt-006/`) přesměruje na odpovídající stránku nového webu a upozorní na přestěhování. Obsah složky se nahraje do repozitáře namasinky.tech místo současného webu, **až bude nový web spuštěný**.

## K doplnění
- Ceny výrobků s „Cena na dotaz“: stavební buňky (H0, TT, N), pouliční lampa H0, stavební kontejner TT, svodidla TT a N, europaleta N.
- Fotky: stavební buňky (H0, TT, N), pouliční lampa H0, stavební kontejner TT, europaleta N.
- Logo nové značky.
