fetch("data.json").then(r => r.json()).then(db => {
  const sel = document.getElementById("d"), out = document.getElementById("out");
  sel.innerHTML = db.dates.map(x => `<option>${x}</option>`).join("");
  const get = (g, k) => (db.history[sel.value]?.tracks || []).filter(x => x.era === g).map(x => x[k] || "").join("\n");
  window.cp = (g, k, b) => navigator.clipboard.writeText(get(g, k)).then(() => { const t = b.textContent; b.textContent = "Copied!"; setTimeout(() => b.textContent = t, 1200); });
  const draw = () => {
    const rows = db.history[sel.value]?.tracks || [];
    out.innerHTML = [...new Set(rows.map(x => x.era))].map(g => {
      const hasTv = rows.some(x => x.era === g && x.tv_total !== undefined);
      return `<p><b>${g}</b> ` + (hasTv
        ? `<button onclick="cp('${g}','tv_total',this)">Copy TV</button> <button onclick="cp('${g}','og_total',this)">Copy OG</button>`
        : `<button onclick="cp('${g}','total',this)">Copy Total</button>`) + `</p>`;
    }).join("");
  };
  sel.onchange = draw; draw();
});
