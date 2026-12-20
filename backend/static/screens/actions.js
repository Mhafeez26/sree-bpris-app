screens.actions = async (el, key) => {
  if (key) {
    const d = await api(`/risks/${key}/actions`);
    el.append(h("p", {}, h("a", {href: "#/risk/" + key}, "< Back to the risk")), h("h1", {}, "What to do next"),
      d.steps.length ? h("ol", {}, d.steps.map(s => h("li", {}, s))) : h("p", {class: "muted"}, d.message));
    return;
  }
  const d = await api("/actions");
  el.append(h("h1", {}, "Action steps"), d.actions.length ? "" : h("p", {class: "muted"}, "No Medium or higher risks yet."),
    ...d.actions.map(a => h("div", {class: "card"}, h("div", {class: "row"}, h("strong", {}, a.name),
      h("span", {class: "badge " + a.level}, a.level)), h("ol", {}, a.steps.map(s => h("li", {}, s))))));
};
