// Run: node tests/frontend/card_voucher_price_test.js custom_components/spa_booking/frontend/spa-booking-card.js
// 3.30.0: a voucher bought on the site costs what the guest paid.
"use strict";
const { loadCard, assert } = require("./card_harness");

const Card = loadCard(process.argv[2]);
const card = Object.create(Card.prototype);
const spa = { id: "spa", name: "Ingresso", price: 50, duration_min: 120, active: true };
const relax = { id: "relax", name: "Relax 60", price: 60, duration_min: 60, active: true };
card._me = { level: "admin", menus: [] };
card._lookup = { treatment: new Map([["spa", spa], ["relax", relax]]), category: new Map(), appointment: new Map() };
card._render = () => {};
card._userLevel = () => "admin";
card._data = { treatments: [spa, relax], categories: [], appointments: [], settings: {
  wp_products: [{ key: "4097:5118", name: "Relax SPA You&Me", price: 220 }],
  wp_product_map: { "4097:5118": { people: 2, treatment_ids: ["spa", "relax"], extras: ["kit"] } },
} };
card._form = { payment: {}, first_name: "", last_name: "", phone: "" };

const voucher = { code: "VALENTINA-RSYM", source: "wordpress", value: 200, wp_product_key: "4097:5118",
  recipient_name: "Valentina Rossi", people: [
    { treatment_ids: ["spa", "relax"], extras: ["kit"] }, { treatment_ids: ["spa", "relax"], extras: ["kit"] }] };
card._applyVoucher(voucher);
const rows = card._form.persons.flatMap((p) => p.treatments);
const total = Math.round(rows.reduce((a, t) => a + t.price, 0) * 100) / 100;
assert(total === 200, `paid 200, got ${total}`);
assert(rows[0].price === 45.45 && rows[1].price === 54.55, JSON.stringify(rows.map((r) => r.price)));
assert(rows.every((r) => r.package_key === "4097:5118" && r.package_group === rows[0].package_group), "one package");
assert(card._form.persons.every((p) => p.package && p.package.key === "4097:5118"), "persons carry the package");
assert(rows[0].list_price === 50 && rows[1].list_price === 60, "list kept");

// A voucher made at the desk keeps the list prices.
card._form = { payment: {}, first_name: "", last_name: "", phone: "" };
card._applyVoucher({ code: "DESK1", value: 90, people: [{ treatment_ids: ["relax"], extras: [] }] });
assert(card._form.treatments[0].price == null, "desk voucher: list price");

// Sold online, one person, no package paired: shared all the same.
card._form = { payment: {}, first_name: "", last_name: "", phone: "" };
card._applyVoucher({ code: "WEB2", source: "wordpress", value: 99, wp_product_key: "1:0", people: [{ treatment_ids: ["spa", "relax"], extras: [] }] });
const one = card._form.treatments;
assert(one[0].price + one[1].price === 99 && !one[0].package_key, JSON.stringify(one));
console.log("ok");
