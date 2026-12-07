/* T13-A R2: suppress edit clicks that follow a real pan/zoom drag gesture. */
(function () {
  const THRESHOLD_PX = 6;
  let startX = 0;
  let startY = 0;
  let dragging = false;

  function setSuppress(flag) {
    window.__saDragSuppress = flag;
    if (!(window.dash_clientside && window.dash_clientside.set_props)) return;
    window.dash_clientside.set_props("drag-guard-store", {
      data: { suppress: flag, n: Date.now() },
    });
  }

  function onPointerDown(ev) {
    const graph = ev.target && ev.target.closest && ev.target.closest(".js-plotly-plot");
    if (!graph) return;
    startX = ev.clientX;
    startY = ev.clientY;
    dragging = false;
    setSuppress(false);
  }

  function onPointerMove(ev) {
    const graph = ev.target && ev.target.closest && ev.target.closest(".js-plotly-plot");
    if (!graph) return;
    if (Math.abs(ev.clientX - startX) > THRESHOLD_PX || Math.abs(ev.clientY - startY) > THRESHOLD_PX) {
      dragging = true;
      setSuppress(true);
    }
  }

  function onPointerUp() {
    if (!dragging) {
      setSuppress(false);
      return;
    }
    // Keep suppress briefly so the trailing Plotly clickData is ignored.
    setTimeout(function () {
      setSuppress(false);
      dragging = false;
    }, 250);
  }

  window.addEventListener("pointerdown", onPointerDown, true);
  window.addEventListener("pointermove", onPointerMove, true);
  window.addEventListener("pointerup", onPointerUp, true);
})();
