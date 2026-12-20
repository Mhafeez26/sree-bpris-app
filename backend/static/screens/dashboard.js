screens.dashboard = async (el) => {
  const d = await api("/risks");
  if (!d.risks.length) {
    el.append(h("div", {class: "card"}, h("h1", {}, "No results yet"),
      h("p", {}, "Answer the questions and submit them to see your risks."),
      h("a", {class: "btn", href: "#/questionnaire"}, "Go to the questionnaire")));
    return;
  }
  el.append(h("h1", {}, "Your risks"), h("p", {class: "muted"}, "Highest risk first. Open a risk to see why."),
    ...d.risks.map(r => h("div", {class: "card"}, h("a", {class: "risk", href: "#/risk/" + r.key},
      h("div", {class: "row"}, h("strong", {}, r.name),
        h("span", {class: r.level}, meter(r.score, r.level), " ", h("span", {class: "badge"}, r.level), " " + r.score + "/100")),
      h("div", {class: "muted"}, r.category)))),
    await eventsBox());
};

async function eventsBox() {
  const d = await api("/events");
  if (!d.events.length) return "";
  return h("div", {class: "card"}, h("h2", {}, "World events that may affect your sector"),
    d.events.map(e => h("div", {}, h("strong", {}, e.title), h("div", {class: "muted"}, e.description))));
}
