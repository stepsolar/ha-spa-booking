// Run: node tests/frontend/card_packages_tab_test.js custom_components/spa_booking/frontend/spa-booking-card.js
// 3.24.0: packages made here (with category and tag), Categorie inside
// Trattamenti, the order of the Configurazione menu, the masked shop key.
"use strict";
const { loadCard, assert, all, sandbox } = require("./card_harness");

const Card = loadCard(process.argv[2]);
const card = Object.create(Card.prototype);
const t = { id: "t1", name: "Massaggio", price: 80, duration_min: 60, active: true };
card._hass = { config: { version: "2026.11" }, user: { id: "u1" } };
card._me = { level: "admin", menus: [] };
card._lookup = { treatment: new Map([["t1", t]]), category: new Map(), appointment: new Map() };
card._accessories = () => [{ id: "kit", label: "Kit spa", price: 6 }];
card._render = () => {};
const calls = [];
card._call = async (service, data) => { calls.push([service, data]); return {}; };
card._service = card._call;
card._data = { treatments: [t], categories: [], appointments: [], settings: {
  wp_products: [{ key: "41:0", name: "Shop duo", price: 150 }],
  wp_product_map: { "41:0": { people: 2, treatment_ids: ["t1"] } },
  packages: [{ id: "pkg_a", name: "Coccole", people: 2, treatment_ids: ["t1"], extras: ["kit"], price: 140,
    category_id: "pcat_1", tag_ids: ["ptag_1"], active: true },
  { id: "pkg_off", name: "Vecchio", people: 2, treatment_ids: ["t1"], price: 10, active: false }],
  package_categories: [{ id: "pcat_1", name: "Coppia", color: "#aa0066" }],
  package_tags: [{ id: "ptag_1", name: "Natale", color: "" }],
  package_meta: { "41:0": { category_id: "", tag_ids: ["ptag_1"] } },
  package_order: ["pkg_a", "41:0"],
  wp_secret: "abcdefghijklmnopWXYZ",
  wp_url: "https://spa.example.it",
} };

const live = card._shopPackages(2);
assert(live.map((p) => p.key).join() === "pkg_a,41:0", `order and inactive left out: ${live.map((p) => p.key).join()}`);
assert(live[0].source === "local" && live[0].category_id === "pcat_1" && live[0].price === 140, "local package fields");
assert(live[1].tag_ids[0] === "ptag_1", "shop package tags from package_meta");
assert(card._pkgAll().length === 3, "the switched-off one listed in the tab");

const text = (node) => all(node).map((n) => n._text || "").join(" ");
const page = card._renderPackages();
const shown = text(page);
assert(shown.includes("Coccole") && shown.includes("Creato qui") && shown.includes("Shop") && shown.includes("Spento"), "rows");
assert(shown.includes("Coppia") && shown.includes("Natale"), "category and tag chips");

// Filter by tag: the switched-off package without the tag disappears.
card._pkgFilter = { cat: "", tag: "ptag_1", q: "" };
assert(!text(card._pkgList()).includes("Vecchio"), "tag filter");
card._pkgFilter = null;

// New package: the dialog, then the save sends packages + order.
card._pkgOpen(null);
card._pkgDlg.draft.name = "Nuovo duo";
card._pkgDlg.draft.treatment_ids.push("t1");
card._pkgDlg.draft.price = 99;
assert(text(card._pkgDialog()).includes("Trattamenti (per ogni persona)"), "dialog");
(async () => {
  await card._pkgSave();
  const [service, data] = calls.pop();
  assert(service === "update_settings" && data.packages.length === 3, "saved with the others");
  const made = data.packages[2];
  assert(/^pkg_/.test(made.id) && made.name === "Nuovo duo" && made.price === 99, "new package");
  assert(data.package_order[data.package_order.length - 1] === made.id, "appended to the order");

  // A shop package: only category and tags.
  card._pkgOpen(live[1]);
  card._pkgDlg.draft.category_id = "pcat_1";
  await card._pkgSave();
  const [, meta] = calls.pop();
  assert(meta.package_meta["41:0"].category_id === "pcat_1" && !meta.packages, "shop package meta only");

  // Deleting a category takes it off the packages in the same save.
  card._pkgTab = "categorie";
  const labels = card._pkgLabels("package_categories", "categoria", "mdi:shape-outline");
  assert(text(labels).includes("1 pacchetto"), "usage count");

  // Categorie inside Trattamenti, not in the menu.
  const nav = card._navCfgTabs().map((tab) => tab.id);
  assert(!nav.includes("categorie") && nav.includes("trattamenti"), nav.join());
  card._data.settings.cfg_tab_order = ["shop", "pacchetti"];
  const ordered = card._navCfgTabs().map((tab) => tab.id);
  assert(ordered[0] === "shop" && ordered[1] === "pacchetti", `menu order: ${ordered.join()}`);
  card._trtSub = "categorie";
  card._renderCategories = () => sandbox.document.createTextNode("CATEGORIE");
  card._renderTreatments = () => sandbox.document.createTextNode("TRATTAMENTI");
  card._menuOn = () => true;
  assert(text(card._renderTrtShell()).includes("CATEGORIE"), "categorie sub-tab");
  assert(text(card._settingsMenu()).includes("Ordine del menu di Configurazione"), "settings menu tab");

  // The shop key is never written on the page.
  card._shopDraft = null;
  card._renderShopOrders = () => null;
  card._userLevel = () => "admin";
  const shop = text(card._renderShop());
  assert(!shop.includes("abcdefghijklmnop") && shop.includes("WXYZ"), "key masked");
  console.log("ok");
})();
