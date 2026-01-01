const LONG_CURRENCIES = new Set(["JPY", "KRW", "IDR", "HUF"]);
const MINUTES = 60;

export function money(amount, currency) {
  const digits = LONG_CURRENCIES.has(currency) || Math.abs(amount) >= 1000 ? 0 : 2;
  return new Intl.NumberFormat("en", {
    style: "currency", currency, minimumFractionDigits: digits, maximumFractionDigits: digits,
  }).format(amount);
}

function count(amount, unit) {
  const digits = amount < 10 && unit === "hour" ? 1 : 0;
  const shown = Number(amount.toFixed(digits));
  return `${shown.toLocaleString("en")} ${unit}${shown === 1 ? "" : "s"}`;
}

export function time(hours) {
  const minutes = hours * MINUTES;
  if (minutes < 1) return count(Math.max(minutes * MINUTES, 1), "second");
  if (minutes < 59.5) return count(minutes, "minute");
  return count(hours, "hour");
}

export function readNumber(text) {
  const plain = text.replace(/[\s,_]/g, "");
  return /^\d*\.?\d+$|^\d+\.$/.test(plain) ? Number(plain) : NaN;
}

export function heading(text) {
  return capital(text.replace(/^the /, ""));
}

export function capital(text) {
  return text.charAt(0).toUpperCase() + text.slice(1);
}