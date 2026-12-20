screens.sector = async (el) => {
  const [sectors, me] = await Promise.all([api("/sectors"), api("/profile")]);
  const err = h("div");
  const pick = async (key) => {
    try { await api("/profile/sector", "PUT", {sector: key}); location.hash = "#/questionnaire"; }
    catch (e) { err.replaceChildren(msg("err", e.message)); }
  };
  el.append(h("div", {class: "card"}, h("h1", {}, "What kind of business do you run?"),
    h("p", {class: "muted"}, "We only ask questions that fit your business."), err,
    sectors.map(s => h("p", {}, h("button", {class: s.key === me.sector ? "primary" : "secondary",
      onclick: () => pick(s.key)}, s.label + (s.key === me.sector ? " (selected)" : ""))))));
};
