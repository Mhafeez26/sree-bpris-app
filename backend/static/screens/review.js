screens.review = async (el) => {
  const d = await api("/profile/review");
  const err = h("div");
  const submit = async () => {
    err.replaceChildren();
    try { await api("/profile/submit", "POST"); location.hash = "#/dashboard"; }
    catch (e) { err.replaceChildren(msg("err", e.message)); }
  };
  let last = "";
  const rows = [];
  for (const i of d.items) {
    if (i.category !== last) { rows.push(h("h2", {}, i.category)); last = i.category; }
    rows.push(h("div", {class: "card row"}, h("div", {}, h("div", {}, i.question),
      h("strong", {}, i.answered ? i.answer : "Not answered yet")),
      h("a", {href: "#/questionnaire"}, "Change")));
  }
  el.append(h("h1", {}, "Review your answers"),
    d.missing ? msg("err", `${d.missing} question(s) are not answered yet.`) : msg("ok", "All questions are answered."),
    ...rows, err, h("p", {}, h("button", {class: "primary", onclick: submit}, "Submit and see my risks")));
};
