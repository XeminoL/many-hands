import { readFileSync } from "node:fs";
import { openTrail } from "../counter/trail.js";

const stock = new URL("../counter/stock/", import.meta.url);
const index = JSON.parse(readFileSync(new URL("index.json", stock)));
const packed = readFileSync(new URL("suppliers.bin", stock));
const trail = openTrail(packed.buffer.slice(packed.byteOffset, packed.byteOffset + packed.length), index.regions, index.doing, index.suppliersKept);
const starts = JSON.parse(readFileSync(0, "utf8"));

process.stdout.write(JSON.stringify(starts.map(({ node, turns }) => {
  let stop = trail.stop(node, 1);
  for (const turn of turns) stop = trail.stop(stop.next[turn].node, stop.next[turn].spent);
  return { node: stop.node, hours: stop.hours, here: stop.here, unlisted: stop.unlisted, next: stop.next.map((supplier) => supplier.hours) };
})));