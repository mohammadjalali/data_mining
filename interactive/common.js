const COLORS = ["#1b9e77", "#d95f02", "#7570b3", "#e7298a", "#66a61e", "#e6ab02", "#a6761d", "#666666"];

const NAMES = {
  segment: ["Short stays", "Regular desk users", "Frequent visitors with meeting rooms", "Paying but absent", "Guest hosts", "Event users"],
  value: ["Low value, no renewals", "Middle value", "High value, few visits", "Highest value"],
  behaviour: ["Rare, no add-ons", "Often, no add-ons", "Meeting rooms", "Meeting rooms and guests", "Events"],
};

const ABOUT = [
  "Stays about two months and never renews. First action: improve the first two months.",
  "Comes twice a week, rarely uses extras. First action: get them to try a meeting room.",
  "Comes three times a week and uses meeting rooms. First action: protect them.",
  "High value, hardly comes, mostly still active. First action: contact them before renewal.",
  "Issues many guest passes. First action: turn guests into members.",
  "Books the event space. First action: make booking again easy.",
];

const KINDS = { segment: "Final segment", value: "Value cluster", behaviour: "Behaviour cluster" };

async function loadData() {
  const response = await fetch("data.json");
  if (!response.ok) throw new Error("data.json could not be loaded");
  return response.json();
}

function median(values) {
  if (!values.length) return 0;
  const sorted = [...values].sort((a, b) => a - b);
  const middle = Math.floor(sorted.length / 2);
  return sorted.length % 2 ? sorted[middle] : (sorted[middle - 1] + sorted[middle]) / 2;
}

function show(number) {
  return Math.abs(number) >= 10 ? Math.round(number).toLocaleString("en") : number.toFixed(2);
}

function title(kind, number) {
  return `${number}. ${NAMES[kind][number - 1]}`;
}

function medianTable(data, rows, extraLabel, extra) {
  const head = `<tr><th>Column</th>${extra ? `<th>${extraLabel}</th>` : ""}<th>Median</th><th>All</th></tr>`;
  const body = data.columns.map((column) => {
    const all = data.values[column];
    const own = median(rows.map((row) => all[row]));
    const first = extra !== undefined ? `<td>${show(all[extra])}</td>` : "";
    return `<tr><td>${column}</td>${first}<td>${show(own)}</td><td>${show(median(all))}</td></tr>`;
  }).join("");
  return `<table>${head}${body}</table>`;
}
