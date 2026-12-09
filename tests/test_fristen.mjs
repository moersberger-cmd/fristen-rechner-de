import test from "node:test";
import assert from "node:assert/strict";
import { berechneWiderspruchsfrist, berechnePflegeleistung } from "../fristen-de.mjs";

test("widerspruchsfrist applies 4-day postal fiction", () => {
  const res = berechneWiderspruchsfrist({ bescheidDatum: "2026-05-04", perPostInland: true });
  assert.equal(res.bekanntgabe, "2026-05-08");
  assert.equal(res.fristende, "2026-06-08");
});

test("pflegeleistung PG 3 at 40% Sachleistung matches § 38 SGB XI", () => {
  const res = berechnePflegeleistung({ pflegegrad: 3, sachleistungProzent: 40 });
  assert.equal(res.pflegegeldEur, 359.4);
  assert.equal(res.sachleistungEur, 598.8);
  assert.equal(res.gemeinsamerJahresbetragEur, 3539);
});
