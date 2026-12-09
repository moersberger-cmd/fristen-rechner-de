/**
 * Zero-dependency German statutory deadline & SGB XI care allowance calculator (ESM).
 */

export const PFLEGE_SAETZE_SGB_XI = {
  1: { pflegegeld: 0, sachleistung: 0, entlastungsbetrag: 131, jahresbetrag: 0 },
  2: { pflegegeld: 347, sachleistung: 796, entlastungsbetrag: 131, jahresbetrag: 3539 },
  3: { pflegegeld: 599, sachleistung: 1497, entlastungsbetrag: 131, jahresbetrag: 3539 },
  4: { pflegegeld: 800, sachleistung: 1859, entlastungsbetrag: 131, jahresbetrag: 3539 },
  5: { pflegegeld: 990, sachleistung: 2299, entlastungsbetrag: 131, jahresbetrag: 3539 },
};

function parseIsoDate(iso) {
  const [y, m, d] = String(iso).split("-").map(Number);
  return new Date(Date.UTC(y, m - 1, d));
}

function toIsoDate(dt) {
  return dt.toISOString().slice(0, 10);
}

function addDays(dt, days) {
  const c = new Date(dt.getTime());
  c.setUTCDate(c.getUTCDate() + days);
  return c;
}

function addMonths(dt, months) {
  const y = dt.getUTCFullYear();
  const m = dt.getUTCMonth() + months;
  const d = dt.getUTCDate();
  const targetYear = y + Math.floor(m / 12);
  const targetMonth = ((m % 12) + 12) % 12;
  const lastDay = new Date(Date.UTC(targetYear, targetMonth + 1, 0)).getUTCDate();
  return new Date(Date.UTC(targetYear, targetMonth, Math.min(d, lastDay)));
}

function shiftWeekendToMonday(dt) {
  const day = dt.getUTCDay(); // 0 Sun, 6 Sat
  if (day === 6) return addDays(dt, 2);
  if (day === 0) return addDays(dt, 1);
  return dt;
}

export function berechneWiderspruchsfrist({
  bescheidDatum,
  perPostInland = true,
  mitRechtsbehelfsbelehrung = true,
}) {
  const start = parseIsoDate(bescheidDatum);
  const bekanntgabe = shiftWeekendToMonday(perPostInland ? addDays(start, 4) : start);
  const rawEnd = addMonths(bekanntgabe, mitRechtsbehelfsbelehrung ? 1 : 12);
  const fristende = shiftWeekendToMonday(rawEnd);
  return {
    bekanntgabe: toIsoDate(bekanntgabe),
    frist: mitRechtsbehelfsbelehrung ? "1 Monat" : "1 Jahr",
    fristende: toIsoDate(fristende),
    verschobenWegenWochenende: fristende.getTime() !== rawEnd.getTime(),
  };
}

export function berechnePflegeleistung({ pflegegrad, sachleistungProzent = 0 }) {
  const s = PFLEGE_SAETZE_SGB_XI[pflegegrad];
  if (!s) throw new Error("pflegegrad must be 1..5");
  if (sachleistungProzent < 0 || sachleistungProzent > 100) {
    throw new Error("sachleistungProzent must be 0..100");
  }
  const sach = Math.round(s.sachleistung * (sachleistungProzent / 100) * 100) / 100;
  const geld = Math.round(s.pflegegeld * ((100 - sachleistungProzent) / 100) * 100) / 100;
  return {
    pflegegrad,
    sachleistungProzent,
    pflegegeldProzent: Math.round((100 - sachleistungProzent) * 100) / 100,
    sachleistungEur: sach,
    pflegegeldEur: geld,
    entlastungsbetragEur: s.entlastungsbetrag,
    gemeinsamerJahresbetragEur: s.jahresbetrag,
    gesamtMonatEur: Math.round((sach + geld + s.entlastungsbetrag) * 100) / 100,
  };
}
