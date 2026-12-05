// Run: node tests/frontend/card_operator_day_test.js custom_components/spa_booking/frontend/spa-booking-card.js
// 3.26.0: «Massaggi del giorno» in Notifiche › Operatrici.
"use strict";
const { loadCard, assert } = require("./card_harness");

const Card = loadCard(process.argv[2]);
const card = Object.create(Card.prototype);
card._render = () => {};
card._data = { settings: {} };
card._notifySyncSave = () => {};
const draft = { op_day_message: "Buongiorno {nome}\nmassaggi di {quando}, {data}:\n{elenco}\n{totale}", op_day_when: "eve", op_day_time: "20:00", op_day_enabled: true, op_day_skip: ["op_2"] };
const message = { id: "op_day", key: "op_day_message" };
const text = card._notifySample(message, draft);
assert(text.startsWith("Buongiorno Giulia") && text.includes("massaggi di domani, sabato 5 dicembre") && text.includes("📝"), text);
// The operators list, from the preview.
card._service = async () => ({ day: "2026-12-07", operators: [
  { operator_id: "op_1", name: "Maria", count: 3, channels: ["whatsapp"] },
  { operator_id: "op_2", name: "Giulia", count: 1, channels: ["whatsapp"] },
  { operator_id: "op_3", name: "Laura", count: 0, channels: [] }] });
card._friendlyError = (e) => String(e);
card._opDayAfter(draft, () => {});
setTimeout(() => {
  const box = card._opDayAfter(draft, () => {});
  const out = box.textContent;
  assert(out.includes("Maria") && out.includes("3 massaggi"), out);
  assert(out.includes("Giulia") && out.includes("promemoria spento"), out);
  assert(out.includes("nessun massaggio: non riceve niente"), out);
  console.log("ok");
}, 10);
