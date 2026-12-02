// Run: node tests/frontend/card_extras_once_test.js custom_components/spa_booking/frontend/spa-booking-card.js
// 3.24.2: a person's accessory is paid once per booking (PZ95Q: 360 → 330).
"use strict";
const { loadCard, assert } = require("./card_harness");

const Card = loadCard(process.argv[2]);
const card = Object.create(Card.prototype);
const appts = [];
[0, 1, 2].forEach((p) => {
  appts.push({ id: `s${p}`, batch_id: "b", person: p, treatment_id: "spa", start: "2027-01-03T15:00:00+00:00", price: 40, extras: ["drink"], status: "pending" });
  appts.push({ id: `m${p}`, batch_id: "b", person: p, treatment_id: "relax", start: "2027-01-03T17:00:00+00:00", price: 60, extras: ["drink"], status: "pending" });
});
card._data = { appointments: appts, settings: { accessories: [{ id: "drink", label: "Drink", price: 10 }] } };
card._lookup = { treatment: new Map([["spa", { price: 50 }], ["relax", { price: 70 }]]) };
card._accessory = (id) => card._data.settings.accessories.find((a) => a.id === id);
const total = appts.reduce((sum, a) => { const b = card._lineBreakdown(a); return sum + b.price + b.extras; }, 0);
assert(total === 330, `total ${total}`);
assert(card._lineBreakdown(appts[0]).extras === 10 && card._lineBreakdown(appts[1]).extras === 0, "drink on the first");
appts[0].status = "cancelled";
assert(card._lineBreakdown(appts[1]).extras === 10, "first cancelled: the next pays");

// One-person packages made here are in the menu; the shop's are not.
card._shopPackages = () => [
  { key: "pkg_relax", people: 1, source: "local" }, { key: "9:0", people: 1, source: "shop" }, { key: "41:0", people: 2, source: "shop" }];
assert(card._menuPackages().map((p) => p.key).join() === "pkg_relax,41:0", card._menuPackages().map((p) => p.key).join());
console.log("ok");
