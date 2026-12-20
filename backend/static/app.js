let token = sessionStorage.getItem("token");
const screens = {};
const loaded = {};
const root = document.getElementById("app");

async function api(path, method = "GET", body) {
  const headers = {"Content-Type": "application/json"};
  if (token) headers.Authorization = "Bearer " + token;
  const r = await fetch(path, {method, headers, body: body ? JSON.stringify(body) : undefined});
  let data = null;
  try { data = await r.json(); } catch (e) { /* no body */ }
  if (!r.ok) {
    let m = data && data.detail;
    if (Array.isArray(m)) m = m.map(x => x.msg).join(", ");
    const err = new Error(m || "Something went wrong.");
    err.status = r.status;
    throw err;
  }
  return data;
}

function h(tag, attrs = {}, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else if (k === "class") el.className = v;
    else if (v !== false && v != null) el.setAttribute(k, v === true ? "" : v);
  }
  for (const kid of kids.flat()) el.append(kid instanceof Node ? kid : document.createTextNode(kid ?? ""));
  return el;
}

function msg(kind, text) { return h("div", {class: "msg " + kind, role: "alert"}, text); }
function meter(score, level) {  // word + four bars, never colour alone
  const n = {Low: 1, Medium: 2, High: 3, Critical: 4}[level];
  return h("span", {class: "meter " + level, "aria-hidden": "true"},
    [1, 2, 3, 4].map(i => h("i", {class: i <= n ? "on" : ""})));
}

function setToken(t) {
  token = t;
  if (t) sessionStorage.setItem("token", t); else sessionStorage.removeItem("token");
  drawNav();
}

function drawNav() {
  const nav = document.getElementById("nav");
  nav.replaceChildren();
  if (!token) {
    nav.append(h("a", {href: "#/login"}, "Log in"), h("a", {href: "#/register"}, "Register"));
    return;
  }
  nav.append(h("a", {href: "#/sector"}, "Sector"), h("a", {href: "#/questionnaire"}, "Questionnaire"),
    h("a", {href: "#/review"}, "Review"), h("a", {href: "#/dashboard"}, "Dashboard"),
    h("a", {href: "#/actions"}, "Action steps"), h("a", {href: "#/admin"}, "Admin events"),
    h("button", {onclick: logout}, "Log out"));
}

async function logout() {
  try { await api("/auth/logout", "POST"); } catch (e) { /* ignore */ }
  setToken(null);
  location.hash = "#/login";
}

function loadScreen(name) {
  if (screens[name] || loaded[name]) return loaded[name];
  loaded[name] = new Promise((res, rej) => {
    const s = document.createElement("script");
    s.src = `/static/screens/${name}.js`;
    s.onload = res; s.onerror = () => rej(new Error("Screen not found"));
    document.head.append(s);
  });
  return loaded[name];
}

async function route() {
  const [, name, arg] = (location.hash || (token ? "#/dashboard" : "#/login")).split("/");
  const open = ["login", "register"];
  if (!token && !open.includes(name)) { location.hash = "#/login"; return; }
  root.replaceChildren(h("p", {class: "muted"}, "Loading..."));
  try {
    await loadScreen(name);
    root.replaceChildren();
    await screens[name](root, arg);
  } catch (e) {
    if (e.status === 401) { setToken(null); location.hash = "#/login"; return; }
    root.replaceChildren(msg("err", e.message));
  }
}

window.addEventListener("hashchange", route);
drawNav();
route();
