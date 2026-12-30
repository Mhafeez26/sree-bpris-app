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
  // SREE-14: describe the business in own words; AI only pre-selects answers, the owner confirms and saves
  const aiBox = h("textarea", {id: "ai-text", rows: "4", style: "width:100%", maxlength: "2000",
    placeholder: "Example: We sell clothes online. Most orders come from one client and we have one supplier."});
  const aiMsg = h("div");
  const aiFill = async () => {
    aiMsg.replaceChildren(msg("", "Reading your text..."));
    try {
      const r = await api("/profile/ai-fill", "POST", {description: aiBox.value});
      for (const [key, val] of Object.entries(r.suggestions)) {
        const c = form.querySelector(`input[name="${key}"][value="${val}"]`);
        if (c) c.checked = true;
      }
      aiMsg.replaceChildren(msg("ok", `AI suggested ${r.count} answers. Check every answer, change what is wrong, then press Save and review. Nothing is saved yet.`));
    } catch (e) { aiMsg.replaceChildren(msg("err", e.message)); }
  };
  const save = async () => {
    err.replaceChildren();
    try {
      const r = await api("/profile/answers", "PUT", {answers: collect()});
      location.hash = "#/review";
    } catch (e) { err.replaceChildren(msg("err", e.message)); }
  };
  el.append(h("h1", {}, "Tell us about your business"), h("div", {id: "ai-slot", class: "card"}, h("h2", {}, "Describe your business (optional)"), aiBox,
    h("p", {}, h("button", {class: "secondary", onclick: aiFill}, "Fill with AI")), aiMsg), form, err,
    h("p", {}, h("button", {class: "primary", onclick: save}, "Save and review")));
};
