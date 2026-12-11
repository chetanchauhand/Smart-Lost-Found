const $ = (selector) => document.querySelector(selector);
const reportGrid = $("#reportGrid");
const modal = $("#reportModal");
const form = $("#reportForm");
let toastTimer;

const icons = {
  Electronics: "⌁", Keys: "⚿", Bags: "▱", Clothing: "◇",
  Documents: "▤", Accessories: "✧", Other: "◈"
};

function escapeHTML(value) {
  return String(value ?? "").replace(/[&<>"']/g, (char) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  }[char]));
}
function timeAgo(value) {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "Recently";
  const minutes = Math.max(0, Math.floor((Date.now() - date.getTime()) / 60000));
  if (minutes < 1) return "Just now";
  if (minutes < 60) return `${minutes}m ago`;
  if (minutes < 1440) return `${Math.floor(minutes / 60)}h ago`;
  return `${Math.floor(minutes / 1440)}d ago`;
}
function showToast(message) {
  const toast = $("#toast");
  toast.textContent = message;
  toast.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toast.classList.remove("show"), 2800);
}
async function api(url, options = {}) {
  const response = await fetch(url, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options
  });
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || "Request failed.");
  return data;
}
async function loadStats() {
  const stats = await api("/api/stats");
  $("#lostCount").textContent = stats.lost;
  $("#foundCount").textContent = stats.found;
  $("#matchedCount").textContent = stats.matched;
}
function renderCard(item) {
  const type = item.type === "lost" ? "LOST ITEM" : "FOUND ITEM";
  const match = item.match_count > 0 ? `<span class="match-tag">${item.match_count} possible lead${item.match_count === 1 ? "" : "s"}</span>` : "<span>Community report</span>";
  return `<article class="report-card" data-id="${item.id}" tabindex="0" role="button" aria-label="View ${escapeHTML(item.item_name)} details">
    <div class="card-top"><span class="type-pill ${item.type}">${type}</span><span class="category-label">${escapeHTML(item.category)}</span></div>
    <div class="card-icon">${icons[item.category] || icons.Other}</div>
    <h3>${escapeHTML(item.item_name)}</h3>
    <p class="card-description">${escapeHTML(item.description)}</p>
    <div class="card-location">⌖ ${escapeHTML(item.location)}</div>
    <div class="card-bottom"><span>${timeAgo(item.created_at)}</span>${match}</div>
  </article>`;
}
async function loadReports() {
  const params = new URLSearchParams();
  if ($("#searchInput").value.trim()) params.set("q", $("#searchInput").value.trim());
  if ($("#typeFilter").value) params.set("type", $("#typeFilter").value);
  if ($("#categoryFilter").value) params.set("category", $("#categoryFilter").value);
  try {
    const data = await api(`/api/reports?${params.toString()}`);
    $("#resultCount").textContent = `${data.count} ${data.count === 1 ? "report" : "reports"} on the board`;
    reportGrid.innerHTML = data.reports.map(renderCard).join("");
    $("#emptyState").classList.toggle("hidden", data.count !== 0);
    reportGrid.classList.toggle("hidden", data.count === 0);
  } catch (error) {
    reportGrid.innerHTML = `<div class="loading-state">Couldn’t load reports. ${escapeHTML(error.message)}</div>`;
  }
}
function openModal(kind = "lost") {
  modal.classList.remove("hidden");
  document.body.style.overflow = "hidden";
  setKind(kind);
  $("#formMessage").textContent = "";
  $("#itemName").focus();
}
function closeModal() {
  modal.classList.add("hidden");
  document.body.style.overflow = "";
}
function setKind(kind) {
  $("#reportType").value = kind;
  document.querySelectorAll(".toggle-option").forEach(button => {
    button.classList.toggle("selected", button.dataset.kind === kind);
  });
}
document.querySelectorAll("[data-open-form]").forEach(button => {
  button.addEventListener("click", () => openModal(button.dataset.reportType || "lost"));
});
document.querySelectorAll(".toggle-option").forEach(button => {
  button.addEventListener("click", () => setKind(button.dataset.kind));
});
$("#closeModal").addEventListener("click", closeModal);
$("#cancelModal").addEventListener("click", closeModal);
modal.addEventListener("click", event => { if (event.target === modal) closeModal(); });
document.addEventListener("keydown", event => { if (event.key === "Escape") closeModal(); });

form.addEventListener("submit", async event => {
  event.preventDefault();
  const submit = $("#submitReport");
  const payload = {
    type: $("#reportType").value,
    item_name: $("#itemName").value.trim(),
    category: $("#itemCategory").value,
    location: $("#itemLocation").value.trim(),
    description: $("#itemDescription").value.trim(),
    reporter_name: $("#reporterName").value.trim(),
    contact: $("#contact").value.trim()
  };
  if (Object.values(payload).some(value => !value)) {
    $("#formMessage").textContent = "Please fill in every field before publishing.";
    return;
  }
  submit.disabled = true;
  submit.textContent = "Publishing…";
  $("#formMessage").textContent = "";
  try {
    const result = await api("/api/reports", { method: "POST", body: JSON.stringify(payload) });
    form.reset();
    closeModal();
    await Promise.all([loadReports(), loadStats()]);
    showToast(result.matches.length ? `Report published — ${result.matches.length} possible match(es) found.` : "Your report is now on the community board.");
  } catch (error) {
    $("#formMessage").textContent = error.message;
  } finally {
    submit.disabled = false;
    submit.innerHTML = 'Publish report <span>↗</span>';
  }
});

let searchDelay;
$("#searchInput").addEventListener("input", () => {
  clearTimeout(searchDelay);
  searchDelay = setTimeout(loadReports, 250);
});
$("#typeFilter").addEventListener("change", loadReports);
$("#categoryFilter").addEventListener("change", loadReports);

async function showDetails(id) {
  try {
    const data = await api(`/api/reports/${id}`);
    const report = data.report;
    const matches = data.matches;
    const lines = [
      `${report.type.toUpperCase()} · ${report.category}`,
      `${report.item_name}`,
      `Location: ${report.location}`,
      `Description: ${report.description}`,
      `Reported by: ${report.reporter_name}`,
      `Contact: ${report.contact}`,
      "",
      matches.length ? "POSSIBLE MATCHES:" : "No likely matches yet."
    ];
    matches.forEach(match => lines.push(`${match.match_percentage}% — ${match.item_name} (${match.location}) · Contact: ${match.contact}`));
    alert(lines.join("\n"));
  } catch (error) {
    showToast(error.message);
  }
}
reportGrid.addEventListener("click", event => {
  const card = event.target.closest(".report-card");
  if (card) showDetails(card.dataset.id);
});
reportGrid.addEventListener("keydown", event => {
  const card = event.target.closest(".report-card");
  if (card && (event.key === "Enter" || event.key === " ")) {
    event.preventDefault();
    showDetails(card.dataset.id);
  }
});
$("#menuToggle").addEventListener("click", () => $(".main-nav").classList.toggle("open"));

(async function init() {
  try {
    await Promise.all([loadStats(), loadReports()]);
  } catch (error) {
    showToast("The board could not connect to the server.");
  }
})();
