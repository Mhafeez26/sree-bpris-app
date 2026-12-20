screens.register = (el) => {
  const err = h("div"), email = h("input", {type: "email", id: "email", required: true, autocomplete: "email"}),
    pw = h("input", {type: "password", id: "pw", required: true, autocomplete: "new-password"});
  const go = async () => {
    err.replaceChildren();
    try {
      await api("/auth/register", "POST", {email: email.value, password: pw.value});
      const t = await api("/auth/login", "POST", {email: email.value, password: pw.value});
      setToken(t.access_token);
      location.hash = "#/sector";
    } catch (e) { err.replaceChildren(msg("err", e.message)); }
  };
  el.append(h("div", {class: "card"}, h("h1", {}, "Create your account"),
    h("p", {class: "muted"}, "Your answers stay private. Use at least 8 characters for your password."),
    h("label", {for: "email"}, "Email"), email, h("label", {for: "pw"}, "Password"), pw, err,
    h("p", {}, h("button", {class: "primary", onclick: go}, "Create account")),
    h("p", {class: "muted"}, "Already registered? ", h("a", {href: "#/login"}, "Log in"))));
};
