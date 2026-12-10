const API = "http://localhost:5000/api";


function getToken() { return localStorage.getItem("orbit_token"); }
function getUser() {
  try { return JSON.parse(localStorage.getItem("orbit_user") || "null"); }
  catch { return null; }
}
function clearSession() {
  localStorage.removeItem("orbit_token");
  localStorage.removeItem("orbit_user");
}
function requireAuth() {
  if (!getToken()) {
    window.location.href = "login.html";
    return false;
  }
  return true;
}
if (!requireAuth()) {
  // Stop the rest of this script from running — we're redirecting away.
  throw new Error("Not authenticated");
}

let currentEmployees = [];   // cache of the last /api/employees response
let currentQueue = [];       // cache of the last /api/onboarding-queue response
let currentStack = [];       // cache of the last /api/undo-stack response
let directoryOrder = [];     // what's currently shown in the Directory table (post search/sort)

/* =========================================================
   Roles
   ========================================================= */
// Admins see every tab. Employees only get Directory & Org Chart.
const ADMIN_ONLY_TABS = ["hiring", "payroll", "admin"];

function isAdmin() {
  return getUser()?.role === "admin";
}

function canAccessTab(tabName) {
  return isAdmin() || !ADMIN_ONLY_TABS.includes(tabName);
}

function applyRoleRestrictions() {
  if (isAdmin()) return;
  // Hide the nav items and dashboard quick-access cards for admin-only tabs.
  ADMIN_ONLY_TABS.forEach(tab => {
    document.querySelector(`.nav-item[data-tab="${tab}"]`)?.classList.add("hidden-for-role");
    document.querySelector(`[data-goto="${tab}"]`)?.closest(".qa-card")?.classList.add("hidden-for-role");
  });
  // Adding people is admin-only — employees can view/search the Directory
  // but can't create new records.
  document.getElementById("add-person-panel")?.classList.add("hidden-for-role");
}

/* =========================================================
   Tab navigation
   ========================================================= */
function activateTab(tabName) {
  if (!canAccessTab(tabName)) tabName = "dashboard";
  document.querySelectorAll(".nav-item").forEach(b => b.classList.toggle("active", b.dataset.tab === tabName));
  document.querySelectorAll(".tab").forEach(t => t.classList.remove("active"));
  const section = document.getElementById("tab-" + tabName);
  if (section) section.classList.add("active");
}

document.querySelectorAll(".nav-item").forEach(btn => {
  btn.addEventListener("click", () => activateTab(btn.dataset.tab));
});

document.querySelectorAll("[data-goto]").forEach(btn => {
  btn.addEventListener("click", () => activateTab(btn.dataset.goto));
});

/* =========================================================
   Toasts (replaces alert())
   ========================================================= */
function toast(message, kind = "ok") {
  const stack = document.getElementById("toast-stack");
  const el = document.createElement("div");
  el.className = "toast" + (kind === "err" ? " err" : "");
  el.textContent = message;
  stack.appendChild(el);
  setTimeout(() => el.remove(), 3600);
}

function guard(fn) {
  return async (...args) => {
    try {
      await fn(...args);
    } catch (err) {
      toast(err.message || "Something went wrong", "err");
    }
  };
}

/* =========================================================
   API helper
   ========================================================= */
async function api(path, options = {}) {
  const res = await fetch(`${API}${path}`, {
    headers: {
      "Content-Type": "application/json",
      "Authorization": `Bearer ${getToken() || ""}`,
    },
    ...options,
  });
  if (res.status === 401) {
    clearSession();
    window.location.href = "login.html";
    throw new Error("Session expired — redirecting to login");
  }
  if (!res.ok) {
    // Backend error envelope is { status: "error", message: "..." } (see api.py).
    const body = await res.json().catch(() => ({}));
    const message = body.message || body.error || res.statusText || `Request failed (${res.status})`;
    throw new Error(message);
  }
  return res.json();
}

async function checkConnection() {
  const el = document.getElementById("conn-status");
  try {
    // Hit the public health-check route directly (bypassing the api()
    // helper, which attaches an auth header and treats 401 as a hard
    // failure). Login status and backend reachability are two different
    // things — a 401 here would mean "reachable but not logged in," which
    // requireAuth() already handles by redirecting to login.html. This
    // check only needs to answer "is the server even up."
    const res = await fetch(`${API}`);
    if (!res.ok) throw new Error("Backend responded with an error");
    el.innerHTML = `<span class="conn-dot"></span>backend connected`;
    el.className = "conn-status ok";
  } catch (e) {
    el.innerHTML = `<span class="conn-dot"></span>backend offline — run api.py`;
    el.className = "conn-status err";
  }
}

function initials(name) {
  if (!name) return "?";
  const parts = name.trim().split(/\s+/);
  return ((parts[0]?.[0] || "") + (parts[1]?.[0] || "")).toUpperCase() || "?";
}

async function doLogout() {
  try { await api("/auth/logout", { method: "POST" }); } catch { /* token may already be dead — fine */ }
  clearSession();
  window.location.href = "login.html";
}

function renderAccountBadge() {
  const el = document.getElementById("account-badge");
  if (!el) return;
  const user = getUser();
  const name = user?.name || "Account";
  const roleLabel = user?.role === "admin" ? "Admin" : "Employee";

  el.innerHTML = `
    <div class="profile-card" id="profile-card">
      <div class="profile-avatar">${escapeHtml(initials(name))}</div>
      <div class="profile-meta">
        <div class="profile-name">${escapeHtml(name)}</div>
        <div class="profile-role">${roleLabel}</div>
      </div>
      <span class="profile-chevron">▲</span>
      <div class="profile-dropdown">
        <button id="btn-logout">⏻ Log out</button>
      </div>
    </div>
  `;

  const card = document.getElementById("profile-card");
  card.addEventListener("click", (e) => {
    if (e.target.id === "btn-logout") return;
    card.classList.toggle("open");
  });
  document.getElementById("btn-logout").addEventListener("click", guard(doLogout));
  document.addEventListener("click", (e) => {
    if (!card.contains(e.target)) card.classList.remove("open");
  });

  const greeting = document.getElementById("dash-greeting");
  if (greeting) greeting.textContent = `Welcome back, ${name.split(" ")[0]}! 👋`;

  const dashLogoutBtn = document.getElementById("dash-logout-btn");
  if (dashLogoutBtn) dashLogoutBtn.addEventListener("click", guard(doLogout));
}

function escapeHtml(str) {
  return String(str).replace(/[&<>"']/g, c => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  }[c]));
}

function debounce(fn, ms) {
  let t;
  return (...args) => { clearTimeout(t); t = setTimeout(() => fn(...args), ms); };
}

/* =========================================================
   Dashboard
   ========================================================= */
function renderDashboard() {
  const statsEl = document.getElementById("dash-stats");
  if (!statsEl) return;

  const total = currentEmployees.length;
  const avgSalary = total
    ? Math.round(currentEmployees.reduce((s, e) => s + Number(e.salary), 0) / total)
    : 0;

  statsEl.innerHTML = `
    <div class="stat-card"><div class="stat-label">Headcount</div><div class="stat-value">${total}</div></div>
    <div class="stat-card"><div class="stat-label">Avg. salary</div><div class="stat-value">₹${avgSalary.toLocaleString("en-IN")}</div></div>
    <div class="stat-card"><div class="stat-label">Pending hires</div><div class="stat-value">${currentQueue.length}</div></div>
  `;

  const deptCounts = {};
  currentEmployees.forEach(e => { deptCounts[e.department] = (deptCounts[e.department] || 0) + 1; });
  const deptEl = document.getElementById("dash-departments");
  const depts = Object.entries(deptCounts).sort((a, b) => b[1] - a[1]);
  deptEl.innerHTML = depts.length
    ? depts.map(([dept, count]) => `
      <div class="compare-bar-row">
        <span>${escapeHtml(dept)}</span>
        <div class="compare-bar-track"><div class="compare-bar-fill" style="width:${(count / total) * 100}%"></div></div>
        <span>${count}</span>
      </div>`).join("")
    : `<div class="empty-state">no employees yet</div>`;

  const activityEl = document.getElementById("dash-activity");
  activityEl.innerHTML = currentStack.length
    ? currentStack.slice(0, 6).map(item =>
        `<div class="ds-list-plain">${escapeHtml(item.action)} — ${escapeHtml(item.employee.name)}</div>`
      ).join("")
    : `<div class="empty-state">no recent activity</div>`;
}

/* =========================================================
   Directory (Linked List)
   ========================================================= */
function renderListSchematic(employees) {
  const el = document.getElementById("list-schematic");
  if (!el) return;
  if (!employees.length) {
    el.innerHTML = `<div class="empty-state">list is empty — add a person above</div>`;
    return;
  }
  const nodes = employees.map((e, i) => `
    <div class="node-block">
      <div class="node-box">
        <span class="node-addr">0x${i.toString(16).padStart(2, "0")}</span>
        <div class="node-name">${escapeHtml(e.name)}</div>
        <div class="node-sub">id ${e.id} · ${escapeHtml(e.department)}</div>
      </div>
      <span class="node-arrow">→</span>
    </div>`).join("");
  el.innerHTML = nodes + `<div class="node-null">∅ NULL</div>`;
}

function renderEmployeeTable(employees, highlightId = null) {
  directoryOrder = employees;
  const tbody = document.querySelector("#employee-table tbody");
  if (!employees.length) {
    tbody.innerHTML = `<tr><td colspan="7" class="empty-state">no records match</td></tr>`;
    return;
  }
  tbody.innerHTML = employees.map(e => `
    <tr data-row-id="${e.id}" class="${String(e.id) === String(highlightId) ? "row-highlight" : ""}">
      <td>${e.id}</td>
      <td>${escapeHtml(e.name)}</td>
      <td>${escapeHtml(e.department)}</td>
      <td>₹${Number(e.salary).toLocaleString("en-IN")}</td>
      <td>${e.manager_id ?? "—"}</td>
      <td>${isAdmin() ? `<button class="btn-icon" data-edit-id="${e.id}" title="Edit">✎</button>` : ""}</td>
      <td>${isAdmin() ? `<button class="btn-icon" data-id="${e.id}" title="Delete">✕</button>` : ""}</td>
    </tr>`).join("");

  tbody.querySelectorAll("[data-edit-id]").forEach(btn => {
    btn.addEventListener("click", () => {
      const emp = employees.find(e => String(e.id) === String(btn.dataset.editId));
      if (emp) openEditModal(emp);
    });
  });

  tbody.querySelectorAll(".btn-icon[data-id]").forEach(btn => {
    btn.addEventListener("click", () => {
      if (btn.dataset.confirming === "1") {
        guard(async () => {
          await api(`/employees/${btn.dataset.id}`, { method: "DELETE" });
          toast(`Deleted #${btn.dataset.id}`);
          await refreshCore();
        })();
        return;
      }
      btn.dataset.confirming = "1";
      btn.textContent = "confirm?";
      btn.classList.add("confirm");
      setTimeout(() => {
        if (btn.isConnected) {
          btn.dataset.confirming = "0";
          btn.textContent = "✕";
          btn.classList.remove("confirm");
        }
      }, 3000);
    });
  });

  if (highlightId) {
    const row = tbody.querySelector(`tr[data-row-id="${highlightId}"]`);
    if (row) row.scrollIntoView({ block: "center", behavior: "smooth" });
  }
}

/* =========================================================
   Edit employee modal (admin only) — reports to / training cost / benefit
   ========================================================= */
let editingEmployeeId = null;

function openEditModal(emp) {
  editingEmployeeId = emp.id;

  // Exclude the employee themself, plus anyone downstream of them in the
  // reporting chain — assigning either as manager would create a cycle.
  const descendants = new Set();
  (function collectDescendants(rootId) {
    for (const e of currentEmployees) {
      if (e.manager_id === rootId && !descendants.has(e.id)) {
        descendants.add(e.id);
        collectDescendants(e.id);
      }
    }
  })(emp.id);

  const sel = document.getElementById("e-manager");
  const others = currentEmployees.filter(e => e.id !== emp.id && !descendants.has(e.id));
  sel.innerHTML = `<option value="">No manager</option>` +
    others.map(e => `<option value="${e.id}">#${e.id} — ${escapeHtml(e.name)}</option>`).join("");
  sel.value = emp.manager_id != null ? String(emp.manager_id) : "";

  document.getElementById("e-cost").value = emp.training_cost ?? 1000;
  document.getElementById("e-benefit").value = emp.benefit ?? 5;
  document.getElementById("edit-modal-subtitle").textContent = `#${emp.id} — ${emp.name}`;

  document.getElementById("edit-modal-overlay").classList.remove("hidden");
}

function closeEditModal() {
  editingEmployeeId = null;
  document.getElementById("edit-modal-overlay").classList.add("hidden");
}

document.getElementById("edit-modal-cancel").addEventListener("click", closeEditModal);
document.getElementById("edit-modal-overlay").addEventListener("click", (e) => {
  if (e.target.id === "edit-modal-overlay") closeEditModal();
});

document.getElementById("edit-employee-form").addEventListener("submit", guard(async (e) => {
  e.preventDefault();
  if (editingEmployeeId == null) return;
  const managerVal = document.getElementById("e-manager").value;
  const costVal = document.getElementById("e-cost").value;
  const benefitVal = document.getElementById("e-benefit").value;

  await api(`/employees/${editingEmployeeId}`, {
    method: "PUT",
    body: JSON.stringify({
      manager_id: managerVal ? Number(managerVal) : null,
      training_cost: Number(costVal),
      benefit: Number(benefitVal),
    }),
  });

  toast(`Updated #${editingEmployeeId}`);
  closeEditModal();
  await refreshCore();
}));

async function loadEmployees() {
  const employees = await api("/employees");
  currentEmployees = employees;
  renderListSchematic(employees);
  renderEmployeeTable(employees);
  populateBonusEmployeeSelect(employees);
  renderTrainingTable(employees);
  renderDashboard();
  return employees;
}

async function refreshCore() {
  await Promise.all([loadEmployees(), loadQueue(), loadStack()]);
}

document.getElementById("add-employee-form").addEventListener("submit", guard(async (e) => {
  e.preventDefault();
  const managerVal = document.getElementById("f-manager").value;
  await api("/employees", {
    method: "POST",
    body: JSON.stringify({
      name: document.getElementById("f-name").value,
      department: document.getElementById("f-dept").value,
      salary: Number(document.getElementById("f-salary").value),
      manager_id: managerVal ? Number(managerVal) : null,
      training_cost: Number(document.getElementById("f-cost").value || 1000),
      benefit: Number(document.getElementById("f-benefit").value || 5),
    }),
  });
  e.target.reset();
  toast("Added");
  await refreshCore();
}));

document.getElementById("btn-undo").addEventListener("click", guard(async () => {
  await api("/undo-stack/pop", { method: "POST" });
  toast("Undone");
  await refreshCore();
}));

// ---- Search (name → linear, ID → binary) and sort, all acting on the Directory table ----
const statusEl = () => document.getElementById("directory-status");

const runNameSearch = debounce(guard(async () => {
  const q = document.getElementById("ls-query").value.trim();
  if (!q) {
    renderEmployeeTable(currentEmployees);
    statusEl().textContent = "";
    return;
  }
  const filtered = currentEmployees.filter(e => e.name.toLowerCase().includes(q.toLowerCase()));
  renderEmployeeTable(filtered);
  const res = await api(`/search/linear?name=${encodeURIComponent(q)}`);
  statusEl().textContent = res.match
    ? `Linear search found "${res.match.name}" after ${res.comparisons} comparison(s).`
    : `Linear search scanned ${res.comparisons} node(s) — no match.`;
}), 250);

document.getElementById("ls-query").addEventListener("input", runNameSearch);

document.getElementById("bs-id").addEventListener("input", debounce(guard(async () => {
  const idVal = document.getElementById("bs-id").value;
  if (!idVal) { statusEl().textContent = ""; return; }
  const id = Number(idVal);
  const res = await api(`/search/binary?id=${id}`);
  document.getElementById("ls-query").value = "";
  renderEmployeeTable(currentEmployees, res.match ? id : null);
  statusEl().textContent = res.match
    ? `Binary search found "${res.match.name}" in ${res.comparisons} comparison(s).`
    : `Binary search made ${res.comparisons} comparison(s) — no employee with that ID.`;
}), 300));

async function applySort() {
  const key = document.getElementById("sort-key").value;
  const algo = document.getElementById("sort-algo").value;
  if (!key) {
    renderEmployeeTable(currentEmployees);
    statusEl().textContent = "";
    return;
  }
  const res = await api(`/sort?algo=${algo}&key=${key}`);
  renderEmployeeTable(res.sorted);
  statusEl().textContent = `${res.algorithm} sort by ${res.key}: ${res.stats.comparisons} comparisons, ${res.stats.operations} operations.`;
}

document.getElementById("sort-key").addEventListener("change", guard(applySort));
document.getElementById("sort-algo").addEventListener("change", guard(applySort));

// ---- BST traversal + tree diagram (technical detail panel) ----
// Keys on whatever field the Team-table sort dropdown is currently set
// to ("" -> id, "salary", "name") — the same relative ordering as
// building a BST on ranks within that sort, without needing to compute
// ranks separately: comparisons only care about relative order, so
// comparing raw salary/name/id values gives the identical tree shape.
function currentTreeKey() {
  return document.getElementById("sort-key").value || "id";
}

const TREE_KEY_FUNCTIONS = {
  id: (emp) => emp.id,
  salary: (emp) => emp.salary,
  name: (emp) => emp.name.trim().toLowerCase(),
};

function compareKeys(a, b) {
  return typeof a === "string" ? a.localeCompare(b) : a - b;
}

function buildBST(employees, key) {
  // Insert in original creation order (currentEmployees, sorted by id)
  // — NOT in the order the table is currently displayed in. If insertion
  // order matched the key's sort order, the tree would still degenerate
  // into a line; keeping creation order is what makes salary/name keys
  // branch naturally instead of needing an artificial rebalance.
  const keyFn = TREE_KEY_FUNCTIONS[key];
  let root = null;
  function insert(node, emp) {
    const k = keyFn(emp);
    if (!node) return { id: emp.id, name: emp.name, key: k, left: null, right: null };
    const c = compareKeys(k, node.key);
    if (c < 0) node.left = insert(node.left, emp);
    else if (c > 0) node.right = insert(node.right, emp);
    return node;
  }
  employees.forEach(e => { root = insert(root, e); });
  return root;
}

function layoutBST(root) {
  const positions = [];
  const edges = [];
  let counter = 0;
  const spacingX = 78, spacingY = 76, marginX = 46, marginY = 36;
  function walk(node, depth) {
    if (!node) return;
    walk(node.left, depth + 1);
    const x = marginX + counter * spacingX;
    const y = marginY + depth * spacingY;
    counter++;
    node._pos = { x, y };
    positions.push({ id: node.id, name: node.name, x, y });
    walk(node.right, depth + 1);
    if (node.left) edges.push({ x1: x, y1: y, x2: node.left._pos.x, y2: node.left._pos.y });
    if (node.right) edges.push({ x1: x, y1: y, x2: node.right._pos.x, y2: node.right._pos.y });
  }
  walk(root, 0);
  const width = marginX * 2 + Math.max(0, counter - 1) * spacingX + 20;
  const height = positions.length ? Math.max(...positions.map(p => p.y)) + spacingY : 100;
  return { positions, edges, width, height };
}

function renderTreeSVG(root) {
  const wrap = document.getElementById("tree-svg-wrap");
  if (!root) { wrap.style.display = "none"; return; }
  const { positions, edges, width, height } = layoutBST(root);
  const edgeSvg = edges.map(e => `<line class="svg-edge" x1="${e.x1}" y1="${e.y1}" x2="${e.x2}" y2="${e.y2}"/>`).join("");
  const nodeSvg = positions.map(p => `
    <g>
      <circle class="svg-node-circle" cx="${p.x}" cy="${p.y}" r="20"><title>${escapeHtml(p.name)}</title></circle>
      <text class="svg-node-text" x="${p.x}" y="${p.y}">${p.id}</text>
      <text x="${p.x}" y="${p.y + 32}" text-anchor="middle" font-family="var(--font-mono)" font-size="9.5" fill="var(--muted)">${escapeHtml(p.name.split(" ")[0])}</text>
    </g>`).join("");
  wrap.style.display = "block";
  wrap.innerHTML = `<svg viewBox="0 0 ${width} ${height + 20}" width="${width}" height="${height + 20}">${edgeSvg}${nodeSvg}</svg>`;
}

document.getElementById("btn-load-tree").addEventListener("click", guard(async () => {
  const key = currentTreeKey();
  const res = await api(`/tree/traversals?key=${key}`);
  const grid = document.getElementById("traversal-grid");
  grid.innerHTML = "";
  const inorderLabel = { id: "Sorted by ID", salary: "Sorted by Salary", name: "Sorted by Name" }[key];
  const traversalLabels = { inorder: inorderLabel, preorder: "Top-Down Order", postorder: "Bottom-Up Order" };
  ["inorder", "preorder", "postorder"].forEach(kind => {
    const col = document.createElement("div");
    col.className = "traversal-col";
    col.innerHTML = `<h3>${traversalLabels[kind]}</h3>` +
      res[kind].map(e => `<div class="ds-list-plain">${e.id} · ${escapeHtml(e.name)}</div>`).join("");
    grid.appendChild(col);
  });
  const employees = currentEmployees.length ? currentEmployees : await loadEmployees();
  renderTreeSVG(buildBST(employees, key));
}));

// If the sort dropdown changes while the tree is already open, rebuild
// it so the diagram stays in sync without needing another click.
document.getElementById("sort-key").addEventListener("change", guard(async () => {
  if (document.getElementById("tree-svg-wrap").style.display === "none") return;
  document.getElementById("btn-load-tree").click();
}));

/* =========================================================
   Hiring (Queue)
   ========================================================= */
function renderQueue(queue) {
  const el = document.getElementById("queue-list");
  if (!queue.length) {
    el.innerHTML = `<div class="empty-state">no candidates waiting</div>`;
    return;
  }
  const slots = queue.map(item =>
    `<div class="queue-slot">${escapeHtml(item.name)}${item.role ? " · " + escapeHtml(item.role) : ""}${item.salary ? " · ₹" + Number(item.salary).toLocaleString("en-IN") : ""}</div>`
  ).join('<span style="color:var(--muted-dim);align-self:center;">→</span>');
  el.innerHTML = `<span class="queue-marker">front</span>${slots}<span class="queue-marker">back</span>`;
}

async function loadQueue() {
  // Hiring (and its API) is admin-only — don't even ask for employees,
  // since the endpoint would just 403.
  if (!isAdmin()) {
    currentQueue = [];
    renderDashboard();
    return;
  }
  const queue = await api("/onboarding-queue");
  currentQueue = queue;
  renderQueue(queue);
  renderDashboard();
}

async function loadStack() {
  const stack = await api("/undo-stack");
  currentStack = stack;
  renderDashboard();
}

document.getElementById("enqueue-form").addEventListener("submit", guard(async (e) => {
  e.preventDefault();
  const managerVal = document.getElementById("q-manager").value;
  await api("/onboarding-queue", {
    method: "POST",
    body: JSON.stringify({
      name: document.getElementById("q-name").value,
      role: document.getElementById("q-role").value,
      salary: Number(document.getElementById("q-salary").value || 0),
      manager_id: managerVal ? Number(managerVal) : null,
      training_cost: Number(document.getElementById("q-cost").value || 1000),
      benefit: Number(document.getElementById("q-benefit").value || 5),
    }),
  });
  e.target.reset();
  toast("Added to queue");
  await loadQueue();
}));

document.getElementById("btn-approve").addEventListener("click", guard(async () => {
  await api("/onboarding-queue/approve", { method: "POST" });
  toast("Hire approved");
  await loadQueue();
  await loadEmployees();
}));

/* =========================================================
   Org Chart (Graph)
   ========================================================= */
function buildGraphLayout(edges) {
  const nodeIds = new Set();
  edges.forEach(([a, b]) => { nodeIds.add(a); nodeIds.add(b); });
  const indeg = {}; nodeIds.forEach(id => indeg[id] = 0);
  const adj = {}; nodeIds.forEach(id => adj[id] = []);
  edges.forEach(([a, b]) => { adj[a].push(b); indeg[b] = (indeg[b] || 0) + 1; });
  const roots = [...nodeIds].filter(id => !indeg[id]);
  const levels = {};
  const queue = roots.map(id => ({ id, depth: 0 }));
  roots.forEach(id => levels[id] = 0);
  const seen = new Set(roots);
  while (queue.length) {
    const { id, depth } = queue.shift();
    (adj[id] || []).forEach(n => {
      if (!seen.has(n)) { seen.add(n); levels[n] = depth + 1; queue.push({ id: n, depth: depth + 1 }); }
    });
  }
  [...nodeIds].forEach(id => { if (!(id in levels)) levels[id] = 0; });
  const byLevel = {};
  nodeIds.forEach(id => { const l = levels[id]; (byLevel[l] = byLevel[l] || []).push(id); });
  const spacingX = 118, spacingY = 92, marginX = 60, marginY = 40;
  const positions = {};
  Object.keys(byLevel).sort((a, b) => a - b).forEach(lvlKey => {
    byLevel[lvlKey].forEach((id, i) => { positions[id] = { x: marginX + i * spacingX, y: marginY + Number(lvlKey) * spacingY }; });
  });
  const maxInLevel = Math.max(1, ...Object.values(byLevel).map(a => a.length));
  const width = marginX * 2 + Math.max(0, maxInLevel - 1) * spacingX + 40;
  const height = marginY * 2 + Math.max(0, Object.keys(byLevel).length - 1) * spacingY + 20;
  return { nodeIds: [...nodeIds], positions, width, height };
}

function employeeName(id) {
  const e = currentEmployees.find(e => e.id === Number(id));
  return e ? e.name : `#${id}`;
}

function renderGraphSVG(edges) {
  const wrap = document.getElementById("graph-svg-wrap");
  if (!edges.length) { wrap.style.display = "none"; return; }
  const { nodeIds, positions, width, height } = buildGraphLayout(edges);
  const edgeSvg = edges.map(([a, b]) => {
    const p1 = positions[a], p2 = positions[b];
    if (!p1 || !p2) return "";
    return `<line id="graph-edge-${a}-${b}" class="svg-edge" x1="${p1.x}" y1="${p1.y}" x2="${p2.x}" y2="${p2.y}" marker-end="url(#arrow)"/>`;
  }).join("");
  const nodeSvg = nodeIds.map(id => {
    const p = positions[id];
    const name = employeeName(id);
    return `
    <g>
      <circle id="graph-node-${id}" class="svg-node-circle graph" cx="${p.x}" cy="${p.y}" r="20"><title>${escapeHtml(name)}</title></circle>
      <text class="svg-node-text" x="${p.x}" y="${p.y}">${id}</text>
      <text x="${p.x}" y="${p.y + 32}" text-anchor="middle" font-family="var(--font-mono)" font-size="9.5" fill="var(--muted)">${escapeHtml(name.split(" ")[0])}</text>
    </g>`;
  }).join("");
  wrap.style.display = "block";
  wrap.innerHTML = `
    <svg viewBox="0 0 ${width} ${height + 20}" width="${width}" height="${height + 20}">
      <defs>
        <marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
          <path d="M0,0 L8,4 L0,8 z" fill="var(--line)"/>
        </marker>
      </defs>
      ${edgeSvg}${nodeSvg}
    </svg>`;
}

async function loadGraphEdges() {
  const edges = await api("/graph/edges");
  renderGraphSVG(edges);
}

async function animateTraversal(order) {
  const buttons = [document.getElementById("btn-bfs"), document.getElementById("btn-dfs")];
  buttons.forEach(b => b.disabled = true);
  document.querySelectorAll(".svg-node-circle.visited, .svg-node-circle.current")
    .forEach(n => n.classList.remove("visited", "current"));
  document.querySelectorAll(".svg-edge.visited").forEach(e => e.classList.remove("visited"));

  for (let i = 0; i < order.length; i++) {
    const id = order[i];
    const node = document.getElementById(`graph-node-${id}`);
    if (i > 0) {
      const prev = order[i - 1];
      const edge = document.getElementById(`graph-edge-${prev}-${id}`) || document.getElementById(`graph-edge-${id}-${prev}`);
      if (edge) edge.classList.add("visited");
      const prevNode = document.getElementById(`graph-node-${prev}`);
      if (prevNode) { prevNode.classList.remove("current"); prevNode.classList.add("visited"); }
    }
    if (node) node.classList.add("current");
    await new Promise(r => setTimeout(r, 420));
  }
  const last = document.getElementById(`graph-node-${order[order.length - 1]}`);
  if (last) { last.classList.remove("current"); last.classList.add("visited"); }
  buttons.forEach(b => b.disabled = false);
}

document.getElementById("btn-bfs").addEventListener("click", guard(async () => {
  const id = document.getElementById("graph-start").value;
  if (!id) return;
  const res = await api(`/graph/bfs/${id}`);
  document.getElementById("graph-result").innerHTML = `<span class="ok">Reporting levels from #${id}:</span> ${res.map(employeeName).join(" → ")}`;
  await animateTraversal(res);
}));

document.getElementById("btn-dfs").addEventListener("click", guard(async () => {
  const id = document.getElementById("graph-start").value;
  if (!id) return;
  const res = await api(`/graph/dfs/${id}`);
  document.getElementById("graph-result").innerHTML = `<span class="ok">Chain of command from #${id}:</span> ${res.map(employeeName).join(" → ")}`;
  await animateTraversal(res);
}));

/* =========================================================
   Payroll & Training
   ========================================================= */

// ---- Bonus formula (Stack) ----
function simulatePostfix(expression) {
  const tokens = expression.trim().split(/\s+/).filter(Boolean);
  const stack = [];
  const steps = [];
  for (const tok of tokens) {
    if (!isNaN(Number(tok)) && tok !== "") {
      stack.push(Number(tok));
      steps.push({ token: tok, action: "push", snapshot: [...stack] });
    } else if (["+", "-", "*", "/"].includes(tok)) {
      if (stack.length < 2) {
        steps.push({ token: tok, action: "error — not enough operands", snapshot: [...stack] });
        return { steps, error: true };
      }
      const b = stack.pop(), a = stack.pop();
      let r;
      if (tok === "+") r = a + b;
      else if (tok === "-") r = a - b;
      else if (tok === "*") r = a * b;
      else r = b === 0 ? NaN : a / b;
      stack.push(r);
      steps.push({ token: tok, action: `pop ${a}, ${b} → push ${r}`, snapshot: [...stack] });
    } else {
      steps.push({ token: tok, action: "unrecognized token", snapshot: [...stack] });
      return { steps, error: true };
    }
  }
  return { steps, error: stack.length !== 1, result: stack[0] };
}

function renderExprTrace(steps) {
  const el = document.getElementById("expr-trace");
  if (!steps.length) { el.innerHTML = ""; return; }
  el.innerHTML = steps.map((s, i) => `
    <div class="trace-row">
      <span class="mono s">#${i + 1}</span>
      <span class="trace-token">${escapeHtml(s.token)}</span>
      <span>${escapeHtml(s.action)} — stack: <span class="trace-stack">${s.snapshot.map(v => `<span>${v}</span>`).join("") || "<span>empty</span>"}</span></span>
    </div>`).join("");
}

function populateBonusEmployeeSelect(employees) {
  const sel = document.getElementById("bonus-employee-select");
  if (!sel) return;
  const prevValue = sel.value;
  sel.innerHTML = employees.length
    ? employees.map(e => `<option value="${e.id}">#${e.id} — ${escapeHtml(e.name)} (₹${Number(e.salary).toLocaleString("en-IN")})</option>`).join("")
    : `<option value="">no employees yet</option>`;
  if (employees.some(e => String(e.id) === prevValue)) sel.value = prevValue;
}

// Both the friendly percent/flat form and the advanced raw-postfix form
// end up here — same stack evaluation either way, only the result
// message (and whether we can show "total payout") differs.
async function runExpression(expression, meta) {
  const box = document.getElementById("expr-result");
  const local = simulatePostfix(expression);
  renderExprTrace(local.steps);
  try {
    const res = await api("/expression/evaluate", {
      method: "POST",
      body: JSON.stringify({ expression }),
    });
    const bonus = Number(res.result);
    if (meta) {
      const total = meta.emp.salary + bonus;
      box.innerHTML = `
        <span class="ok">${escapeHtml(meta.emp.name)}'s bonus: ₹${bonus.toLocaleString("en-IN")}
        <span style="color:var(--muted)">(${meta.pct}% of ₹${meta.emp.salary.toLocaleString("en-IN")} + ₹${meta.flat.toLocaleString("en-IN")} flat)</span></span>
        <div style="margin-top:4px;">Total payout: <strong>₹${total.toLocaleString("en-IN")}</strong></div>`;
    } else {
      box.innerHTML = `<span class="ok">Result: ₹${bonus.toLocaleString("en-IN")} <span style="color:var(--muted)">(${escapeHtml(res.expression)})</span></span>`;
    }
  } catch (err) {
    box.innerHTML = `<span class="no">Error: ${escapeHtml(err.message)}</span>`;
  }
}

document.getElementById("bonus-simple-form").addEventListener("submit", guard(async (e) => {
  e.preventDefault();
  const sel = document.getElementById("bonus-employee-select");
  const emp = currentEmployees.find(emp => String(emp.id) === sel.value);
  if (!emp) { toast("Add an employee first", "err"); return; }
  const pct = Number(document.getElementById("bonus-pct").value) || 0;
  const flat = Number(document.getElementById("bonus-flat").value) || 0;
  // Built as postfix under the hood — e.g. "95000 0.1 * 5000 +" — and
  // evaluated on the same stack as before, just no longer exposed as a
  // separate raw-formula box.
  const expression = `${emp.salary} ${pct / 100} * ${flat} +`;
  await runExpression(expression, { emp, pct, flat });
}));

// ---- Per-employee training budget table ----
function renderTrainingTable(employees) {
  const tbody = document.querySelector("#training-table tbody");
  const tfoot = document.querySelector("#training-table tfoot");
  if (!tbody) return;
  if (!employees.length) {
    tbody.innerHTML = `<tr><td colspan="5" class="empty-state">no employees yet</td></tr>`;
    if (tfoot) tfoot.innerHTML = "";
    return;
  }
  tbody.innerHTML = employees.map(e => `
    <tr>
      <td>${e.id}</td>
      <td>${escapeHtml(e.name)}</td>
      <td>${escapeHtml(e.department)}</td>
      <td>₹${Number(e.training_cost).toLocaleString("en-IN")}</td>
      <td>${e.benefit}</td>
    </tr>`).join("");
  const totalCost = employees.reduce((s, e) => s + Number(e.training_cost), 0);
  const totalBenefit = employees.reduce((s, e) => s + Number(e.benefit), 0);
  if (tfoot) tfoot.innerHTML = `
    <tr>
      <td colspan="3"><strong>Total (all employees)</strong></td>
      <td><strong>₹${totalCost.toLocaleString("en-IN")}</strong></td>
      <td><strong>${totalBenefit}</strong></td>
    </tr>`;
}

// ---- Training budget optimizer (DP / Greedy / Backtracking knapsack) ----
const ALGO_LABELS = {
  dp: "Dynamic programming",
  greedy: "Greedy",
  backtracking: "Backtracking",
};

document.getElementById("optimize-form").addEventListener("submit", guard(async (e) => {
  e.preventDefault();
  const budget = Number(document.getElementById("opt-budget").value);
  const algorithm = document.getElementById("opt-algorithm").value;
  const res = await api("/optimize/training-budget", {
    method: "POST",
    body: JSON.stringify({ budget, algorithm }),
  });

  document.getElementById("optimize-algo-badge").textContent = ALGO_LABELS[algorithm] || res.algorithm;

  // Third stat card differs per algorithm: DP shows the table it filled,
  // greedy shows how many candidates it ranked, backtracking shows how
  // much of the search tree it actually had to visit (post-pruning).
  let thirdStat = { label: "", value: "" };
  if (algorithm === "dp" && res.dp_table_size) {
    thirdStat = { label: "DP table", value: `${res.dp_table_size[0]}×${res.dp_table_size[1]}` };
  } else if (algorithm === "greedy" && res.steps) {
    thirdStat = { label: "Ranked", value: res.steps.length };
  } else if (algorithm === "backtracking" && res.nodes_visited !== undefined) {
    thirdStat = { label: "Nodes visited", value: res.nodes_visited };
  }

  const pct = budget > 0 ? Math.min(100, (res.total_cost / budget) * 100) : 0;
  document.getElementById("optimize-summary").innerHTML = `
    <div class="stat-cards">
      <div class="stat-card"><div class="stat-label">Selected</div><div class="stat-value">${res.selected.length}</div></div>
      <div class="stat-card"><div class="stat-label">Total benefit</div><div class="stat-value">${res.total_benefit}</div></div>
      ${thirdStat.label ? `<div class="stat-card"><div class="stat-label">${thirdStat.label}</div><div class="stat-value">${thirdStat.value}</div></div>` : ""}
    </div>
    <div class="budget-bar-track"><div class="budget-bar-fill" style="width:${pct}%"></div></div>
    <div class="budget-bar-label"><span>₹${res.total_cost.toLocaleString("en-IN")} spent</span><span>₹${budget.toLocaleString("en-IN")} budget</span></div>
  `;
  document.getElementById("optimize-chips").innerHTML = res.selected.map(e =>
    `<span class="chip">${escapeHtml(e.name)} — <b>₹${e.training_cost}</b> / benefit ${e.benefit}</span>`
  ).join("");
  const tbody = document.querySelector("#optimize-table tbody");
  tbody.innerHTML = res.selected.length
    ? res.selected.map(e => `<tr><td>${e.id}</td><td>${escapeHtml(e.name)}</td><td>₹${e.training_cost}</td><td>${e.benefit}</td></tr>`).join("")
    : `<tr><td colspan="4" class="empty-state">nothing fits this budget</td></tr>`;
}));

/* =========================================================
   Admin panel — Team + Audit Log (admin-only; endpoints are also
   enforced server-side, this is just the UI for them)
   ========================================================= */
async function loadAdminUsers() {
  const tbody = document.querySelector("#admin-users-table tbody");
  if (!tbody) return;
  const users = await api("/admin/users");
  const me = getUser();
  tbody.innerHTML = users.map(u => `
    <tr>
      <td>${u.id}</td>
      <td>${escapeHtml(u.name)}</td>
      <td>${escapeHtml(u.email)}</td>
      <td>${u.role === "admin" ? "Admin" : "Employee"}</td>
      <td>${u.created_at ? new Date(u.created_at).toLocaleDateString() : "—"}</td>
      <td>${u.id === me?.id ? "" : `<button class="btn btn-sm" data-reset-user="${u.id}" data-reset-email="${escapeHtml(u.email)}">Reset password</button>`}</td>
    </tr>
  `).join("") || `<tr><td colspan="6" class="empty-state">no accounts yet</td></tr>`;

  tbody.querySelectorAll("[data-reset-user]").forEach(btn => {
    btn.addEventListener("click", guard(async () => {
      const newPassword = window.prompt(`New password for ${btn.dataset.resetEmail} (min 8 characters):`);
      if (newPassword === null) return; // cancelled
      if (newPassword.length < 8) { toast("Password must be at least 8 characters", "err"); return; }
      await api(`/admin/users/${btn.dataset.resetUser}/reset-password`, {
        method: "POST",
        body: JSON.stringify({ new_password: newPassword }),
      });
      toast(`Password reset for ${btn.dataset.resetEmail}`);
      loadAdminAuditLog();
    }));
  });
}

async function loadAdminAuditLog() {
  const tbody = document.querySelector("#admin-audit-table tbody");
  if (!tbody) return;
  const entries = await api("/admin/audit-log?limit=200");
  tbody.innerHTML = entries.map(e => `
    <tr>
      <td class="mono s" style="white-space:nowrap;">${e.created_at ? new Date(e.created_at).toLocaleString() : "—"}</td>
      <td>${escapeHtml(e.user_name || e.user_email || "—")}</td>
      <td class="mono s">${escapeHtml(e.action)}</td>
      <td>${escapeHtml(e.details || "")}</td>
    </tr>
  `).join("") || `<tr><td colspan="4" class="empty-state">nothing logged yet</td></tr>`;
}

document.querySelector('.nav-item[data-tab="admin"]')?.addEventListener("click", guard(async () => {
  if (!isAdmin()) return;
  await Promise.all([loadAdminUsers(), loadAdminAuditLog()]);
}));
document.getElementById("btn-refresh-users")?.addEventListener("click", guard(loadAdminUsers));
document.getElementById("btn-refresh-audit")?.addEventListener("click", guard(loadAdminAuditLog));

/* =========================================================
   Init
   ========================================================= */
renderAccountBadge();
applyRoleRestrictions();
checkConnection();
refreshCore().then(() => loadGraphEdges());