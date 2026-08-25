## Català

### Limitacions conegudes

* EGL no és un emulador i no executa els jocs. Treballa amb les dades de la ROM.
* La radiografia busca **candidats probables**. Una puntuació alta vol dir que una zona té característiques interessants, no que el programa hagi descobert amb certesa què és.
* Hi haurà falsos positius. Especialment amb textos i paletes. Quan mires prou bytes, alguns acaben semblant coses que no són.
* Trobar els tiles d'una pantalla no vol dir reconstruir la pantalla. Encara poden faltar tilemaps, paletes, posicions, ordre de sprites o altres dades que només coneix el joc.
* Els gràfics comprimits, transformats o guardats en formats propietaris poden no aparèixer. Cada joc té dret a complicar-nos una mica més la vida.
* Nintendo 64 continua sent experimental. EGL reconeix alguns formats de textura i variants, però això està molt lluny de significar «suport complet de N64».
* Lynx es reconeix com a ROM i es tracta la capçalera Handy habitual, però el suport gràfic encara no es considera complet.
* Els binaris crus es poden obrir, però un `font.bin` no acostuma a portar una nota explicant què és, d'on surt i com està codificat. En aquests casos encara toca investigar.
* Els colors poden ser incorrectes fins que es trobi la paleta adequada.
* Les ROMs grans o l'anàlisi de molts formats poden necessitar una mica de paciència.
* EGL intenta evitar que perdis feina i desa còpies, però conserva igualment una ROM original neta. Sempre.

En resum: **EGL intenta reduir la feina a cegues. No pretén eliminar la investigació.**

---

## English

### Known limitations

* EGL is not an emulator and does not run games. It works directly with ROM data.
* Radiography finds **probable candidates**. A high score means an area has interesting characteristics, not that the program knows for certain what it contains.
* False positives will happen, especially with text and palettes. If you inspect enough bytes, eventually some of them will look like something they are not.
* Finding the tiles used by a screen does not mean rebuilding the screen. Tilemaps, palettes, positions, sprite order, or other game-specific data may still be missing.
* Compressed, transformed, or proprietary graphics may not appear correctly. Every game is entitled to make our lives a little more difficult.
* Nintendo 64 support remains experimental. EGL understands some texture formats and variants, but that is very far from meaning “complete N64 support”.
* Lynx ROMs are recognized and the usual Handy header is handled, but graphics support is not considered complete yet.
* Raw binaries can be opened, but a `font.bin` rarely comes with a note explaining what it is, where it came from, and how it is encoded. Some investigation is still required.
* Colors may be wrong until the correct palette is found.
* Large ROMs or scans involving many formats may require some patience.
* EGL tries to prevent accidental data loss and saves copies, but you should still keep a clean original ROM. Always.

In short: **EGL tries to reduce blind searching. It does not pretend to remove the investigation.**

---

## Latine

### Limitationes notae

* EGL aemulator non est neque ludos exsequitur. Directe cum datis ROM operatur.
* Radiographia **candidata probabilia** quaerit. Puncta alta significant zonam notas utiles habere; non significant programma certo scire quid ibi contineatur.
* Falsa positiva invenientur, praesertim inter textus et palettas. Si satis multos bytes inspicis, aliqui tandem aliquid simulabunt quod revera non sunt.
* Tegulas quibus scaena componitur invenire non idem est ac totam scaenam reficere. Tilemaps, palettae, positiones, ordo imaginum aliaque data propria ludi adhuc deesse possunt.
* Graphica compressa, transformata aut formis propriis condita recte apparere non possunt. Unicuique ludo licet vitam nostram paulo difficiliorem facere.
* Nintendo 64 adhuc experimentale est. EGL nonnullas formas texturarum earumque variantes intellegit; hoc autem longe abest a plena sustentatione N64.
* ROMs Lynx recognoscuntur et caput Handy usitatum tractatur, sed sustentatio graphica nondum plena habetur.
* Binaria cruda aperiri possunt, sed `font.bin` raro secum schedulam fert quae explicet quid sit, unde venerit aut quomodo codificatum sit. Investigatio igitur adhuc necessaria est.
* Colores falsi videri possunt donec paletta recta inveniatur.
* ROMs magnae vel analysis multarum formarum aliquantum patientiae postulare possunt.
* EGL operam dat ne mutationes casu amittantur et exemplaria servat; nihilominus ROM originalem mundam conserva. Semper.

Denique: **EGL investigationem caecam minuere conatur. Investigationem ipsam abolere non promittit.**
