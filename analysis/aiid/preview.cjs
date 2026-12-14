// Render the same Sankey as the article without a browser. Requires Node and sharp.
const fs = require("node:fs");
const path = require("node:path");
const sharp = require("sharp");
const folder = path.resolve(__dirname, "../../assets/articles");
const read = name => fs.readFileSync(path.join(folder, name), "utf8");
const source = read("incidents.js");
const data = JSON.parse(read("incidents-data.js").split("const incidents = ")[1].trim().slice(0, -1));
const labels = JSON.parse(source.match(/domains = (\[[\s\S]*?\]),/)[1].replace(/,\s*\]/, "]"));
const filtered = data.map(r => ({...r, risk: labels[parseInt(r.domain)] || "Unknown"}));
const flow = source.slice(source.indexOf("function flow()"), source.indexOf("function cases()"));
const node = {querySelectorAll: () => []};
const escape = text => text.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;");
const draw = new Function("filtered", "el", "esc", flow + "\nflow();");
draw(filtered, () => node, escape);
const diagram = node.innerHTML.replace(/^<svg[^>]*>/, "").replace("</svg>", "");
const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1020 535">
<rect width="100%" height="100%" fill="#f5f3ef"/>
<g font-family="monospace" font-size="15" fill="#312b26">
<text x="28" y="35" font-size="22" font-weight="bold">A Closer Look at Recent AI Safety Incidents</text>
<text x="990" y="35" text-anchor="end">${data.length} incidents · Dec 2025 – Nov 2026</text>
<g transform="translate(20 80)">${diagram}</g></g></svg>`;
sharp(Buffer.from(svg)).png().toFile(path.join(folder, "ai-incidents.png"));
