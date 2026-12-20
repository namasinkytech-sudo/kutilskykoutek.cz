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
2. Vyplnit název, sekci, **měřítko** (u železnice povinné), kategorie.
3. Nahrát fotky – první fotka je hlavní. Fotky se při nahrání převedou na WebP (max. 2048 px), zmenšeniny vytvoří web sám.
4. Krátký popis (karta), popis na detailu, cenu nebo varianty. Prázdná cena = „Cena na dotaz“.
5. **Publish** – za 1–2 minuty je výrobek na webu.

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
