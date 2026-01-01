import { drawTally, pickUnit } from "./tally.js";
import { capital, heading, money, time } from "./words.js";

const PLACES_PAID = 4;

function make(tag, className, ...inside) {
  const element = document.createElement(tag);
  if (className) element.className = className;
  element.append(...inside);
  return element;
}

function row(left, right, className = "") {
  return make("div", `row ${className}`.trim(), make("span", "", left), make("span", "", right));
}

function people(line, sale, unit, width) {
  const [place, hours, pay, trades] = line;
  const wage = money(pay / hours / sale.shop.euros, sale.shop.currency);
  const work = trades.map((trade) => sale.trades[trade].toLowerCase()).join(", ");
  return make("div", "people",
    row(heading(place), time(hours * sale.euros)),
    drawTally(hours * sale.euros, unit, width),
    ...(work ? [make("p", "small", work)] : []),
    make("p", "small", `Wages come to ${wage} an hour`));
}

function moneyRows(sale) {
  const { receipt, price, shop } = sale;
  const show = (share) => money(share * price, shop.currency);
  const paid = [...receipt.lines].sort((a, b) => b[2] - a[2]).slice(0, PLACES_PAID);
  const elsewhere = receipt.pay - paid.reduce((sum, line) => sum + line[2], 0);
  return [
    ...paid.map((line) => row(`Wages in ${line[0]}`, show(line[2]))),
    row("Wages everywhere else", show(elsewhere)),
    row("Owners, and people who work for themselves", show(receipt.owners)),
    row(receipt.tax < 0 ? "Taxes, less subsidies" : "Taxes", show(receipt.tax)),
    row("Total", money(price, shop.currency), "sum"),
  ];
}

export function summary({ good, shop, price, receipt, euros }) {
  return `${good.name}, ${money(price, shop.currency)} in ${shop.name}: ${time(receipt.hours * euros)} of work.`;
}

export function printReceipt(sale, width) {
  const { good, shop, price, receipt, euros, earning } = sale;
  const hours = receipt.hours * euros;
  const mine = price / earning;
  const unit = pickUnit(Math.max(hours, mine));
  const [restHours, restPay, restCount] = receipt.others;
  return [
    make("h2", "", row(good.name, money(price, shop.currency))),
    make("p", "small", `Bought in ${shop.name}. Worked out from the average for ${good.countedAs}.`),
    make("p", "total", `${time(hours)} of work`),
    make("div", "mine",
      row("You work for it", time(mine)),
      drawTally(mine, unit, width)),
    make("p", "small", `One stroke is ${unit.name}.`),
    make("h2", "", "Who worked on it"),
    ...receipt.lines.map((line) => people(line, sale, unit, width)),
    ...(restCount > 0 ? [people([`${restCount} more places`, restHours, restPay, []], sale, unit, width)] : []),
    make("h2", "", "Where your money went"),
    ...moneyRows(sale),
  ];
}

export function printStub(trail, stop, depth, chosen, follow) {
  const { place, doing } = trail.describe(stop.node);
  const button = (supplier) => {
    const about = trail.describe(supplier.node);
    const element = make("button", "", make("span", "", `${capital(about.doing)}, ${about.place}`), make("span", "", time(supplier.hours)));
    element.type = "button";
    element.setAttribute("aria-pressed", String(supplier.node === chosen));
    element.addEventListener("click", () => follow(depth, supplier));
    return element;
  };
  return make("section", "stub",
    make("h2", "", `${capital(doing)}, ${place}`),
    row("Work done right here", time(stop.here)),
    make("p", "small", "and in what they had to buy:"),
    ...stop.next.filter((supplier) => supplier.hours > 0).map(button),
    row("Everything else they buy", time(stop.unlisted)));
}

export function printStart(trail, makers, chosen, follow) {
  const buttons = makers.map((maker) => {
    const about = trail.describe(maker.node);
    const element = make("button", "", make("span", "", `${capital(about.doing)}, ${about.place}`), make("span", "", time(maker.hours)));
    element.type = "button";
    element.setAttribute("aria-pressed", String(maker.node === chosen));
    element.addEventListener("click", () => follow(0, maker));
    return element;
  });
  return make("section", "stub",
    make("h2", "", "Follow the work back"),
    make("p", "small", "Your money first goes to these. Tap one to see who they depend on."),
    ...buttons);
}

export function blankPaper() {
  return make("div", "blank", ...Array.from({ length: 12 }, () => make("span", "")));
}

export function jammed(message, retry) {
  const again = make("button", "", "Try again");
  again.type = "button";
  again.addEventListener("click", retry);
  return make("div", "stub jam", make("h2", "", "Paper jam"), make("p", "", message), again);
}