const UNITS = [
  [1 / 60, "a minute"], [1 / 12, "5 minutes"], [1 / 6, "10 minutes"], [1 / 2, "half an hour"], [1, "an hour"],
  [2, "2 hours"], [5, "5 hours"], [10, "10 hours"], [50, "50 hours"], [100, "100 hours"], [500, "500 hours"],
  [1000, "1,000 hours"], [10000, "10,000 hours"],
  [100000, "100,000 hours"], [1000000, "a million hours"],
];
const MOST_STROKES = 170;
const STEP = 6;
const GAP = 9;
const HEIGHT = 17;
const LINE = 23;
const SVG = "http://www.w3.org/2000/svg";

export function pickUnit(hours) {
  const [size, name] = UNITS.find(([unit]) => hours / unit <= MOST_STROKES) ?? UNITS.at(-1);
  return { size, name };
}

function wobble(index) {
  return ((index * 7919) % 13) / 13 - 0.5;
}

export function drawTally(hours, unit, width) {
  const exact = hours / unit.size;
  const strokes = Math.max(Math.ceil(exact - 0.02), 1);
  const bundle = 4 * STEP + GAP;
  const across = Math.max(Math.floor(width / bundle), 1);
  let path = "";
  for (let index = 0; index < strokes; index += 1) {
    const group = Math.floor(index / 5);
    const left = (group % across) * bundle + 2;
    const top = Math.floor(group / across) * LINE + 2;
    const place = index % 5;
    const length = index === strokes - 1 ? Math.max(Math.min(exact - index, 1), 0.15) : 1;
    const lean = wobble(index);
    path += place === 4
      ? `M${left - 2} ${top + HEIGHT - 3}l${(3 * STEP + 5) * length} ${-(HEIGHT - 6) * length}`
      : `M${left + place * STEP + lean} ${top + HEIGHT}l${1 + lean} ${-HEIGHT * length}`;
  }
  const svg = document.createElementNS(SVG, "svg");
  svg.setAttribute("class", "tally");
  svg.setAttribute("width", width);
  svg.setAttribute("height", Math.ceil(Math.ceil(strokes / 5) / across) * LINE);
  svg.setAttribute("aria-hidden", "true");
  const line = document.createElementNS(SVG, "path");
  line.setAttribute("d", path);
  svg.append(line);
  return svg;
}