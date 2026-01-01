const NUMBER_BYTES = 4;

export function openTrail(buffer, regions, doing, kept) {
  const size = regions.length * doing.length;
  const own = new Float32Array(buffer, 0, size);
  const behind = new Float32Array(buffer, size * NUMBER_BYTES, size);
  const amounts = new Float32Array(buffer, 2 * size * NUMBER_BYTES, size * kept);
  const suppliers = new Uint16Array(buffer, (2 + kept) * size * NUMBER_BYTES, size * kept);

  return {
    describe(node) {
      return { place: regions[Math.floor(node / doing.length)], doing: doing[node % doing.length] };
    },
    stop(node, spent) {
      const next = [];
      for (let slot = node * kept; slot < (node + 1) * kept; slot += 1) {
        const money = spent * amounts[slot];
        next.push({ node: suppliers[slot], spent: money, hours: money * behind[suppliers[slot]] });
      }
      const hours = spent * behind[node];
      const here = spent * own[node];
      const listed = next.reduce((sum, supplier) => sum + supplier.hours, 0);
      return { node, spent, hours, here, next, unlisted: Math.max(hours - here - listed, 0) };
    },
  };
}