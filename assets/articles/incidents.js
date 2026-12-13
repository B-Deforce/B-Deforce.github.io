const data = incidents,
  el = (id) => document.getElementById(id),
  months = [...new Set(data.map((r) => r.date.slice(0, 7)))],
  names = "Dec Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov".split(" "),
  domains = [
    "Unknown",
    "Discrimination & toxicity",
    "Privacy & security",
    "Misinformation",
    "Malicious actors & misuse",
    "Human–computer interaction",
    "Socioeconomic & environmental",
    "System safety & limitations",
  ],
  devs = [
    "openai",
    "google",
    "anthropic",
    "meta",
    "xai",
    "microsoft",
    "tesla",
    "waymo",
  ],
  esc = (s) =>
    s.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;");
let mode = 1,
  dom = "",
  dev = "",
  filtered = [],
  limit = 10;
data.forEach((r) => (r.risk = domains[parseInt(r.domain) || 0]));
el("month").innerHTML =
  '<option value="">All months</option>' +
  months
    .map(
      (m, j) =>
        '<option value="' +
        m +
        '">' +
        names[j] +
        " " +
        m.slice(0, 4) +
        "</option>",
    )
    .join("");
const colors = [
  "#ccc",
  "#a24d4a",
  "#4877ac",
  "#d69a36",
  "#81502f",
  "#9578a8",
  "#92aca0",
  "#4f6d8a",
];
let order = domains
  .map((name, j) => ({ name, j, n: data.filter((r) => r.risk == name).length }))
  .filter((o) => o.n)
  .sort((a, b) => b.n - a.n);
el("legend").innerHTML = order
  .map(
    (o) =>
      '<span style="border-left:12px solid ' +
      colors[o.j] +
      ';padding-left:6px">' +
      o.name +
      " (" +
      o.n +
      ")</span>",
  )
  .join("");
el("mix").innerHTML = months
  .map((m, j) => {
    let a = data.filter((r) => r.date.startsWith(m));
    return (
      '<div style="display:flex;gap:10px;align-items:center;margin:5px 0"><b style="width:33px">' +
      names[j] +
      '</b><div style="display:flex;flex:1">' +
      order
        .map((o) => {
          let n = a.filter((r) => r.risk == o.name).length;
          return n
            ? '<button style="padding:0;border:1px solid #f5f3ef;border-radius:0;color:white;font-size:12px;background:' +
                colors[o.j] +
                ";width:" +
                (100 * n) / a.length +
                '%;height:25px" title="' +
                o.name +
                " · " +
                n +
                " of " +
                a.length +
                '" onclick="pick(' +
                j +
                "," +
                o.j +
                ')">' +
                (n / a.length > 0.12
                  ? Math.round((n * 100) / a.length) + "%"
                  : "") +
                "</button>"
            : "";
        })
        .join("") +
      "</div></div>"
    );
  })
  .join("");
function pick(j, k) {
  el("month").value = months[j];
  dom = domains[k];
  dev = el("search").value = "";
  el("scope").selectedIndex = 0;
  render();
  el("status").scrollIntoView();
}

const cohorts = [
  { name: "All incidents", records: data },
  { name: "Digital agents", field: "behavior", value: "digital agentic" },
  { name: "Physical agents", field: "behavior", value: "physical agentic" },
  { name: "Non-agentic", field: "behavior", value: "non-agentic" },
  { name: "LLM-based", field: "technology", value: "LLM-based" },
  { name: "Non-LLM-based", field: "technology", value: "non-LLM-based" },
  { name: "Unknown behavior", field: "behavior", value: "unknown" },
  { name: "Unknown technology", field: "technology", value: "unknown" },
];
for (const group of cohorts) {
  if (group.field) {
    group.records = data.filter((record) => record[group.field] === group.value);
  }
  group.monthly = months.map((month) =>
    group.records.filter((record) => record.date.startsWith(month)).length,
  );
  for (const id of ["scope", "compare"]) {
    el(id).add(new Option(group.name + " (" + group.records.length + ")"));
  }
}

function bars() {
  const indices = [[0], [1, 2, 3], [4, 5]][mode];
  const groups = indices.map((index) => cohorts[index]);
  const maximum = Math.max(1, ...groups.flatMap((group) => group.monthly));
  el("series").innerHTML = groups.map((group) =>
    "<span>" + group.name + " (" + group.records.length + ")</span>",
  ).join("");
  el("bars").replaceChildren();
  months.forEach((month, j) => {
    const column = document.createElement("div");
    const pair = document.createElement("div");
    groups.forEach((group, index) => {
      const count = group.monthly[j];
      const button = document.createElement("button");
      const label = group.name + ", " + month + ", " + count + " incidents";
      button.title = label;
      button.setAttribute("aria-label", label);
      button.classList.toggle("on", month === el("month").value &&
        el("scope").selectedIndex === indices[index]);
      button.innerHTML = "<strong>" + count + "</strong><i></i>";
      button.lastChild.style.height = (count * 78 / maximum) + "%";
      button.onclick = () => {
        el("month").value = month;
        el("scope").selectedIndex = indices[index];
        dom = dev = el("search").value = "";
        render();
        el("status").scrollIntoView();
      };
      pair.append(button);
    });
    column.append(pair, names[j]);
    el("bars").append(column);
  });
  el("note").textContent = [
    "All incidents, including unknowns",
    "Monthly counts by behavior · unknown behavior excluded",
    "Monthly counts by technology · unknown technology excluded",
  ][mode];
}

function comparisonTable() {
  const headers = cohorts.slice(1, 6);
  const table = document.createElement("table");
  table.innerHTML = "<caption>Share of each group by primary risk domain</caption>" +
    "<thead><tr><th>Risk domain</th>" + headers.map((group) =>
      "<th>" + group.name + " (n=" + group.records.length + ")</th>",
    ).join("") + "</tr></thead>";
  const body = table.createTBody();
  for (const domain of order) {
    const row = body.insertRow();
    row.innerHTML = '<th scope="row">' + esc(domain.name) + "</th>";
    for (const group of headers) {
      const n = group.records.filter((r) => r.risk === domain.name).length;
      row.insertCell().textContent = n + " (" + (100 * n / group.records.length).toFixed(1) + "%)";
    }
  }
  el("distribution").append(table);
}
comparisonTable();
const has = (r, d) => r.developer.split(", ").includes(d);
let bandName = "",
  band = null;
function render() {
  band = null;
  bars();
  const month = el("month"),
    group = cohorts[el("scope").selectedIndex],
    period = month.value
      ? " in " + month.selectedOptions[0].textContent
      : " across all months";
  el("compare").selectedIndex = el("scope").selectedIndex;
  const base = group.records.filter((r) => r.date.startsWith(month.value));
  const domainCases = dom ? base.filter((r) => r.risk === dom) : base;
  const developerCases = dev ? base.filter((r) => has(r, dev)) : base;
  filtered = dev ? domainCases.filter((r) => has(r, dev)) : domainCases;
  el("status").textContent = [
    filtered.length + " of " + base.length + " incidents" + period,
    group.name,
    dom,
    dev,
  ]
    .filter(Boolean)
    .join("  ·  ");
  function rows(id, records, labels, test, active) {
    let items = labels
      .map((l) => [l, records.filter((r) => test(r, l)).length])
      .sort((a, b) => b[1] - a[1]);
    el(id).innerHTML = items
      .map(
        ([l, n]) =>
          '<button class="row ' +
          (active == l ? "on" : "") +
          '"><span>' +
          ({ openai: "OpenAI", xai: "xAI" }[l] ||
            l[0].toUpperCase() + l.slice(1)) +
          '</span><i style="width:' +
          (100 * n) / (items[0][1] || 1) +
          '%"></i><span>' +
          n +
          "</span></button>",
      )
      .join("");
    [...el(id).children].forEach(
      (b, j) =>
        (b.onclick = () => {
          let v = active == items[j][0] ? "" : items[j][0];
          if (id == "domains") dom = v;
          else dev = v;
          render();
        }),
    );
  }
  rows(
    "domains",
    developerCases,
    domains.filter((d) => d != "Unknown" || data.some((r) => r.risk == d)),
    (r, d) => r.risk == d,
    dom,
  );
  rows("devs", domainCases, devs, has, dev);
  flow();
  limit = 10;
  cases();
}
function flow() {
  el("total").textContent = filtered.length + " incidents";
  el("hint").textContent = "Select a band to read the matching cases.";

  if (!filtered.length) {
    el("flow").textContent =
      "No matching incidents. Clear a filter to widen the selection.";
    return;
  }
  let links = [];
  let keys = ["entity", "intent", "risk"],
    xs = [8, 305, 609],
    lines = "",
    labels = "",
    scale = 262 / filtered.length;
  let cols = keys.map((key, j) => {
    let y = 20,
      groups = [...new Set(filtered.map((r) => r[key]))]
        .map((l) => ({ l, n: filtered.filter((r) => r[key] == l).length }))
        .sort((a, b) => b.n - a.n);
    for (let g of groups) {
      let h = g.n * scale;
      g.in = g.out = y;
      let x = xs[j];
      labels +=
        '<rect x="' +
        x +
        '" y="' +
        y +
        '" width="9" height="' +
        Math.max(1, h) +
        '" fill="#312b26"/><text x="' +
        (x + 15) +
        '" y="' +
        (y + h / 2 + 5) +
        '" stroke="#f5f3ef" stroke-width="4" paint-order="stroke">' +
        esc(g.l) +
        " · " +
        g.n +
        "</text>";
      y += h + 25;
    }
    return groups;
  });
  for (let j = 0; j < 2; j++)
    for (let a of cols[j])
      for (let b of cols[j + 1]) {
        let n = filtered.filter(
          (r) => r[keys[j]] == a.l && r[keys[j + 1]] == b.l,
        ).length;
        if (!n) continue;
        let h = n * scale,
          x = xs[j] + 9,
          z = xs[j + 1],
          m = (x + z) / 2,
          y = a.out + h / 2,
          t = b.in + h / 2;
        links.push({ j, a: a.l, b: b.l, n });
        lines +=
          '<path role="button" tabindex="0"  d="M' +
          x +
          " " +
          y +
          " C" +
          m +
          " " +
          y +
          " " +
          m +
          " " +
          t +
          " " +
          z +
          " " +
          t +
          '" fill="none" stroke="' +
          (["Human", "Intentional"].includes(a.l) ? "#4f6d8a" : "#bd7c4b") +
          '" stroke-width="' +
          h +
          '" opacity=".48"><title>' +
          esc(a.l) +
          " → " +
          esc(b.l) +
          " · " +
          n +
          "</title></path>";
        a.out += h;
        b.in += h;
      }
  el("flow").innerHTML =
    '<svg aria-label="Entity to intent to primary risk domain" viewBox="0 -15 980 ' +
    (315 + 25 * (Math.max(...cols.map((c) => c.length)) - 1)) +
    '"><text x="8" y="0">ENTITY</text><text x="305" y="0">INTENT</text><text x="609" y="0">RISK DOMAIN</text>' +
    lines +
    labels +
    "</svg>";
  el("flow")
    .querySelectorAll("path")
    .forEach((p, i) => {
      const { j, a, b, n } = links[i],
        msg = a + " → " + b + " · " + n;
      p.setAttribute("aria-label", msg);
      p.onfocus = p.onmouseenter = () => (el("hint").textContent = msg);
      p.onclick = () => {
        bandName = msg;
        band = (r) => r[keys[j]] == a && r[keys[j + 1]] == b;
        el("search").value = "";
        limit = 10;
        cases();
        el("records").scrollIntoView();
      };
      p.onkeydown = (e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          p.onclick();
        }
      };
    });
}
function cases() {
  let q = el("search").value.toLowerCase(),
    a = filtered
      .filter((r) => !band || band(r))
      .filter((r) => (r.id + " " + r.title).toLowerCase().includes(q))
      .reverse();
  el("count").textContent =
    a.length + " matches" + (band ? " · " + bandName : "");
  el("unselect").hidden = !band;
  el("list").innerHTML = a
    .slice(0, limit)
    .map(
      (r) =>
        "<article><small>" +
        r.date +
        " · #" +
        r.id +
        '</small><a target="_blank" rel="noopener" href="' +
        r.url +
        '">' +
        esc(r.title) +
        " ↗</a>" +
        esc(r.sub) +
        "<br>" + esc(r.behavior === "unknown" ? "Unknown behavior" : r.behavior) +
        " · " + esc(r.technology === "unknown" ? "Unknown technology" : r.technology) +
        "</article>",
    )
    .join("");
  el("more").hidden = limit >= a.length;
}
el("search").oninput = () => {
  limit = 10;
  cases();
};
el("more").onclick = () => {
  limit += 10;
  cases();
};
el("month").onchange = el("scope").onchange = render;
el("reset").onclick = () => {
  dom = dev = el("search").value = el("month").value = "";
  el("scope").selectedIndex = 0;
  render();
};
[...el("modes").children].forEach(
  (b, j) =>
    (b.onclick = () => {
      el("modes").children[mode].className = "";
      mode = j;
      b.className = "on";
      bars();
    }),
);
render();

el("clear").onclick = () => el("reset").click();
el("compare").onchange = () => {
  el("scope").selectedIndex = el("compare").selectedIndex;
  dom = dev = el("month").value = el("search").value = "";
  render();
};
el("unselect").onclick = () => {
  band = null;
  cases();
};
