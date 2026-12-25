// Run: node tests/frontend/card_chat_voice_test.js custom_components/spa_booking/frontend/spa-booking-card.js
// 3.32.0: Ctrl+V of a picture, voice messages.
"use strict";
const { loadCard, assert, sandbox } = require("./card_harness");

const Card = loadCard(process.argv[2]);
const card = Object.create(Card.prototype);
card._render = () => {};
card._data = { settings: {} };
card._chatKeyOf = (id) => id;

// The composer has the microphone and the hint for Ctrl+V.
const wrap = card._chatCompose("393471234567@c.us");
const text = [...wrap.walk()].map((n) => (n.attrs && (n.attrs.placeholder || n.attrs.title)) || "").join("|");
assert(text.includes("Ctrl+V") && text.includes("Registra un messaggio vocale"), text);

// The clock of a recording.
assert(card._recClock({ started: 0, stopped: 67000 }) === "1:07", card._recClock({ started: 0, stopped: 67000 }));

// A recording too short is not sent.
card._message = null;
const calls = [];
card._service = async (name, data) => { calls.push([name, data]); return {}; };
card._refreshWaChats = () => {};
card._recDone({ key: "k", send: true, chunks: [], started: 0, stopped: 500, stream: { getTracks: () => [] }, recorder: {} })
  .then(() => {
    assert(!calls.length && card._message && /corto/.test(card._message.text), JSON.stringify(card._message));
    // A voice message plays in the bubble, after «Ascolta».
    const media = card._chatMediaEl({ id: "M1", mimetype: "audio/ogg", filename: "vocale.ogg", size: 20480 });
    assert(media.textContent.includes("Ascolta"), media.textContent);
    assert(card._chatMediaEl({ id: "M1", mimetype: "audio/ogg" }) === media, "same player across redraws");
    void sandbox;
    console.log("ok");
  });
