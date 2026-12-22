# Liplezen met AI: een proef op Nederlandse politici

I tested whether GPT-6.3 Astra can lip-read Dutch, using 11 silent 12-second clips of politicians in the Dutch parliament. With images the model did no better than when it guessed without any images: about 1 in 20 content words was right either way. This repo has the code, prompts, raw answers, real text and scores, but no video.

- Video: [Ik liet AI liplezen bij Nederlandse politici. Dit maakte het ervan](https://youtu.be/-SIAD-ejZlQ)
- Kanaal: [Reasoning Trace](https://www.youtube.com/@reasoningtrace)

> **Let op.** In `runs/` en `results/` staan zinnen die het model verzon. De politici hebben die zinnen niet gezegd. Overal staat de echte tekst erbij. Haal een verzonnen zin nooit los uit deze repo.

## De vraag

In december 2026 gingen filmpjes rond waarin GPT-6.3 Astra van OpenAI zou liplezen. Kan het dat ook in het Nederlands, bij mensen van wie precies vastligt wat ze zeiden?

## De opzet

- **Beeld:** het Kamerdebat "De ontstane politieke situatie" van 17 november 2026.
- **Fragmenten:** 11 stukjes van 12 seconden zonder geluid, met één spreker groot in beeld. Tien zijn door een script gekozen, één begin (Wilders) met het oog.
- **Wat het model zag:** per fragment 150 uitsneden van het gezicht, in zes rasters van 5 bij 5. In proef 2 en 3 ook één volledig beeld. Geen echte video.
- **Wat er echt is gezegd:** Whisper op het geluid, nagelopen met het verslag van de Tweede Kamer. Zeven fouten van Whisper zijn verbeterd.

| Proef | Code | Wat het model kreeg |
|---|---|---|
| 1. Gokken zonder beeld (nul-lijn) | `C0_guess` | alleen naam, partij en debat; alles invullen |
| 2. Beeld plus context | `C1_context` | beeld, naam, partij en debat; gaten mogen |
| 3. Beeld plus context, alles invullen | `C1_forced` | hetzelfde, maar zonder gaten |
| 4. Alleen beeld | `C2_blind` | beeld, zonder naam of onderwerp; alles invullen |

De nul-lijn is nodig omdat je ook zonder te kijken woorden goed hebt. Wie gokt op "de", "het" en "dat" raakt altijd wel iets.

Per proef gaf het model één antwoord op elk fragment, samen 44 antwoorden.

## De uitslag

| Proef | Woorden goed | Inhoudswoorden goed | Fout per 100 woorden (mediaan) | Zekerheid volgens het model |
|---|---|---|---|---|
| Gokken zonder beeld | 7,5% | 5,0% | 93,8 | 1,4% |
| Beeld plus context | 8,8% | 4,4% | 94,3 | 9,7% |
| Beeld plus context, alles invullen | 9,7% | 5,6% | 95,1 | 5,4% |
| Alleen beeld | 7,5% | 3,9% | 95,0 | 7,2% |

Inhoudswoorden zijn woorden zonder lidwoorden, voorzetsels en andere veelgebruikte woorden. De lijst staat in `scripts/score.py`. Het gaat om kleine aantallen: 7 tot 10 goede inhoudswoorden per proef, op 180.

**Betekenis.** Een tweede AI-model, van een andere maker, gaf elk antwoord een cijfer van 0 (niets klopt) tot 3 (de strekking klopt). Geen van de 44 antwoorden kreeg een 3. Drie kregen een 2, alle drie met beeld. De rest kreeg 0 of 1. Dit was dus geen menselijke jury, en ze wist bij elk antwoord uit welke proef het kwam. Zie `results/jury.json`.

**Twee voorbeelden, uit de proef met alleen beeld**

| Spreker | Echt gezegd | VERZONNEN DOOR HET MODEL, niet gezegd |
|---|---|---|
| Yeşilgöz | "Dus ik ben het helemaal eens met mevrouw Bikker" | "Volgens mij is het op dit moment heel erg de vraag of we het daar wel over eens zijn." |
| Paternotte | "een heel belangrijk handwerk voor wat je met die begrotingen vervolgens kan doen" | "En die vraag wil ik ook maar gelijk stellen aan minister-president Schoof." |

## Wat je hieruit mag concluderen

Wel:

- Op deze 11 fragmenten las GPT-6.3 Astra geen bruikbare tekst.
- Met beeld deed het niet beter dan gokken zonder beeld.
- Moest het alles invullen, dan verzon het zinnen die klinken als de politicus.
- Het model gaf zelf aan dat het nauwelijks zeker was.

Niet:

- "AI kan geen Nederlands liplezen." Dit is één model, op één manier gebruikt.
- "Beeld helpt helemaal niets." Er is een vaag spoor. Bij één fragment van Jetten kwam samenwerken of samenwerking terug in alle drie de proeven met beeld, en nooit bij gokken. In een husselproef past een antwoord met beeld iets beter bij het eigen fragment dan bij een ander. De laagste p was 0,024 op acht toetsen, en dat is te zwak om iets te bewijzen.
- "Statistisch bewezen." Daarvoor zijn 11 fragmenten te weinig.
- Iets over Engels, andere modellen, echte video-invoer of een model dat zelf liplees-software installeert. Dat is niet getest.

Verder goed om te weten: het is één debat met één soort camerabeeld. Bij "alleen beeld" stond de naam er niet bij, maar bekende gezichten zijn te herkennen. En de maatstaf stond niet vooraf openbaar vast.

## Wat er misging

**De telfout.** De eerste telling gaf te weinig goede woorden. Bij een gelijke stand koos het script niet de uitlijning met de meeste treffers. De tabel hierboven is de verbeterde telling.

| Proef | Woorden goed, eerst | Woorden goed, verbeterd |
|---|---|---|
| Gokken zonder beeld | 7,0% | 7,5% |
| Beeld plus context | 8,4% | 8,8% |
| Beeld plus context, alles invullen | 7,7% | 9,7% |
| Alleen beeld | 6,2% | 7,5% |

**De tijdverschuiving.** Deze fout kwam pas aan het licht bij het klaarmaken van deze repo, na de video. Debat Direct levert beeld en geluid als twee losse stromen, en die beginnen niet tegelijk. Daardoor schoof de echte tekst een stukje op ten opzichte van het beeld: 0,3 seconde bij vier fragmenten, 1,3 tot 1,4 seconde bij vijf, en 2,5 seconde bij de twee van Jetten. Aan de randen telden dus woorden mee die niet in beeld waren, en ontbraken woorden die dat wel waren. Met de juiste tekst wordt het dit:

| Proef | Woorden goed | Inhoudswoorden goed | Fout per 100 woorden (mediaan) |
|---|---|---|---|
| Gokken zonder beeld | 7,4% | 5,0% | 94,0 |
| Beeld plus context | 9,8% | 5,0% | 90,9 |
| Beeld plus context, alles invullen | 9,4% | 5,0% | 95,1 |
| Alleen beeld | 8,7% | 3,3% | 93,2 |

De conclusie blijft gelijk: op inhoudswoorden wint beeld nergens van gokken. Over alle woorden samen ligt beeld in beide tabellen gelijk of iets hoger, maar dat verschil is klein en zit vooral in woorden als "dat" en "we". De video gebruikt de eerste tabel. De antwoorden van het model veranderen hier niet door, alleen de tekst waarmee je ze vergelijkt. De jury is niet opnieuw gedaan.

**De mislukte vijfde proef.** In `C3_agent` kreeg het model de stille video en mocht het zelf gereedschap draaien. De beveiligde werkmap blokkeerde dat. Van de vier pogingen liepen er twee vast, gaf er één een lege tekst en gaf er één een antwoord. Deze proef telt niet mee en de antwoorden staan niet in de repo.

**Niet meegeteld** is ook één proefrun vooraf, omdat die nog met eigen instellingen draaide.

## Controleren zonder AI

Je hebt alleen Python nodig, geen extra pakketten.

```
python scripts/score.py
python scripts/score.py --gelijkgezet
python scripts/shuffle.py
```

De eerste regel geeft de uitslagtabel, de tweede de tabel met de juiste tijden, de derde de husselproef.

## Zelf nadoen

Nodig: Python 3.10 of nieuwer, ffmpeg, `pip install opencv-python numpy`, en de Codex CLI met een ChatGPT-account.

1. `python scripts/download.py` haalt de vensters van 90 seconden op bij Debat Direct, samen zo'n 600 MB.
2. `python scripts/cut_clips.py` knipt de fragmenten en maakt de rasters.
3. Zet de map `runs/` opzij, anders slaat het script alles over.
4. `python scripts/run_astra.py C0_guess,C1_context,C1_forced,C2_blind` doet 44 modelaanroepen op jouw account.
5. `python scripts/score.py` telt.

Je antwoorden zullen anders zijn dan de mijne, want het model geeft niet elke keer hetzelfde.

| Instelling | Waarde |
|---|---|
| Model | `gpt-6.3-astra` |
| Programma | Codex CLI 0.177.3, `codex exec` |
| Denkniveau | high |
| Zoeken op het web | uit |
| Eigen instellingen en plugins | uit (`--ignore-user-config`) |
| Werkmap | leeg, alleen lezen |
| Datum | 17 december 2026 |

In geen van de 44 runs gebruikte het model gereedschap, het web of bestanden. Een overzicht van de logs staat in `runs/logboek.csv`.

Wil je zelf fragmenten kiezen, gebruik dan `transcribe.py` en `select_clips.py`.

## De bron van het debat

Tweede Kamer, plenair debat "De ontstane politieke situatie", 17 november 2026, 17:02 tot 00:55.

- Beeld: [Debat Direct](https://debatdirect.tweedekamer.nl), zoek op datum en titel.
- Tekst: [verslag van de vergadering](https://www.tweedekamer.nl/kamerstukken/plenaire_verslagen/detail/2026-2027/25). Ik gebruikte de ongecorrigeerde versie.

| Fragment | Spreker | Tijd (Nederlandse tijd) |
|---|---|---|
| `klaver_a` | Jesse Klaver | 17:09:47 tot 17:09:59 |
| `paternotte_a` | Jan Paternotte | 17:29:47 tot 17:29:59 |
| `paternotte_b` | Jan Paternotte | 17:47:11 tot 17:47:23 |
| `wilders_a` | Geert Wilders | 19:04:03 tot 19:04:15 |
| `brekelmans_a` | Ruben Brekelmans | 21:03:31 tot 21:03:43 |
| `brekelmans_b` | Ruben Brekelmans | 21:43:01 tot 21:43:13 |
| `bontenbal_b` | Henri Bontenbal | 23:06:07 tot 23:06:19 |
| `jetten_a` | Rob Jetten | 23:18:22 tot 23:18:34 |
| `jetten_b` | Rob Jetten | 00:01:23 tot 00:01:35 (18 nov) |
| `yesilgoz_a` | Dilan Yeşilgöz | 00:25:50 tot 00:26:02 (18 nov) |
| `yesilgoz_b` | Dilan Yeşilgöz | 00:34:11 tot 00:34:23 (18 nov) |

De echte tekst per fragment staat in `data/fragmenten.json`: `truth` is de opname zoals gebruikt in de proef, `truth_gelijkgezet` de tekst die precies bij het beeld hoort, en `verslag` de passage uit het verslag, met wat tekst eromheen. Het verslag is licht geredigeerd en wijkt daarom soms af van de opname.

**Waarom er geen beeld in staat.** Het beeld is van de Tweede Kamer. Haal het zelf op en lees eerst de [voorwaarden](https://www.tweedekamer.nl/sites/default/files/atoms/files/licentievoorwaarden_audiovisueel_materiaal_tweede_kamer.pdf). Daarin staat onder meer dat je de bron noemt, het beeld niet commercieel gebruikt of verdraait, en ruw materiaal binnen een maand weggooit.

## Wat staat waar

| Map | Inhoud |
|---|---|
| `scripts/` | ophalen, knippen, model aanroepen, tellen, husselproef |
| `prompts/` | de letterlijke prompts, met `{spreker}` en `{partij}` als invulplek |
| `data/fragmenten.json` | tijden, echte tekst en passage uit het verslag |
| `runs/` | de 44 antwoorden van het model; `let_op` en `echt_gezegd` (de tekst uit de eerste tabel) zijn er later bij gezet |
| `results/` | `summary.json`, `scores.csv`, `jury.json`, en de telling met de juiste tijden |

## Licentie

De code valt onder MIT, zie `LICENSE`. Het debatbeeld en het verslag zijn van de Tweede Kamer der Staten-Generaal en vallen daar niet onder.
