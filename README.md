# Editor Graphicus Ludorum

Editor gràfic i explorador de recursos per a ROMs clàssiques, amb interfície en català, English i Latine.

Editor Graphicus Ludorum is a graphics editor and resource explorer for classic ROMs, with Catalan, English, and Latin UI.

Editor Graphicus Ludorum est editor atque explorator opum graphicarum pro ROMs classicis, cum facie Catalana, Anglica et Latina.

> ROMs are not included. Use only files you own or are legally allowed to inspect.

---

# Català

## Ajuda molt fàcil

**No cal saber programar. No cal saber què hi ha dins d'una ROM.**

L'Editor Graphicus Ludorum serveix per **mirar, buscar, exportar i modificar dibuixos i altres pistes amagades dins de ROMs de videojocs clàssics**.

Una ROM és, simplement, el fitxer que conté les dades d'un joc.

L'eina **no executa el joc** i **no és un emulador**.

El que fa és llegir els bytes del fitxer, intentar interpretar-ne algunes zones com a gràfics i ajudar-te a trobar llocs que poden contenir tiles, fonts, textos o paletes.

Els petits blocs gràfics que utilitzen molts videojocs antics s'anomenen **tiles**.

---

## 1. Com començar

### Pas 1 — Obre el programa

A Windows, executa:

`Obrir Editor Graphicus Ludorum.bat`

A Linux o macOS, executa:

`sh obrir-editor-graphicus-ludorum.sh`

L'Editor Graphicus Ludorum s'obre directament en **mode simple**.

### Pas 2 — Carrega una ROM o un binari

Tens tres maneres principals de carregar dades:

- **Escaneja**: busca ROMs automàticament.
- **Obre ROM...**: obre directament una ROM concreta.
- **Obre binari cru...**: obre un fitxer extret, com `font.bin`, `tiles.dat` o un altre binari que no sigui una ROM completa.

Si utilitzes **Escaneja**, les ROMs trobades apareixen a la llista de l'esquerra. Selecciona'n una i prem **Carrega seleccionada**.

Si escrius carpetes al quadre **Carpetes**, l'escaneig es limita a aquelles ubicacions. Si el quadre és buit, EGL pot fer una cerca profunda del PC evitant carpetes de sistema, catxés i altres ubicacions poc útils.

### Pas 3 — Analitza la ROM

En mode simple, prem:

**Analitza aquesta ROM**

EGL farà una **radiografia automàtica** de la ROM.

Buscarà possibles:

- gràfics;
- fonts o mapes de caràcters;
- textos;
- paletes.

Els resultats apareixen en una llista amb:

- miniatura;
- offset;
- puntuació;
- tipus de pista;
- motiu pel qual aquella zona sembla interessant.

Selecciona una pista per veure'n la zona de tiles a la part inferior.

Fes **doble clic** sobre una pista per saltar directament al seu offset.

> **Per editar el que trobis, activa el mode expert.**

---

## 2. Mode simple

El **mode simple** és la pantalla de descoberta i és el mode que s'obre per defecte.

Està pensat perquè puguis començar encara que no sàpigues què és un offset, un bitplane o un format 2bpp.

El flux normal és:

**Carrega una ROM → Analitza aquesta ROM → Mira les pistes → Selecciona o fes doble clic en el que t'interessi.**

El mode simple:

- amaga els controls tècnics grossos, com el format manual, l'offset manual, les eines de paleta, les eines d'edició de tiles i la importació/exportació BIN;
- deixa visible la zona inferior de tiles perquè puguis veure ràpidament què hi ha a l'offset seleccionat;
- mostra miniatures dels resultats;
- explica per què EGL considera interessant cada pista;
- permet recórrer ràpidament els resultats amb la barra de desplaçament lateral;
- conserva la ROM i els resultats quan canvies al mode expert.

En resum:

**mode simple = trobar i entendre pistes ràpidament.**

**mode expert = editar, ajustar formats i paletes, i desar canvis còmodament.**

---

## 3. Què significa la puntuació?

La puntuació de la radiografia és un **índex heurístic**.

Una puntuació alta vol dir aproximadament:

> «Aquesta zona té característiques que fan pensar que val la pena mirar-la.»

No és un percentatge de probabilitat.

Per exemple, `0.92` **no significa** «92% de probabilitat que això sigui un sprite».

La radiografia utilitza indicis com la quantitat de tiles actius, la coherència dels pixels, l'entropia, les repeticions i altres patrons.

Els resultats són **pistes, no proves**.

Hi pot haver falsos positius, sobretot en textos i paletes.

---

## 4. Què és un tile?

Imagina un joc antic fet amb peces de LEGO.

Cada peça petita del dibuix és un **tile**.

Un personatge gran pot estar construït amb molts tiles petits.

Per exemple:

- un tile pot contenir un ull;
- un altre, una mà;
- un altre, una part del cos.

El joc uneix aquestes peces quan dibuixa la pantalla.

L'Editor Graphicus Ludorum et permet veure aquestes peces directament dins de la ROM.

---

## 5. Mode expert

El **mode expert** mostra la interfície completa.

És on pots treballar manualment amb:

- format gràfic;
- offset;
- columnes i files;
- zoom;
- ordre dels tiles;
- paletes;
- edició pixel a pixel;
- importació i exportació de tiles;
- anàlisi tècnica;
- desament de la ROM modificada.

Pots canviar entre mode simple i mode expert sense perdre la ROM carregada ni els resultats de la radiografia.

---

## 6. Format

El camp **Format** diu al programa:

> «Com he d'interpretar aquests bytes perquè semblin un dibuix?»

Cada consola pot guardar els gràfics d'una manera diferent.

Per exemple:

- Game Boy / Game Boy Color: 2bpp;
- NES: 2bpp planar;
- SNES: formats planars;
- Master System / Game Gear: 4bpp;
- Mega Drive: 4bpp;
- Game Boy Advance: 4bpp amb el seu propi ordre de nibbles;
- Nintendo 64: alguns formats CI4/CI8 i variants byte-swapped, encara experimentals.

Si tries un format incorrecte, probablement veuràs soroll.

**No passa res. No has trencat el joc.**

Simplement prova un altre format.

Els formats suggerits per EGL són punts de partida, no una garantia que tots els recursos d'una consola utilitzin aquell format.

---

## 7. Offset

L'**Offset** indica quin lloc del fitxer estàs mirant.

Pensa que la ROM és un llibre enorme.

L'offset seria el número de la pàgina.

Si canvies l'offset, mires una altra zona del fitxer.

Pots utilitzar:

- **- Pàg**
- **+ Pàg**
- **- Tile**
- **+ Tile**

per moure't per la ROM.

Si no trobes res interessant, continua avançant o utilitza les eines d'anàlisi.

---

## 8. Columnes, Files i Zoom

**Columnes** i **Files** indiquen quants tiles vols veure a la vegada.

No modifiquen la ROM.

Només canvien la manera de mostrar els gràfics a la pantalla.

**Zoom** fa els tiles més grans o més petits.

Tampoc modifica la ROM.

Només serveix perquè puguis veure millor els pixels.

---

## 9. Ordre

De vegades els gràfics existeixen, però semblen desordenats.

Això passa perquè molts jocs guarden els personatges en petites peces.

**Ordre** intenta agrupar visualment aquestes peces.

Per exemple, pot mostrar els tiles com blocs de:

- 8×16;
- 16×16;
- 24×24;
- 32×32;
- altres agrupacions disponibles.

Això pot ajudar a entendre sprites grans o personatges formats per moltes peces.

**Important:** només canvia com els veus. No reorganitza les dades originals de la ROM.

---

## 10. Paleta

Una **paleta** és el conjunt de colors utilitzat per dibuixar els tiles.

De vegades trobaràs el gràfic correcte però amb colors estranys.

Això no significa necessàriament que el gràfic estigui malament.

Pot significar simplement que encara no tens la paleta correcta.

Pots provar:

- altres colors;
- altres paletes;
- un altre offset de paleta;
- els formats de color disponibles.

La radiografia també pot proposar paletes candidates, però aquesta detecció és heurística i pot produir falsos positius.

---

## 11. Pintar un tile

L'edició es fa en **mode expert**.

La graella inferior és editable.

Pots seleccionar un color i pintar pixels.

Un traç continu amb el ratolí compta com **una sola acció** per a Desfer/Refer.

També tens eines com:

**Mirall H**  
Gira el tile horitzontalment.

**Mirall V**  
Gira el tile verticalment.

**Neteja tile**  
Omple el tile amb el color seleccionat.

**Desfer**  
Torna enrere l'última acció.

**Refer**  
Recupera una acció que havies desfet.

---

## 12. Exportar i importar tiles

Pots utilitzar:

**Exporta tile BIN**

per guardar les dades crues del tile en un fitxer.

Amb:

**Importa tile BIN**

pots tornar a introduir dades d'un tile.

Això permet modificar recursos fora del programa i tornar-los a carregar.

Vigila que les dades tinguin la mida i el format esperats.

També pots utilitzar:

**Exporta PNG**

per obtenir una imatge de la vista actual.

---

## 13. Desar la ROM

Quan hagis modificat alguna cosa, utilitza:

**Desa còpia ROM**

El programa desa una **còpia modificada**.

EGL avisa si intentes carregar una altra ROM o tancar amb canvis sense desar.

Tot i així:

**Conserva sempre una còpia neta de la ROM original.**

Si alguna cosa surt malament, podràs tornar a començar.

---

## 14. «No trobo els gràfics!»

En mode simple, utilitza:

**Analitza aquesta ROM**

Aquesta és la manera recomanada de començar.

En mode expert també tens:

**Analitza format**  
Busca zones que semblen gràfics utilitzant el format actual.

**Analitza suggerits**  
Prova diversos formats que poden tenir sentit per al sistema detectat.

**Busca zona**  
Intenta trobar una zona gràfica interessant prop de la posició actual.

L'anàlisi gràfica és multiescala: EGL pot examinar blocs de mides diferents perquè una font petita i una zona gran de sprites no tenen necessàriament la mateixa estructura.

---

## 15. Fonts, textos i mapes de caràcters

EGL pot buscar altres pistes dins de la ROM.

### Cerca fonts

**Cerca fonts** intenta trobar zones que podrien contenir lletres o conjunts de caràcters.

Per exemple:

`A B C D E F G...`

Trobar una font pot ser molt útil per investigar com guarda els textos un joc.

### Cerca textos

**Cerca textos** intenta trobar text llegible amb diverses codificacions, entre elles:

- ASCII;
- Latin-1;
- Windows-1252;
- UTF-16.

Molts jocs antics **no guarden els textos com ASCII normal**.

Poden utilitzar números, taules pròpies o codificacions especials.

En aquests casos, que el programa no trobi text **no significa que el joc no en tingui**.

Trobar la font pot ajudar a començar a descobrir quins valors corresponen a cada lletra.

---

## 16. Per què de vegades només veig soroll?

Perquè una ROM no conté només dibuixos.

També pot contenir:

- codi;
- música;
- mapes;
- dades;
- textos;
- taules;
- gràfics comprimits;
- informació pròpia del joc.

Si interpretes qualsevol d'aquestes dades com si fossin pixels, apareixerà soroll.

És completament normal.

---

## 17. I si un gràfic està comprimit?

L'Editor Graphicus Ludorum treballa principalment amb gràfics que es poden interpretar directament des de les dades de la ROM.

Alguns jocs:

- comprimeixen els gràfics;
- els transformen;
- els munten durant l'execució;
- utilitzen formats especials o tilemaps propis.

En aquests casos, els gràfics poden no aparèixer correctament.

Això **no significa necessàriament que l'eina estigui fallant**.

Significa que aquell joc necessita una investigació més específica.

---

## 18. Pot reconstruir una pantalla sencera?

No automàticament.

L'eina pot mostrar els **tiles crus** que hi ha dins de la ROM.

Però una pantalla completa pot necessitar també:

- un tilemap;
- informació de posició;
- paletes;
- sprites;
- ordre de composició;
- codi del joc.

Per tant, trobar tots els tiles d'una pantalla no significa necessàriament que l'eina sàpiga com unir-los.

---

## 19. Fitxers i portabilitat

L'aplicació és portable.

- Les exportacions van a `Export`.
- Els temporals van a `Tmp`.
- No es carrega cap carpeta per defecte.
- **Escaneja** utilitza les carpetes indicades i, si no n'hi ha, pot fer una cerca profunda.
- **Escaneig profund** força la cerca pel PC.
- **Atura** cancel·la un escaneig llarg i conserva els resultats ja trobats.
- **Obre binari cru...** permet treballar amb recursos extrets sense obligar-los a passar pel detector de ROMs.
- L'aplicació no envia dades a internet.

---

## 20. Connectors i estructura del projecte

EGL separa progressivament la lògica específica de cada sistema en connectors perquè cada consola es pugui revisar i provar de manera independent.

- `editor_graphicus_ludorum.py` conté la interfície i el flux principal.
- `connectors/formats.py` conté els formats de tiles.
- `connectors/systems.py` conté extensions, formats suggerits, offsets de dades i detecció de sistemes.
- `connectors/base.py` defineix la interfície base per als connectors.
- `tests/` conté proves automàtiques.
- `docs/RADIOGRAPHY_QA.md` recull proves manuals de la radiografia i falsos positius coneguts.

Entre altres correccions, GBA 4bpp i Mega Drive 4bpp estan separats perquè utilitzen un ordre de nibbles diferent. També hi ha tractament específic per a la capçalera Handy habitual de Lynx i formats experimentals CI4/CI8 de Nintendo 64.

---

## 21. Validació

Pots executar les proves amb:

```bash
python -m unittest discover -s tests
```

Les proves automàtiques cobreixen, entre altres coses:

- decode ↔ encode dels formats definits;
- vectors binaris coneguts per diversos sistemes;
- valors coneguts de paletes;
- offsets de capçalera;
- obrir → modificar → desfer → refer → desar → reobrir;
- ROM buida;
- ROM truncada;
- offset final;
- binaris crus;
- excepcions de connectors sense fer caure l'aplicació.

La radiografia també s'ha comprovat manualment amb ROMs de Game Boy, NES, Master System, SNES, Game Boy Advance i Nintendo 64.

Consulta:

`docs/RADIOGRAPHY_QA.md`

La radiografia, la cerca de fonts, la cerca de textos i la detecció de paletes continuen sent **heurístiques**.

Nintendo 64, Lynx com a format gràfic complet, els binaris crus sense context i els recursos comprimits o amb tilemaps propietaris continuen sent **experimentals o parcials**.

---

## 22. Resum per a persones amb pressa

### Si només vols trobar coses

1. Obre EGL.
2. Carrega una ROM.
3. Deixa el **mode simple**.
4. Prem **Analitza aquesta ROM**.
5. Mira les miniatures i els motius.
6. Selecciona o fes doble clic en una pista.
7. Mira els tiles de la zona trobada.

### Si vols editar

1. Troba primer la zona que t'interessa.
2. Activa **Mode expert**.
3. Ajusta format, offset, ordre o paleta si cal.
4. Edita els pixels.
5. Utilitza **Desa còpia ROM**.
6. Prova la còpia modificada en un emulador compatible.

I sobretot:

**No tinguis por del hexadecimal.**

`0x15000` només significa:

> «Estic mirant aquesta posició del fitxer.»

No és màgia.

---

## Limitacions conegudes

- EGL no és un emulador i no executa ROMs.
- No tots els formats gràfics propietaris es poden interpretar o descomprimir automàticament.
- Trobar tiles no implica reconstruir automàticament una pantalla.
- Una puntuació alta és una pista, no una certesa ni una probabilitat estadística.
- La radiografia pot produir falsos positius, especialment en textos i paletes.
- Nintendo 64 continua sent experimental.
- Lynx es reconeix i se'n tracta la capçalera Handy habitual, però el suport gràfic no es considera complet.
- Els binaris crus sense context poden requerir investigació manual.
- Els colors poden ser incorrectes fins que es trobi la paleta adequada.
- Les ROMs grans o l'anàlisi de molts formats poden requerir una mica de paciència.
- Conserva sempre una còpia neta de la ROM original.

---

# English

## Very Easy Help

**You do not need to know programming. You do not need to understand what is inside a ROM.**

Editor Graphicus Ludorum lets you **inspect, search, export, and modify graphics and other clues hidden inside classic videogame ROMs**.

A ROM is simply the file containing a game's data.

The tool **does not run the game** and **is not an emulator**.

It reads bytes, tries to interpret some areas as graphics, and helps you locate regions that may contain tiles, fonts, text, or palettes.

The small graphic blocks used by many old games are called **tiles**.

---

## 1. Getting started

### Step 1 — Open the program

On Windows, run:

`Obrir Editor Graphicus Ludorum.bat`

On Linux or macOS, run:

`sh obrir-editor-graphicus-ludorum.sh`

Editor Graphicus Ludorum opens directly in **simple mode**.

### Step 2 — Load a ROM or binary

There are three main ways to load data:

- **Scan**: searches for ROMs automatically.
- **Open ROM...**: opens one specific ROM directly.
- **Open raw binary...**: opens an extracted file such as `font.bin`, `tiles.dat`, or another binary that is not a complete ROM.

If you use **Scan**, the ROMs found appear in the list on the left. Select one and press **Load selected**.

If you enter folders in the **Folders** box, the scan is limited to those locations. If the box is empty, EGL can perform a deeper PC scan while skipping system folders, caches, and other low-value locations.

### Step 3 — Analyze the ROM

In simple mode, press:

**Analyze this ROM**

EGL will create an automatic **ROM radiography**.

It searches for probable:

- graphics;
- fonts or character maps;
- text;
- palettes.

Results are shown in a list containing:

- thumbnail;
- offset;
- score;
- hint type;
- reason why the area looks interesting.

Select a hint to display its tile area below.

**Double-click** a hint to jump directly to its offset.

> **To edit what you find, enable expert mode.**

---

## 2. Simple mode

**Simple mode** is the discovery screen and the default mode when EGL starts.

It is designed so that you can begin even if you do not know what an offset, bitplane, or 2bpp format is.

The normal workflow is:

**Load a ROM → Analyze this ROM → Review the hints → Select or double-click what interests you.**

Simple mode:

- hides the large technical controls such as manual format, manual offset, palette tools, tile editing tools, and BIN import/export;
- keeps the lower tile view visible so you can quickly inspect the selected area;
- displays thumbnails for results;
- explains why EGL considers each result interesting;
- provides a side scrollbar for quickly moving through the results;
- keeps the ROM and analysis results when you switch to expert mode.

In short:

**simple mode = find and understand clues quickly.**

**expert mode = edit, adjust formats and palettes, and save changes comfortably.**

---

## 3. What does the score mean?

The radiography score is a **heuristic ranking value**.

A high score roughly means:

> “This area has characteristics that make it worth inspecting.”

It is not a probability percentage.

For example, `0.92` **does not mean** “there is a 92% chance this is a sprite.”

Radiography uses clues such as the number of active tiles, pixel coherence, entropy, repetition, and other patterns.

Results are **hints, not proof**.

False positives can occur, especially with text and palettes.

---

## 4. What is a tile?

Imagine an old videogame built from LEGO pieces.

Each small piece of the image is a **tile**.

A large character can be made from many small tiles.

For example:

- one tile may contain an eye;
- another may contain a hand;
- another may contain part of the body.

The game joins these pieces when drawing the screen.

Editor Graphicus Ludorum lets you inspect these pieces directly inside the ROM.

---

## 5. Expert mode

**Expert mode** exposes the complete interface.

This is where you can work manually with:

- graphic format;
- offset;
- columns and rows;
- zoom;
- tile order;
- palettes;
- pixel-by-pixel editing;
- tile import/export;
- technical analysis;
- saving the modified ROM.

You can switch between simple and expert mode without losing the loaded ROM or the radiography results.

---

## 6. Format

The **Format** field tells the program:

> “How should I interpret these bytes so they look like a picture?”

Different systems may store graphics differently.

For example:

- Game Boy / Game Boy Color: 2bpp;
- NES: planar 2bpp;
- SNES: planar formats;
- Master System / Game Gear: 4bpp;
- Mega Drive: 4bpp;
- Game Boy Advance: 4bpp with its own nibble order;
- Nintendo 64: some CI4/CI8 formats and byte-swapped variants, still experimental.

If you choose the wrong format, you will probably see noise.

**Nothing is broken.**

Just try another format.

Formats suggested by EGL are starting points, not a guarantee that every resource on a system uses that format.

---

## 7. Offset

The **Offset** tells you which position in the file you are viewing.

Imagine the ROM as a huge book.

The offset is like the page number.

Change the offset and you inspect another area of the file.

You can use:

- **- Page**
- **+ Page**
- **- Tile**
- **+ Tile**

to move through the ROM.

If you cannot find anything interesting, keep moving or use the analysis tools.

---

## 8. Columns, Rows, and Zoom

**Columns** and **Rows** control how many tiles are displayed at once.

They do not modify the ROM.

They only change the way graphics are shown on screen.

**Zoom** makes tiles larger or smaller.

It does not modify the ROM either.

It simply helps you see pixels more clearly.

---

## 9. Order

Sometimes the correct graphics are present but look scrambled.

This happens because many games store characters as several small pieces.

**Order** changes how these pieces are visually grouped.

For example, tiles may be displayed as:

- 8×16;
- 16×16;
- 24×24;
- 32×32;
- other available arrangements.

This can make large sprites or characters built from many pieces easier to understand.

**Important:** this changes only how you see the tiles. It does not rearrange the original ROM data.

---

## 10. Palette

A **palette** is the set of colors used to draw tiles.

Sometimes you will find the correct graphic but the colors look strange.

That does not necessarily mean the graphic is wrong.

It may simply mean you have not found the correct palette yet.

You can try:

- different colors;
- different palettes;
- another palette offset;
- the available color formats.

Radiography can also suggest palette candidates, but palette detection is heuristic and may produce false positives.

---

## 11. Painting a tile

Editing is done in **expert mode**.

The lower tile grid is editable.

Choose a color and paint pixels.

One continuous mouse stroke counts as **one action** for Undo/Redo.

You also have tools such as:

**Flip H**  
Flips the selected tile horizontally.

**Flip V**  
Flips the selected tile vertically.

**Clear tile**  
Fills the tile with the selected color.

**Undo**  
Moves the last action backward.

**Redo**  
Restores an action that was undone.

---

## 12. Exporting and importing tiles

Use:

**Export tile BIN**

to save the raw data of a tile.

Use:

**Import tile BIN**

to put tile data back into the editor.

This allows you to modify resources outside the application and import them again.

Make sure the data has the expected size and format.

You can also use:

**Export PNG**

to save the current view as an image.

---

## 13. Saving the ROM

After modifying something, use:

**Save ROM copy**

The program saves a **modified copy**.

EGL warns you if you try to load another ROM or close the application with unsaved changes.

Even so:

**Always keep a clean copy of the original ROM.**

If something goes wrong, you can start again.

---

## 14. “I cannot find the graphics!”

In simple mode, use:

**Analyze this ROM**

This is the recommended starting point.

Expert mode also provides:

**Scan format**  
Searches for graphic-looking areas using the current format.

**Scan suggested**  
Tries several formats that may make sense for the detected system.

**Find area**  
Looks for an interesting graphic area near the current position.

Graphics analysis is multiscale: EGL can inspect blocks of different sizes because a small font and a large sprite area do not necessarily have the same structure.

---

## 15. Fonts, text, and character maps

EGL can search for other clues inside the ROM.

### Find fonts

**Find fonts** looks for areas that may contain letters or character sets.

For example:

`A B C D E F G...`

Finding a font can be very useful when investigating how a game stores text.

### Find text

**Find text** looks for readable strings using several encodings, including:

- ASCII;
- Latin-1;
- Windows-1252;
- UTF-16.

Many old games **do not store text as plain ASCII**.

They may use numbers, custom tables, or special encodings.

If the program finds no readable text, **that does not mean the game contains no text**.

Finding the font may help you work out which values correspond to which letters.

---

## 16. Why do I sometimes see only noise?

Because a ROM does not contain only pictures.

It may also contain:

- program code;
- music;
- maps;
- data;
- text;
- tables;
- compressed graphics;
- game-specific information.

If you interpret any of these things as pixels, you will see noise.

That is completely normal.

---

## 17. What if the graphics are compressed?

Editor Graphicus Ludorum mainly works with graphics that can be interpreted directly from ROM data.

Some games:

- compress graphics;
- transform them;
- build them while the game is running;
- use special formats or proprietary tilemaps.

In those cases, the graphics may not appear correctly.

That **does not necessarily mean the tool is broken**.

It means that particular game requires more specific investigation.

---

## 18. Can it rebuild a complete game screen?

Not automatically.

The tool can display the **raw tiles** stored inside a ROM.

But a complete screen may also require:

- a tilemap;
- position information;
- palettes;
- sprites;
- composition order;
- game code.

So finding all the tiles from a screen does not automatically tell the tool how those tiles should be assembled.

---

## 19. Files and portability

The application is portable.

- Exports go to `Export`.
- Temporary files go to `Tmp`.
- No folder is loaded by default.
- **Scan** uses the folders you provide and, when none are provided, can perform a deeper PC search.
- **Deep scan** forces the PC-wide search.
- **Stop** cancels a long scan and keeps the results already found.
- **Open raw binary...** allows extracted resources to be opened without forcing them through ROM detection.
- The application does not send data to the internet.

---

## 20. Connectors and project structure

EGL progressively separates system-specific logic into connectors so each console can be reviewed and tested independently.

- `editor_graphicus_ludorum.py` contains the interface and main workflow.
- `connectors/formats.py` contains tile formats.
- `connectors/systems.py` contains extensions, suggested formats, data offsets, and system detection.
- `connectors/base.py` defines the base connector interface.
- `tests/` contains automated tests.
- `docs/RADIOGRAPHY_QA.md` records manual radiography tests and known false positives.

Among other fixes, GBA 4bpp and Mega Drive 4bpp are separate because they use different nibble orders. There is also specific handling for the usual Lynx Handy header and experimental Nintendo 64 CI4/CI8 formats.

---

## 21. Validation

Run the tests with:

```bash
python -m unittest discover -s tests
```

Automated tests cover, among other things:

- decode ↔ encode for defined formats;
- known binary vectors for several systems;
- known palette values;
- header offsets;
- open → edit → undo → redo → save → reopen;
- empty ROMs;
- truncated ROMs;
- final offsets;
- raw binaries;
- connector exceptions without crashing the application.

Radiography has also been checked manually with Game Boy, NES, Master System, SNES, Game Boy Advance, and Nintendo 64 ROMs.

See:

`docs/RADIOGRAPHY_QA.md`

Radiography, font search, text search, and palette detection remain **heuristic**.

Nintendo 64, Lynx as a fully solved graphics format, raw binaries without context, and compressed or proprietary-tilemap resources remain **experimental or partial**.

---

## 22. Super-short version

### If you only want to find things

1. Open EGL.
2. Load a ROM.
3. Stay in **simple mode**.
4. Press **Analyze this ROM**.
5. Review the thumbnails and reasons.
6. Select or double-click a hint.
7. Inspect the tiles from the selected area.

### If you want to edit

1. Find the area that interests you.
2. Enable **Expert mode**.
3. Adjust format, offset, order, or palette if necessary.
4. Edit the pixels.
5. Use **Save ROM copy**.
6. Test the modified copy in a compatible emulator.

And most importantly:

**Do not be afraid of hexadecimal numbers.**

`0x15000` simply means:

> “I am looking at this position inside the file.”

It is not magic.

---

## Known limitations

- EGL is not an emulator and does not run ROMs.
- Not every proprietary graphics format can be interpreted or decompressed automatically.
- Finding tiles does not automatically rebuild a full screen.
- A high score is a hint, not certainty or a statistical probability.
- Radiography may produce false positives, especially for text and palettes.
- Nintendo 64 support remains experimental.
- Lynx ROMs are recognized and the usual Handy header is handled, but graphics support is not considered complete.
- Raw binaries without context may require manual investigation.
- Colors may be wrong until the correct palette is found.
- Large ROMs or multi-format analysis may require some patience.
- Always keep a clean copy of the original ROM.

---

# Latine

## Auxilium facillimum

**Neque artem programmandi scire debes, neque quid intra ROM lateat intellegere.**

Editor Graphicus Ludorum te sinit **graphica aliasque pistas intra ROMs ludorum classicorum conditas inspicere, quaerere, exportare atque mutare**.

ROM simpliciter est fasciculus qui data ludi continet.

Instrumentum **ludum non exsequitur** neque **aemulator est**.

Bytes legit, nonnullas regiones velut graphica interpretari conatur, atque te adiuvat ut loca invenias quae tegulas, fontes, textus aut palettas continere possint.

Parvi greges graphici quibus multi ludi antiqui utuntur **tegulae** (*tiles*) vocantur.

---

## 1. Quomodo incipias

### Gradus 1 — Programma aperi

In Windows, exsequere:

`Obrir Editor Graphicus Ludorum.bat`

In Linux aut macOS, exsequere:

`sh obrir-editor-graphicus-ludorum.sh`

Editor Graphicus Ludorum statim in **modo simplici** aperitur.

### Gradus 2 — ROM aut binarium onera

Tres viae principales sunt:

- **Perlustra**: ROMs automatice quaerit.
- **Aperi ROM...**: unam ROM directe aperit.
- **Aperi binarium crudum...**: fasciculum extractum aperit, ut `font.bin`, `tiles.dat`, vel aliud binarium quod ROM integra non est.

Si **Perlustra** uteris, ROMs inventae in indice sinistro apparebunt. Unam elige et preme **Electam onera**.

Si plicas in arca **Plicae** scribis, perlustratio ad eas tantum regiones restringitur. Si arca vacua est, EGL investigationem latiorem computatri facere potest, plicas systematis, caches aliaque loca parum utilia praeteriens.

### Gradus 3 — ROM examina

In modo simplici preme:

**Hanc ROM perlustra**

EGL **radiographiam ROM automaticam** faciet.

Quaeret probabilia:

- graphica;
- fontes aut mappas characterum;
- textus;
- palettas.

Eventus in indice ostenduntur cum:

- imagine parva;
- offset;
- punctis;
- genere indicii;
- causa cur regio utilis videatur.

Indicium elige ut zonam tegularum infra videas.

Indicium **bis preme** ut directe ad eius offset salias.

> **Ut quae inveneris mutare possis, modum peritum activa.**

---

## 2. Modus simplex

**Modus simplex** est pagina inventionis atque modus qui initio aperitur.

Ita factus est ut incipere possis etiam si quid sit offset, bitplane aut forma 2bpp nondum scias.

Cursus communis est:

**ROM onera → Hanc ROM perlustra → Indicia inspice → Quod tibi utile est elige aut bis preme.**

Modus simplex:

- magna instrumenta technica abscondit, sicut formam manualem, offset manuale, instrumenta palettae, instrumenta mutationis tegularum et importationem/exportationem BIN;
- visum inferiorem tegularum relinquit ut zonam electam statim inspicere possis;
- imagines parvas eventuum ostendit;
- causam ostendit cur EGL quodque indicium utile putet;
- vecte laterali te per eventus celeriter movere sinit;
- ROM et eventus analysis servat cum ad modum peritum transis.

Breviter:

**modus simplex = indicia celeriter invenire et intellegere.**

**modus peritus = mutare, formas et palettas componere, mutationesque commode servare.**

---

## 3. Quid puncta significant?

Puncta radiographiae sunt **index heuristicus**.

Puncta alta fere significant:

> «Haec regio notas habet propter quas eam inspicere utile est.»

Probabilitas mathematica non sunt.

Exempli gratia, `0.92` **non significat** «92% probabilitatis hoc sprite esse».

Radiographia indicia ut tegulas activas, cohaerentiam pixelorum, entropiam, repetitiones aliaque exemplaria considerat.

Eventus sunt **indicia, non probationes**.

Falsa positiva inveniri possunt, praesertim inter textus et palettas.

---

## 4. Quid est tegula?

Finge ludum antiquum ex parvis partibus LEGO constructum.

Unaquaeque parva pars imaginis est **tegula** (*tile*).

Persona maior ex multis parvis tegulis componi potest.

Exempli gratia:

- una tegula oculum continere potest;
- altera manum;
- altera partem corporis.

Ludus has partes coniungit cum imaginem in monitorio pingit.

Editor Graphicus Ludorum has partes directe intra ROM inspicere sinit.

---

## 5. Modus peritus

**Modus peritus** faciem plenam ostendit.

Hic manu operari potes cum:

- forma graphica;
- offset;
- columnis et ordinibus;
- amplificatione;
- ordine tegularum;
- palettis;
- mutatione pixelorum;
- importatione et exportatione tegularum;
- analysi technica;
- servando exemplari ROM mutato.

Inter modum simplicem et modum peritum transire potes sine ROM onerata aut eventibus radiographiae amissis.

---

## 6. Forma

Campus **Forma** programma docet:

> «Quomodo hos bytes interpretari debeo ut imaginem repraesentent?»

Diversa systemata graphica diversis modis servare possunt.

Exempli gratia:

- Game Boy / Game Boy Color: 2bpp;
- NES: 2bpp planare;
- SNES: formae planares;
- Master System / Game Gear: 4bpp;
- Mega Drive: 4bpp;
- Game Boy Advance: 4bpp proprio ordine nibblorum;
- Nintendo 64: nonnullae formae CI4/CI8 et variantes byte-swapped, adhuc experimentales.

Si formam falsam elegeris, probabiliter strepitum videbis.

**Nihil fractum est.**

Aliam formam simpliciter experire.

Formae ab EGL suasae initia investigationis sunt, non promissio omnia cuiusque systematis data eadem forma uti.

---

## 7. Offset

**Offset** locum intra fasciculum quem nunc inspicis indicat.

Finge ROM librum ingentem esse.

Offset quasi numerus paginae est.

Si offset mutas, aliam regionem fasciculi inspicis.

Uti potes:

- **- Pagina**
- **+ Pagina**
- **- Tegula**
- **+ Tegula**

ut per ROM moveas.

Si nihil utile reperis, pergere vel instrumenta analysis adhibere potes.

---

## 8. Columnae, Ordines et Amplificatio

**Columnae** et **Ordines** determinant quot tegulae simul ostendantur.

ROM non mutant.

Solum modum quo graphica in monitorio disponuntur mutant.

**Amplificatio** tegulas maiores vel minores facit.

ROM quoque non mutat.

Tantum adiuvat ut pixels clarius videas.

---

## 9. Ordo

Interdum graphica recta adsunt, sed confusa videntur.

Hoc fit quia multi ludi personas in parvis partibus servant.

**Ordo** mutat quomodo hae partes visu congregentur.

Exempli gratia:

- 8×16;
- 16×16;
- 24×24;
- 32×32;
- aliae dispositiones praesto positae.

Hoc sprites maiores vel personas ex multis partibus compositas intellegere facilius potest.

**Nota bene:** tantum modum videndi mutat. Data originalia ROM non ordinat neque transfert.

---

## 10. Paletta

**Paletta** est collectio colorum quibus tegulae pinguntur.

Interdum graphica recta invenies, sed colores insolitos videbis.

Hoc non necessario significat graphica falsa esse.

Fortasse paletta recta nondum inventa est.

Experiri potes:

- alios colores;
- alias palettas;
- alium offset palettae;
- formas colorum praesto positas.

Radiographia quoque palettas candidatas suadere potest, sed haec detectio heuristica est atque falsa positiva gignere potest.

---

## 11. Tegulam pingere

Mutatio fit in **modo perito**.

Craticula inferior mutari potest.

Colorem elige et pixels pinge.

Unus tractus continuus muris pro **una actione** in Reverte/Itera numeratur.

Instrumenta quoque habes:

**Speculum H**  
Tegulam horizontaliter convertit.

**Speculum V**  
Tegulam verticaliter convertit.

**Munda tegulam**  
Tegulam colore electo implet.

**Reverte**  
Actionem ultimam revocat.

**Itera**  
Actionem revocatam restituit.

---

## 12. Tegulas exportare et importare

Utere:

**Exporta tegulam BIN**

ut data cruda tegulae in fasciculo serves.

Utere:

**Importa tegulam BIN**

ut data tegulae rursus in editorem inferas.

Hoc permittit ut res extra programma modifies et postea denuo importes.

Cura ut data magnitudinem et formam exspectatam habeant.

Etiam uti potes:

**Exporta PNG**

ut visum praesentem ut imaginem serves.

---

## 13. ROM servare

Postquam aliquid mutaveris, utere:

**Serva exemplar ROM**

Programma **exemplar mutatum** servat.

EGL te monet si aliam ROM onerare aut applicationem claudere conaris dum mutationes nondum servatae sunt.

Nihilominus:

**Exemplar mundum ROM originalis semper conserva.**

Si quid male ceciderit, denuo incipere poteris.

---

## 14. «Graphica invenire non possum!»

In modo simplici utere:

**Hanc ROM perlustra**

Haec est via initio commendata.

In modo perito etiam habes:

**Perlustra formam**  
Regiones graphicas probabiles forma praesenti quaerit.

**Perlustra suasas**  
Plures formas quae systemati detecto convenire possint temptat.

**Inveni zonam**  
Zonam graphicam utilem prope locum praesentem quaerit.

Analysis graphica multis magnitudinibus fit: EGL greges diversae amplitudinis examinare potest, quia fons parvus et regio magna spritorum eandem structuram habere non debent.

---

## 15. Fontes, textus et mappae characterum

EGL alias pistas intra ROM quaerere potest.

### Fontes quaerere

**Inveni fontes** regiones quaerit quae litteras aut collectiones characterum continere possint.

Exempli gratia:

`A B C D E F G...`

Fontem invenire valde utile esse potest ad investigandum quomodo ludus textus servet.

### Textus quaerere

**Inveni textus** textus legibiles pluribus codificationibus quaerit, inter quas:

- ASCII;
- Latin-1;
- Windows-1252;
- UTF-16.

Multi ludi antiqui **textus suos non servant ut ASCII simplex**.

Numeris, tabulis propriis aut codificationibus specialibus uti possunt.

Si programma textum legibilem non invenit, **hoc non significat ludum textu carere**.

Fontem invenire potest adiuvare ut paulatim intellegas qui valores quibus litteris respondeant.

---

## 16. Cur interdum tantum strepitum video?

Quia ROM non solum graphica continet.

Continere etiam potest:

- codicem;
- musicam;
- mappas;
- data;
- textus;
- tabulas;
- graphica compressa;
- informationem propriam ludi.

Si quidlibet horum quasi pixels interpretaris, strepitus apparebit.

Hoc omnino normale est.

---

## 17. Quid si graphica compressa sunt?

Editor Graphicus Ludorum maxime cum graphicis laborat quae directe ex datis ROM interpretari possunt.

Nonnulli ludi:

- graphica comprimunt;
- ea transformant;
- ea dum ludus exsequitur componunt;
- formas speciales aut tilemaps proprias utuntur.

His in casibus graphica recte apparere non possunt.

Hoc **non necessario significat instrumentum deficere**.

Significat illum ludum investigatione magis speciali egere.

---

## 18. Potestne totam scaenam reconstruere?

Non automatice.

Instrumentum **tegulas crudas** intra ROM conditas ostendere potest.

Sed tota scaena etiam requirere potest:

- tilemap;
- informationem positionis;
- palettas;
- sprites;
- ordinem compositionis;
- codicem ludi.

Itaque omnes tegulas alicuius scaenae invenire non significat instrumentum statim scire quomodo eas inter se componat.

---

## 19. Fascicula et portabilitas

Applicatio portabilis est.

- Exportata in `Export` servantur.
- Temporaria in `Tmp` servantur.
- Nulla plica initio oneratur.
- **Perlustra** plicas indicatas utitur et, si nullae indicantur, investigationem latiorem computatri facere potest.
- **Perlustratio profunda** investigationem totius computatri cogit.
- **Siste** longam perlustrationem intermittit et iam inventa servat.
- **Aperi binarium crudum...** res extractas aperire sinit sine necessitate ut detector ROM eas agnoscat.
- Applicatio data ad interrete non mittit.

---

## 20. Connectores et structura projecti

EGL logicam cuiusque systematis paulatim in connectores separat, ut unaquaeque consola seorsum examinari et probari possit.

- `editor_graphicus_ludorum.py` faciem et cursum principalem continet.
- `connectors/formats.py` formas tegularum continet.
- `connectors/systems.py` extensiones, formas suasas, offsets datorum et detectionem systematum continet.
- `connectors/base.py` faciem basalem connectorum definit.
- `tests/` probationes automatas continet.
- `docs/RADIOGRAPHY_QA.md` probationes manuales radiographiae et falsa positiva nota continet.

Inter alias correctiones, GBA 4bpp et Mega Drive 4bpp separata sunt quia diverso ordine nibblorum utuntur. Etiam caput Handy Lynx usitatum tractatur et formae Nintendo 64 CI4/CI8 experimentales adsunt.

---

## 21. Validatio

Probationes exsequi potes:

```bash
python -m unittest discover -s tests
```

Probationes automatae, inter alia, examinant:

- decode ↔ encode formarum definitarum;
- vectores binarios notos plurium systematum;
- valores palettarum notos;
- offsets capitum;
- aperire → mutare → revertere → iterare → servare → rursus aperire;
- ROM vacuam;
- ROM truncatam;
- offset finalem;
- binaria cruda;
- exceptiones connectorum sine applicatione collapsa.

Radiographia etiam manualiter cum ROMs Game Boy, NES, Master System, SNES, Game Boy Advance et Nintendo 64 probata est.

Vide:

`docs/RADIOGRAPHY_QA.md`

Radiographia, inquisitio fontium, inquisitio textuum et detectio palettarum adhuc **heuristicae** sunt.

Nintendo 64, Lynx ut forma graphica perfecte soluta, binaria cruda sine contextu et res compressae aut tilemaps propriae adhuc **experimentalia vel partialia** sunt.

---

## 22. Compendium brevissimum

### Si tantum res invenire vis

1. EGL aperi.
2. ROM onera.
3. In **modo simplici** mane.
4. Preme **Hanc ROM perlustra**.
5. Imagines parvas causasque inspice.
6. Indicium elige aut bis preme.
7. Tegulas regionis electae inspice.

### Si mutare vis

1. Regionem utilem primum inveni.
2. **Modum peritum** activa.
3. Formam, offset, ordinem aut palettam, si opus est, compone.
4. Pixels muta.
5. Utere **Serva exemplar ROM**.
6. Exemplar mutatum in aemulatore compatibili experire.

Et ante omnia:

**Numeros hexadecimales ne timeas.**

`0x15000` simpliciter significat:

> «Hunc locum intra fasciculum nunc inspicio.»

Magia non est.

---

## Limitationes notae

- EGL aemulator non est neque ROMs exsequitur.
- Non omnes formae graphicae propriae automatice interpretari aut decomprimi possunt.
- Tegulas invenire non significat totam scaenam automatice reconstruere.
- Puncta alta indicium sunt, non certitudo neque probabilitas statistica.
- Radiographia falsa positiva producere potest, praesertim inter textus et palettas.
- Nintendo 64 adhuc experimentale est.
- ROMs Lynx recognoscuntur et caput Handy usitatum tractatur, sed sustentatio graphica nondum plena habetur.
- Binaria cruda sine contextu investigationem manualem requirere possunt.
- Colores falsi esse possunt donec paletta recta inveniatur.
- ROMs magnae aut analysis multarum formarum aliquantum patientiae postulare possunt.
- Exemplar mundum ROM originalis semper conserva.

---

## Copyright i llicència / Copyright and license / Copyright et licentia

Copyright (c) 2026 Júlia Rosell Saldaña.

El codi es publica sota la llicència MIT. Consulta `LICENSE`.

The code is released under the MIT License. See `LICENSE`.

Codex sub Licentia MIT publicatur. Vide `LICENSE`.

Aquest projecte no inclou ROMs, BIOS, pedaços comercials ni contingut de videojocs amb copyright.

This project does not include ROMs, BIOS files, commercial patches, or copyrighted game content.

Hoc projectum ROMs, BIOS, correctiones commerciales aut contentum ludorum iure auctoris protectum non includit.

---

Ut alii vivant ❤️