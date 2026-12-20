screens.risk = async (el, key) => {
  const r = await api("/risks/" + key);
  el.append(h("p", {}, h("a", {href: "#/dashboard"}, "< Back to dashboard")),
    h("div", {class: "card"}, h("h1", {}, r.name),
      h("p", {class: r.level}, meter(r.score, r.level), " ", h("span", {class: "badge"}, r.level), " " + r.score + "/100"),
      h("h2", {}, "Why is it " + r.level.toLowerCase() + "?"),
      h("ul", {}, r.reasons.map(x => h("li", {}, x))),
      h("p", {}, h("a", {class: "btn", href: "#/actions/" + key}, "See action steps"))));
};
