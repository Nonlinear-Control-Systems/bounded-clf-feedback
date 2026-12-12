function createHpaPortrait(svg, get, eq, selected) {
  const wide = selected === 3;
  const colors = ["#61d7ff", "#ffbd77", "#68ebc4", "#d8b4ff"];
  const dashes = ["", "9 5", "10 4 2 4", "3 4"];
  const [left, top, right, bottom] = [42, 43, 409, 300];
  const [xmin, xmax, ymin, ymax] = wide ? [0, .9, .30, 1.9] : [.02, .42, .4, 1.21];
  const X = x => left + (x - xmin) * (right - left) / (xmax - xmin);
  const Y = y => bottom - (y - ymin) * (bottom - top) / (ymax - ymin);
  const x0 = X(eq[1][0]), y0 = Y(eq[1][2]);
  const rx = X(Math.sqrt(.03)) - X(0), ry = Y(0) - Y(Math.sqrt(.12));
  const axis = "#b9d3e4", gold = "#ffda86";
  const label = (x, y, text, anchor = "middle", color = axis, size = 13) =>
    '<text x="' + x + '" y="' + y + '" fill="' + color + '" font-size="' + size +
    '" text-anchor="' + anchor + '">' + text + '</text>';
  const tick = (d, strong) => '<path d="' + d + '" stroke="#b7dbef" stroke-opacity="' +
    (strong ? '.36' : '.16') + '" ' + (strong ? 'stroke-dasharray="3 5"' : '') + '/>';
  const diamond = (x, y, s) => '<path d="M' + x + ' ' + (y-s) + 'l' + s + ' ' + s +
    'l-' + s + ' ' + s + 'l-' + s + ' -' + s + 'Z" fill="#0d2639" stroke="white" stroke-width="1.5"/>';
  let html = '<g font-family="system-ui, sans-serif" fill="none">' +
    '<ellipse cx="54" cy="19" rx="11" ry="6" fill="#61d7ff" fill-opacity=".16" stroke="#8fbcd0"/>' +
    label(74, 24, "Projection of E₂ + K", "start", "#d1e9f4", 14) +
    diamond(345, 19, 6) + label(360, 24, "Start", "start", "#d1e9f4", 14) +
    label(16, 25, "x₃", "middle", "#e8f7ff", 16) +
    label(419, 325, "x₁", "middle", "#e8f7ff", 16);
  for (const x of wide ? [0, .2, .4, .6, .8] : [.1, .2, .3, .4]) {
    html += tick('M' + X(x) + ' ' + top + 'V' + bottom, false) +
      label(X(x), 324, fmt(x, 1));
  }
  for (const y of wide ? [.4, .8, 1.2, 1.6] : [.4, .6, .8, 1, 1.2]) {
    html += tick('M' + left + ' ' + Y(y) + 'H' + right, false) +
      label(31, Y(y) + 5, fmt(y, 1), "end");
  }
  html += '<path d="M42 43V300H409" stroke="#82a8bc" stroke-opacity=".7"/>' +
    '<ellipse cx="' + x0 + '" cy="' + y0 + '" rx="' + rx + '" ry="' + ry +
    '" stroke="#a5d7e9" stroke-opacity=".8" stroke-width="1.3" fill="#64d9ff" fill-opacity=".075"/>' +
    tick('M' + x0 + ' ' + top + 'V' + bottom, true) +
    tick('M' + left + ' ' + y0 + 'H' + right, true);
  const order = wide ? [1, 0, 2, 3] : [1, 0, 2];
  const traces = order.map(l => {
    const x = new Float64Array(3001), y = new Float64Array(3001);
    const length = new Float64Array(3001);
    let d = "";
    // Rounded display coordinates also determine arc lengths for the reveal mask.
    for (let i = 0; i <= 3000; i++) {
      x[i] = +X(eq[1][0] + get(l, 0, i)).toFixed(3);
      y[i] = +Y(eq[1][2] + get(l, 2, i)).toFixed(3);
      if (i) length[i] = length[i-1] + Math.hypot(x[i]-x[i-1], y[i]-y[i-1]);
      if (!i || length[i] !== length[i-1]) d += (i ? "L" : "M") + x[i] + " " + y[i];
    }
    const id = "hpaTrace" + l;
    const width = l === 0 ? 4.5 : l === selected ? 3.4 : 2.5;
    const style = ' stroke="' + colors[l] + '" stroke-width="' + width +
      '" stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="' + dashes[l] + '"';
    html += '<defs><path id="' + id + '" d="' + d + '"/>' +
      '<mask id="' + id + 'Mask" maskUnits="userSpaceOnUse" x="0" y="0" width="430" height="343">' +
      '<use href="#' + id + '" stroke="white" stroke-width="8" data-progress="' + l + '"/></mask></defs>' +
      '<use href="#' + id + '"' + style + ' opacity=".22"/>' +
      '<use href="#' + id + '"' + style + ' mask="url(#' + id + 'Mask)"/>';
    return {l, x, y, length};
  });
  html += diamond(traces[0].x[0], traces[0].y[0], 8.5);
  for (const j of wide ? [0, 1, 2] : [1]) {
    const x = X(eq[j][0]), y = Y(eq[j][2]);
    const below = j === 0 || (!wide && get(0, 0, 0) > 0);
    html += '<circle cx="' + x + '" cy="' + y + '" r="8" stroke="' + gold +
      '" stroke-width="1.8"/><circle cx="' + x + '" cy="' + y + '" r="2.7" fill="' + gold + '"/>' +
      label(x + (below ? 14 : -14), y + (below ? 24 : -14), ["E₁", "E₂", "E₃"][j],
        below ? "start" : "end", gold, 16);
  }
  traces.sort((a, b) => Number(a.l === selected) - Number(b.l === selected));
  for (const {l} of traces) {
    html += '<g data-head="' + l + '">' + (l === selected ?
      '<circle r="14" fill="' + colors[l] + '" opacity=".17"/><circle r="6" fill="' + colors[l] +
      '" stroke="white" stroke-width="1.5"/>' :
      '<circle r="4" fill="' + colors[l] + '" stroke="#0b2538" stroke-width="1.3"/>') + '</g>';
  }
  svg.innerHTML = html + '</g>';
  for (const trace of traces) {
    trace.head = svg.querySelector('[data-head="' + trace.l + '"]');
    trace.mask = svg.querySelector('[data-progress="' + trace.l + '"]');
  }
  return i => {
    for (const {x, y, length, head, mask} of traces) {
      head.setAttribute("transform", "translate(" + x[i] + " " + y[i] + ")");
      mask.setAttribute("stroke-dasharray", length[i] + " 10000");
    }
  };
}
