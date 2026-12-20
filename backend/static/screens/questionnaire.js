screens.questionnaire = async (el) => {
  const data = await api("/questionnaire");
  const err = h("div"), form = h("div");
  const radios = {};
  for (const cat of data.categories) {
    const box = h("div", {class: "card"}, h("h2", {}, cat.name));
    for (const q of cat.questions) {
      const opts = [...q.options.map((o, i) => [i, o]), ["dk", "I don't know"]];
      box.append(h("fieldset", {style: "border:0;padding:0;margin:0 0 14px"},
        h("legend", {style: "font-weight:600"}, q.question), h("div", {class: "muted"}, "Why we ask: " + q.help),
        opts.map(([val, label]) => h("label", {class: "opt"},
          h("input", {type: "radio", name: q.key, value: String(val), checked: data.answers[q.key] === val}), " " + label))));
      radios[q.key] = q.key;
    }
    form.append(box);
  }
  const collect = () => {
    const answers = {};
    for (const key of Object.keys(radios)) {
      const c = form.querySelector(`input[name="${key}"]:checked`);
      if (c) answers[key] = c.value === "dk" ? "dk" : Number(c.value);
    }
    return answers;
  };
  const save = async () => {
    err.replaceChildren();
    try {
      const r = await api("/profile/answers", "PUT", {answers: collect()});
      location.hash = "#/review";
    } catch (e) { err.replaceChildren(msg("err", e.message)); }
  };
  el.append(h("h1", {}, "Tell us about your business"), h("div", {id: "ai-slot"}), form, err,
    h("p", {}, h("button", {class: "primary", onclick: save}, "Save and review")));
};
