// Run: node tests/frontend/card_whatsapp_test.js custom_components/spa_booking/frontend/spa-booking-card.js
// The "Collegamento WhatsApp" box: engine choice, states, QR code, link code.
"use strict";
const { loadCard, assert, byClass, all } = require("./card_harness");

const Card = loadCard(process.argv[2]);

function makeCard(status) {
  const card = Object.create(Card.prototype);
  card._busy = false;
  card._render = () => {};
  card._waStatus = status;
  card.calls = [];
  card._call = async (service, data) => { card.calls.push([service, data]); return service === "whatsapp_pair_code" ? { code: "ABCD-1234" } : {}; };
  card._service = async (service) => { card.calls.push([service]); return status; };
  card._waStartPolling = () => { card.polling = true; };
  card._waStopPolling = () => { card.polling = false; };
  return card;
}
const boxFn = (id, title) => { const { Node } = require("./card_harness"); const n = new Node("div"); n.attrs.class = "cfg-box"; n.attrs["data-id"] = id; n.appendChild(Object.assign(new Node("h3"), { _text: title })); return n; };
const buttons = (node) => all(node).filter((n) => n.tagName === "BUTTON").map((n) => n.textContent.trim());
const radios = (node) => all(node).filter((n) => n.tagName === "INPUT" && n.attrs.type === "radio");

// 2.9.0: no WAHA add-on, no engine choice.
let card = makeCard({ state: "not_linked", label: "Non collegato" });
let box = card._whatsappEngineBox(boxFn, { whatsapp_engine: "waha" });
assert(radios(box).length === 0 && !box.textContent.includes("WAHA"), "no engine choice, no WAHA");

// Not linked: link button.
card = makeCard({ state: "not_linked", label: "Non collegato" });
box = card._whatsappEngineBox(boxFn, { whatsapp_engine: "integrated" });
assert(box.textContent.includes("Non collegato"), "state shown");
assert(buttons(box).includes("Collega WhatsApp") && !buttons(box).includes("Scollega"), "not linked: Collega WhatsApp");

// Pairing: QR image, code field, polling on.
card = makeCard({ state: "pairing", label: "In attesa del collegamento", qr: "data:image/png;base64,AAAA" });
box = card._whatsappEngineBox(boxFn, { whatsapp_engine: "integrated" });
assert(all(box).some((n) => n.tagName === "IMG" && n.attrs.src === "data:image/png;base64,AAAA"), "QR code shown");
assert(buttons(box).includes("Ottieni codice") && buttons(box).includes("Nuovo codice QR"), "pairing: code and new QR buttons");
assert(card.polling === true, "pairing: state polled");

// Connected: number shown, unlink button, polling off.
card = makeCard({ state: "connected", label: "Connesso", phone: "393331234567", push_name: "Hotel" });
box = card._whatsappEngineBox(boxFn, { whatsapp_engine: "integrated" });
assert(box.textContent.includes("+393331234567 (Hotel)"), "linked number shown");
assert(buttons(box).includes("Scollega") && !buttons(box).includes("Collega WhatsApp"), "connected: Scollega");
assert(card.polling === false, "connected: no polling");

// 3.25.0: choice between the own connection and Gestione Hotel's WhatsApp.
card = makeCard({ state: "connected", label: "Connesso" });
box = card._whatsappEngineBox(boxFn, { whatsapp_engine: "integrated" });
assert(buttons(box).includes("Collegamento di Spa Booking") && buttons(box).includes("WhatsApp di Gestione Hotel"), "engine choice");
card = makeCard({ state: "connected", label: "Connesso tramite Gestione Hotel", phone: "390925992446", via: "gestione_hotel" });
box = card._whatsappEngineBox(boxFn, { whatsapp_engine: "gestione_hotel", gh_url: "http://127.0.0.1:8000", gh_key_set: true });
assert(box.textContent.includes("Connesso tramite Gestione Hotel · +390925992446"), "Gestione Hotel: state and number");
assert(!buttons(box).includes("Collega WhatsApp") && !buttons(box).includes("Scollega") && !all(box).some((n) => n.tagName === "IMG"),
  "Gestione Hotel: no QR, no link or unlink here");
assert(buttons(box).includes("Salva") && box.textContent.includes("Indirizzo di Gestione Hotel"), "Gestione Hotel: address and key");
assert(card.polling === false, "Gestione Hotel connected: no polling");

// Actions.
(async () => {
  // switching to Gestione Hotel: the form, then saving address and key
  card = makeCard({ state: "connected", label: "Connesso" });
  box = card._whatsappEngineBox(boxFn, { whatsapp_engine: "integrated" });
  await all(box).find((n) => n.tagName === "BUTTON" && n.textContent.includes("WhatsApp di Gestione Hotel")).listeners.click[0]();
  assert(card._ghForm === true && card.calls.length === 0, "choosing Gestione Hotel opens its form, nothing saved yet");
  box = card._whatsappEngineBox(boxFn, { whatsapp_engine: "integrated" });
  const inputs = all(box).filter((n) => n.tagName === "INPUT");
  inputs[0].value = "http://127.0.0.1:8000"; inputs[1].value = "ghwa_x";
  await all(box).find((n) => n.tagName === "BUTTON" && n.textContent.includes("Salva e usa Gestione Hotel")).listeners.click[0]();
  const saved = card.calls.find((c) => c[0] === "update_settings");
  assert(saved && saved[1].whatsapp_engine === "gestione_hotel" && saved[1].gh_key === "ghwa_x" && saved[1].gh_url === "http://127.0.0.1:8000",
    "address and key saved");

  card = makeCard({ state: "pairing" });
  card._waPairPhone = "333 1234567";
  await card._waPairCode();
  assert(card._waCode === "ABCD-1234", "link code requested and kept");
  card._waPairPhone = "";
  card._message = null;
  await card._waPairCode();
  assert(card._message && card._message.kind === "error", "link code needs a number");
  console.log("ALL CARD WHATSAPP TESTS PASSED");
})();
