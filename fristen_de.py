"""Zero-dependency German statutory deadline & SGB XI care allowance calculator.

Web apps:
  - https://vertragsheld.moersbergerit.de/
  - https://gewerbeheld.moersbergerit.de/
  - https://widerspruchheld.moersbergerit.de/
  - https://anspruchheld.moersbergerit.de/
  - https://pflegegeld.moersbergerit.de/
"""
from __future__ import annotations

import calendar
from datetime import date, timedelta
from typing import Any

PFLEGE_SAETZE_SGB_XI: dict[int, dict[str, int]] = {
    1: {"pflegegeld": 0, "sachleistung": 0, "entlastungsbetrag": 131, "jahresbetrag": 0},
    2: {"pflegegeld": 347, "sachleistung": 796, "entlastungsbetrag": 131, "jahresbetrag": 3539},
    3: {"pflegegeld": 599, "sachleistung": 1497, "entlastungsbetrag": 131, "jahresbetrag": 3539},
    4: {"pflegegeld": 800, "sachleistung": 1859, "entlastungsbetrag": 131, "jahresbetrag": 3539},
    5: {"pflegegeld": 990, "sachleistung": 2299, "entlastungsbetrag": 131, "jahresbetrag": 3539},
}


def _add_months(d: date, months: int) -> date:
    m0 = d.month - 1 + months
    year = d.year + m0 // 12
    month = m0 % 12 + 1
    last_day = calendar.monthrange(year, month)[1]
    return date(year, month, min(d.day, last_day))


def _month_end(year: int, month: int) -> date:
    return date(year, month, calendar.monthrange(year, month)[1])


def _shift_weekend_to_monday(d: date) -> date:
    if d.weekday() == 5:  # Saturday
        return d + timedelta(days=2)
    if d.weekday() == 6:  # Sunday
        return d + timedelta(days=1)
    return d


def berechne_widerspruchsfrist(
    *,
    bescheid_datum: date,
    per_post_inland: bool = True,
    mit_rechtsbehelfsbelehrung: bool = True,
) -> dict[str, Any]:
    """Calculate German appeal deadline (1 month / 1 year) including 4-day postal fiction (since 2025-01-01)."""
    bekanntgabe = bescheid_datum + timedelta(days=4) if per_post_inland else bescheid_datum
    bekanntgabe = _shift_weekend_to_monday(bekanntgabe)

    if mit_rechtsbehelfsbelehrung:
        raw_end = _add_months(bekanntgabe, 1)
        frist_text = "1 Monat"
    else:
        raw_end = _add_months(bekanntgabe, 12)
        frist_text = "1 Jahr (fehlende/fehlerhafte Rechtsbehelfsbelehrung)"

    fristende = _shift_weekend_to_monday(raw_end)
    return {
        "bekanntgabe": bekanntgabe.isoformat(),
        "frist": frist_text,
        "fristende": fristende.isoformat(),
        "verschoben_wegen_wochenende": fristende != raw_end,
    }


def berechne_mieter_kuendigung(*, zugang: date) -> dict[str, Any]:
    """Calculate earliest termination date for residential lease by tenant (§ 573c Abs. 1 BGB, 3rd workday rule)."""
    # Count workdays Mon-Sat in the month of receipt (ignoring regional public holidays)
    workdays = 0
    third_workday = 1
    for day in range(1, 10):
        if date(zugang.year, zugang.month, day).weekday() < 6:  # Mon..Sat
            workdays += 1
            if workdays == 3:
                third_workday = day
                break

    months_ahead = 2 if zugang.day <= third_workday else 3
    target = _add_months(date(zugang.year, zugang.month, 1), months_ahead)
    ende = _month_end(target.year, target.month)
    return {
        "zugang": zugang.isoformat(),
        "dritter_werktag_monat": date(zugang.year, zugang.month, third_workday).isoformat(),
        "monat_zaehlt_mit": zugang.day <= third_workday,
        "vertragsende": ende.isoformat(),
        "rechtsgrundlage": "§ 573c Abs. 1 BGB",
    }


def berechne_kuendigungsstichtag(*, vertragsende: date, frist_tage: int | None = None, frist_monate: int = 1) -> str:
    """Latest cancellation receipt date for fixed-term / B2B / consumer contracts."""
    if frist_tage is not None:
        return (vertragsende - timedelta(days=frist_tage)).isoformat()
    return _add_months(vertragsende, -frist_monate).isoformat()


def berechne_pflegeleistung(*, pflegegrad: int, sachleistung_prozent: float = 0.0) -> dict[str, Any]:
    """Calculate SGB XI monthly & annual benefits including combined benefit (§ 38 SGB XI)."""
    if pflegegrad not in PFLEGE_SAETZE_SGB_XI:
        raise ValueError("pflegegrad must be an integer between 1 and 5")
    if not (0.0 <= sachleistung_prozent <= 100.0):
        raise ValueError("sachleistung_prozent must be between 0 and 100")

    s = PFLEGE_SAETZE_SGB_XI[pflegegrad]
    anteil_sach = sachleistung_prozent / 100.0
    anteil_geld = 1.0 - anteil_sach
    sach_eur = round(s["sachleistung"] * anteil_sach, 2)
    geld_eur = round(s["pflegegeld"] * anteil_geld, 2)
    return {
        "pflegegrad": pflegegrad,
        "sachleistung_prozent": sachleistung_prozent,
        "pflegegeld_prozent": round(anteil_geld * 100, 2),
        "sachleistung_eur": sach_eur,
        "pflegegeld_eur": geld_eur,
        "entlastungsbetrag_eur": s["entlastungsbetrag"],
        "gemeinsamer_jahresbetrag_eur": s["jahresbetrag"],
        "gesamt_monat_eur": round(sach_eur + geld_eur + s["entlastungsbetrag"], 2),
    }
