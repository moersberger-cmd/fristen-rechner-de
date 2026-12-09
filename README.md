# fristen-rechner-de

Abhängigkeitsfreie Rechenbibliothek (Python & JavaScript/ESM) für häufige gesetzliche Fristen und Leistungsberechnungen in Deutschland:

- **Kündigungsfristen:** Verbraucherverträge (§ 309 Nr. 9 BGB), Telekommunikation (§ 56 TKG), Wohnraummiete (§ 573c BGB inkl. 3.-Werktag-Regel) und B2B-Stichtage
- **Widerspruchs- und Einspruchsfristen:** Sozialrecht (§ 84 SGG), Verwaltungsrecht (§ 70 VwGO) und Steuerrecht (§ 355 AO) inklusive **4-Tage-Postzugangsfiktion ab 01.01.2025** (§ 37 Abs. 2 SGB X / § 122 Abs. 2 AO), 1-Jahres-Frist ohne Belehrung und Wochenend-Verschiebung (§ 193 BGB / § 26 Abs. 3 SGB X)
- **Pflegeleistungen nach SGB XI (2025/2026):** Pflegegeld (§ 37), Pflegesachleistung (§ 36), Kombinationsleistung (§ 38), Entlastungsbetrag (§ 45b, 131 €) und gemeinsamer Jahresbetrag (§ 42a, 3.539 €) für Pflegegrad 1–5

Passende Web-Anwendungen für den Alltag und kleine Betriebe:
- [VertragsHeld](https://vertragsheld.moersbergerit.de/) – Private Verträge, Fristen und Kündigungsschreiben
- [GewerbeHeld](https://gewerbeheld.moersbergerit.de/) – Geschäftsverträge, Abos und Leasing für kleine Betriebe
- [WiderspruchHeld](https://widerspruchheld.moersbergerit.de/) – Bescheide verstehen, Frist prüfen und Widerspruch vorbereiten
- [AnspruchHeld](https://anspruchheld.moersbergerit.de/) – Sozialleistungsansprüche einschätzen und Anträge vorbereiten
- [Pflegegeld-Rechner](https://pflegegeld.moersbergerit.de/) – Pflegeleistungen nach SGB XI kombinieren

*Hinweis: Rechnerische Orientierungshilfe nach den gesetzlichen Grundregeln. Gesetzliche Feiertage einzelner Bundesländer und abweichende Einzelverträge werden nicht automatisch geprüft; keine Rechtsberatung.*

## Python-Beispiel

```python
from datetime import date
from fristen_de import berechne_widerspruchsfrist, berechne_pflegeleistung, berechne_mieter_kuendigung

print(berechne_widerspruchsfrist(bescheid_datum=date(2026, 5, 4), per_post_inland=True))
print(berechne_mieter_kuendigung(zugang=date(2026, 3, 3)))
print(berechne_pflegeleistung(pflegegrad=3, sachleistung_prozent=40))
```

## JavaScript-Beispiel (ESM)

```js
import { berechneWiderspruchsfrist, berechnePflegeleistung } from "./fristen-de.mjs";

console.log(berechneWiderspruchsfrist({ bescheidDatum: "2026-05-04", perPostInland: true }));
console.log(berechnePflegeleistung({ pflegegrad: 3, sachleistungProzent: 40 }));
```

## Tests ausführen

```bash
python3 -m unittest discover -s tests
node --test tests/test_fristen.mjs
```

## Lizenz

MIT – siehe [`LICENSE`](LICENSE).
