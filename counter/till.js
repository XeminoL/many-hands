import { blankPaper, jammed, printReceipt, printStart, printStub, summary } from "./paper.js";
import { openTrail } from "./trail.js";
import { heading, readNumber } from "./words.js";

const FIRST_SHOP = "US";
const WORLD_FIGURES = 2;
const find = (id) => document.getElementById(id);
const paper = find("paper");
const drawers = new Map();
const state = { good: 0, shop: FIRST_SHOP, price: 0, earning: 0, path: [] };
let index;
let trail;

async function load(name, kind = "json") {
  if (!drawers.has(name)) {
    const wanted = fetch(`stock/${name}`).then((reply) => {
      if (!reply.ok) throw new Error(name);
      return reply[kind]();
    });
    drawers.set(name, wanted);
    wanted.catch(() => drawers.delete(name));
  }
  return drawers.get(name);
}

const shop = () => index.shops[state.shop];
const slug = (good) => good.name.toLowerCase().replace(/[^a-z]+/g, "-");

function usualPrice() {
  const amount = index.goods[state.good].euros / shop().euros;
  return Number(amount.toPrecision(WORLD_FIGURES));
}

function remember() {
  history.replaceState(null, "", `#${slug(index.goods[state.good])}/${state.shop}/${state.price}`);
}

function recall() {
  const [name, place, price] = location.hash.slice(1).split("/");
  const good = index.goods.findIndex((item) => slug(item) === name);
  const home = new Intl.Locale(navigator.language).region;
  state.good = Math.max(good, 0);
  state.shop = [place, home, FIRST_SHOP].find((code) => index.shops[code]);
  state.price = readNumber(price ?? "") > 0 ? readNumber(price) : usualPrice();
  state.earning = shop().hourlyPay;
}

function showTill() {
  find("coin").textContent = shop().currency;
  find("price").value = state.price;
  find("earning").value = state.earning;
  find("shop").value = state.shop;
  [...find("keys").querySelectorAll("button")].forEach((key, place) => key.setAttribute("aria-pressed", String(place === state.good)));
}

function complain(message, field) {
  find("trouble").textContent = message;
  for (const id of ["price", "earning"]) find(id).setAttribute("aria-invalid", String(id === field));
}

function follow(depth, supplier) {
  state.path = [...state.path.slice(0, depth), { node: supplier.node, spent: supplier.spent }];
  const kept = paper.querySelectorAll(".stub:not(.jam)");
  kept.forEach((stub, place) => place >= depth && stub.remove());
  showTrail(depth);
  paper.querySelectorAll(".stub:not(.jam)")[depth].querySelector("[aria-pressed=true]").focus({ preventScroll: true });
  paper.lastElementChild.scrollIntoView({ block: "nearest", behavior: "smooth" });
}

function showTrail(from) {
  const sale = currentSale();
  if (from === 0) {
    const makers = sale.receipt.makers.map(([node, share]) => trail.stop(node, share * sale.euros));
    paper.append(printStart(trail, makers, state.path[0]?.node, follow));
  }
  state.path.forEach(({ node, spent }, place) => {
    if (place + 1 >= from) paper.append(printStub(trail, trail.stop(node, spent), place + 1, state.path[place + 1]?.node, follow));
  });
}

let receipts;
function currentSale() {
  return {
    good: index.goods[state.good], shop: shop(), price: state.price, earning: state.earning,
    euros: state.price * shop().euros, receipt: receipts[state.good], trades: index.trades,
  };
}

async function ringUp(animate = true) {
  complain("", "");
  if (!(state.price > 0)) return complain("Type a price above zero.", "price");
  if (!(state.earning > 0)) return complain("Type what you earn in an hour.", "earning");
  const wanted = state.shop;
  paper.setAttribute("aria-busy", "true");
  try {
    const slip = await load(`${wanted}.json`);
    if (wanted !== state.shop) return undefined;
    receipts = slip;
  } catch {
    paper.replaceChildren(jammed("The numbers for this country did not load.", () => ringUp()));
    return undefined;
  }
  remember();
  state.path = [];
  const width = paper.clientWidth - 2 * parseFloat(getComputedStyle(paper).paddingLeft);
  const lines = printReceipt(currentSale(), width);
  find("said").textContent = summary(currentSale());
  lines.forEach((line, place) => line.style.setProperty("--line", place));
  paper.classList.toggle("printing", animate);
  paper.replaceChildren(...lines);
  paper.setAttribute("aria-busy", "false");
  await showBeginning(lines);
  return undefined;
}

async function showBeginning(lines) {
  paper.querySelector(".jam")?.remove();
  try {
    trail ??= openTrail(await load("suppliers.bin", "arrayBuffer"), index.regions, index.doing, index.suppliersKept);
    if (lines[0].isConnected) showTrail(0);
  } catch {
    if (lines[0].isConnected) paper.append(jammed("The supplier list did not load.", () => showBeginning(lines)));
  }
}

function fitOut() {
  const shops = Object.entries(index.shops).sort(([, a], [, b]) => heading(a.name).localeCompare(heading(b.name)));
  find("shop").replaceChildren(...shops.map(([code, { name }]) => new Option(heading(name), code)));
  find("keys").append(...index.goods.map((good, place) => {
    const key = document.createElement("button");
    key.type = "button";
    key.textContent = good.name;
    key.addEventListener("click", () => {
      state.good = place;
      state.price = usualPrice();
      showTill();
      ringUp();
    });
    return key;
  }));
  find("shop").addEventListener("change", ({ target }) => {
    state.shop = target.value;
    state.price = usualPrice();
    state.earning = shop().hourlyPay;
    showTill();
    ringUp();
  });
  for (const id of ["price", "earning"]) {
    find(id).addEventListener("input", ({ target }) => {
      state[id] = readNumber(target.value);
      ringUp(false);
    });
  }
  find("till").addEventListener("submit", (event) => event.preventDefault());
  addEventListener("hashchange", () => {
    recall();
    showTill();
    ringUp();
  });
}

async function open() {
  paper.replaceChildren(blankPaper());
  try {
    index = await load("index.json");
  } catch {
    paper.replaceChildren(jammed("The price list did not load.", open));
    return;
  }
  fitOut();
  recall();
  showTill();
  ringUp();
}

open();