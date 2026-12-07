/* T13-A hotkeys: A/D/S/F/Ctrl+Z/Esc — ignore when typing in inputs. */
(function () {
  function isTypingTarget(el) {
    if (!el) return false;
    const tag = (el.tagName || "").toLowerCase();
    if (tag === "input" || tag === "textarea" || tag === "select") return true;
    if (el.isContentEditable) return true;
    return false;
  }

  window.addEventListener(
    "keydown",
    function (ev) {
      if (isTypingTarget(ev.target)) return;
      if (ev.metaKey || ev.altKey) return;
      const key = ev.key;
      let payload = null;
      if (ev.ctrlKey && (key === "z" || key === "Z")) {
        payload = "CTRL_Z";
      } else if (!ev.ctrlKey && (key === "a" || key === "A")) {
        payload = "A";
      } else if (!ev.ctrlKey && (key === "d" || key === "D")) {
        payload = "D";
      } else if (!ev.ctrlKey && (key === "s" || key === "S")) {
        payload = "S";
      } else if (!ev.ctrlKey && (key === "f" || key === "F")) {
        payload = "F";
      } else if (key === "Escape") {
        payload = "ESC";
      }
      if (!payload) return;
      ev.preventDefault();
      const store = document.getElementById("hotkey-store");
      if (!store) return;
      /* Dash Store is driven via setProps when available */
      if (window.dash_clientside && window.dash_clientside.set_props) {
        const prev = (store._dashprivate_layout && store._dashprivate_layout.props.data) || {
          n: 0,
        };
        window.dash_clientside.set_props("hotkey-store", {
          data: { key: payload, n: (prev.n || 0) + 1 },
        });
      }
    },
    true
  );
})();
