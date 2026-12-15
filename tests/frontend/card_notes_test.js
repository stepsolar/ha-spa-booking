// Run: node tests/frontend/card_notes_test.js custom_components/spa_booking/frontend/spa-booking-card.js
// 3.29.0: the masseuse's note and the reception's; «Elimina per tutti».
"use strict";
const { loadCard, assert, sandbox } = require("./card_harness");

const Card = loadCard(process.argv[2]);
const card = Object.create(Card.prototype);
card._render = () => {};
card._data = { settings: {} };
let level = "admin";
card._userLevel = () => level;

// The desk writes both notes; each goes in its own field.
const draft = { notes: "paga in camera", operator_notes: "schiena delicata" };
let box = card._notesFields(draft);
let text = box.textContent;
assert(text.includes("Note per l'operatrice") && text.includes("Note reception (riservate)"), text);
assert(text.includes("schiena delicata") && text.includes("paga in camera"), text);
const areas = [...box.walk()].filter((n) => n.tagName === "TEXTAREA");
assert(areas.length === 2, "two textareas");
areas[0].listeners.input[0]({ target: { value: "olio neutro" } });
areas[1].listeners.input[0]({ target: { value: "arriva tardi" } });
assert(draft.operator_notes === "olio neutro" && draft.notes === "arriva tardi", JSON.stringify(draft));

// A masseuse logged in the card writes only hers.
level = "therapist";
box = card._notesFields({ notes: "", operator_notes: "" });
text = box.textContent;
assert(text.includes("Note per l'operatrice") && !text.includes("Note reception"), text);
level = "admin";

// «Elimina per tutti»: only what Spa Booking sent, with an id, within 2 days.
const now = Date.now();
const iso = (ms) => new Date(ms).toISOString();
assert(card._chatCanDelete({ dir: "out", ids: ["x"], at: iso(now - 3600e3) }), "fresh");
assert(!card._chatCanDelete({ dir: "out", ids: ["x"], at: iso(now - 49 * 3600e3) }), "too old");
assert(!card._chatCanDelete({ dir: "out", ids: [], at: iso(now) }), "no id");
assert(!card._chatCanDelete({ dir: "in", ids: ["x"], at: iso(now) }), "received");
assert(!card._chatCanDelete({ dir: "out", ids: ["x"], at: iso(now), deleted_at: iso(now) }), "deleted");

card._waTime = () => "11:05";
const bubble = card._chatBubble({ dir: "out", ids: ["x"], at: iso(now), text: "Ciao", by: "Stefano" }, "39333@c.us");
assert([...bubble.walk()].some((n) => n.tagName === "BUTTON" && n.attrs.title === "Elimina per tutti"), "trash button");
const gone = card._chatBubble({ dir: "out", ids: ["x"], at: iso(now), text: "Ciao", by: "Stefano",
  deleted_at: iso(now), deleted_by: "Laura" }, "39333@c.us");
assert(gone.textContent.includes("Eliminato per tutti da Laura") && !([...gone.walk()].some((n) => n.tagName === "BUTTON")), gone.textContent);

// The service is called with the first id and the message is marked.
const calls = [];
const msg = { dir: "out", ids: ["true_39333@c.us_AAA", "true_39333@c.us_BBB"], at: iso(now), text: "Sbagliato" };
card._call = async (service, data) => { calls.push([service, data]); return { deleted: true, message: { deleted_at: iso(now), deleted_by: "Stefano" } }; };
card._refreshWaChats = () => {};
sandbox.confirm = () => true;
card._deleteChatMessage("39333@c.us", msg).then(() => {
  assert(calls.length === 1 && calls[0][0] === "delete_whatsapp_message"
    && calls[0][1].message_id === "true_39333@c.us_AAA" && calls[0][1].chat_id === "39333@c.us", JSON.stringify(calls));
  assert(msg.deleted_by === "Stefano" && card._message.text.includes("eliminato"), JSON.stringify(msg));
  console.log("ok");
});
