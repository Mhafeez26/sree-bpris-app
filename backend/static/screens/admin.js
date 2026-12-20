screens.admin = async (el) => {
  const err = h("div"), title = h("input", {type: "text", id: "t"}), desc = h("textarea", {id: "d", rows: "3"}),
    sector = h("select", {id: "s"}, h("option", {value: ""}, "All sectors"));
  (await api("/sectors")).forEach(s => sector.append(h("option", {value: s.key}, s.label)));
  const list = h("div");
  const draw = async () => {
    try {
      const d = await api("/admin/events");
      list.replaceChildren(...d.events.map(e => h("div", {class: "card"}, h("strong", {}, e.title),
        h("div", {class: "muted"}, (e.sector || "All sectors") + " - " + e.created_at.slice(0, 10)), h("div", {}, e.description))));
    } catch (e) { err.replaceChildren(msg("err", e.message)); }
  };
  const add = async () => {
    err.replaceChildren();
    try {
      await api("/admin/events", "POST", {title: title.value, description: desc.value, sector: sector.value || null});
      title.value = ""; desc.value = ""; await draw();
    } catch (e) { err.replaceChildren(msg("err", e.message)); }
  };
  el.append(h("div", {class: "card"}, h("h1", {}, "World events (admin)"),
    h("label", {for: "t"}, "Title"), title, h("label", {for: "d"}, "What happened and why it matters"), desc,
    h("label", {for: "s"}, "Affects"), sector, err, h("p", {}, h("button", {class: "primary", onclick: add}, "Add event"))),
    list);
  await draw();
};
