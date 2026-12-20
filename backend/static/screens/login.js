screens.login = (el) => {
  const err = h("div"), email = h("input", {type: "email", id: "email", autocomplete: "email"}),
    pw = h("input", {type: "password", id: "pw", autocomplete: "current-password"});
  const go = async () => {
    err.replaceChildren();
    try {
      const t = await api("/auth/login", "POST", {email: email.value, password: pw.value});
      setToken(t.access_token);
      location.hash = "#/dashboard";
    } catch (e) { err.replaceChildren(msg("err", e.message)); }  // shows the "account locked" message
  };
  el.append(h("div", {class: "card"}, h("h1", {}, "Log in"),
    h("label", {for: "email"}, "Email"), email, h("label", {for: "pw"}, "Password"), pw, err,
    h("p", {}, h("button", {class: "primary", onclick: go}, "Log in")),
    h("p", {class: "muted"}, "New here? ", h("a", {href: "#/register"}, "Create an account"))));
};
