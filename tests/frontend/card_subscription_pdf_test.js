// 3.39.0: the subscription PDF is a valid one-page PDF with its texts.
const fs = require("fs");
const assert = require("assert");
const src = fs.readFileSync(process.argv[2], "utf8");
const start = src.indexOf("// The PDF uses the standard Helvetica");
const end = src.indexOf("/** Hand a file to the browser. */");
global.Blob = class { constructor(parts) { this.bytes = parts[0]; } };
eval(`${src.slice(start, end)}; global.buildSubscriptionPdf = buildSubscriptionPdf;`);
const blob = global.buildSubscriptionPdf({ code: "ABB-TEST01", couple: false, holders: ["Anna Rossi"],
  items: [{ name: "Ingresso Spa", total: 10, used: 2, left: 8 }], valid_from: "2026-12-29", expires_on: "2027-12-29",
  created_at: "2026-12-29", created_by_name: "Giulia" });
const text = Buffer.from(blob.bytes).toString("latin1");
assert(text.startsWith("%PDF-1.4"));
assert(text.includes("/Count 1"));
for (const word of ["ABB-TEST01", "Anna Rossi", "Ingresso Spa", "29/12/2027", "non cedibile"]) assert(text.includes(word), word);
console.log("card_subscription_pdf_test ok");
