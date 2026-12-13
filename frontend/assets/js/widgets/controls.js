(function (global) {
  "use strict";
  var registry = global.DashboardWidgets = global.DashboardWidgets || {};
  function render(container) {
    container.innerHTML = "<div class=\"controls-widget\"><div class=\"controls-row\"><button class=\"control-button\" type=\"button\" disabled>Accendi</button><button class=\"control-button\" type=\"button\" disabled>Riposo</button></div><p class=\"controls-note\">I comandi PS5 non sono ancora disponibili.</p><div class=\"experimental-label\">PS button sperimentale — non disponibile</div><button class=\"control-button\" type=\"button\" disabled>PS</button></div>";
  }
  registry.controls = { render: render };
}(window));
