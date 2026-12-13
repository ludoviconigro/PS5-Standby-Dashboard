(function (global) {
  "use strict";
  var registry = global.DashboardWidgets = global.DashboardWidgets || {};
  function render(container, status) {
    var consoleStatus = status && status.console ? status.console.status : "unknown";
    var label = consoleStatus === "online" ? "Online" : "Non verificato";
    container.innerHTML = "<div class=\"console-status\"><h2 class=\"console-status-title\">Stato console</h2><div class=\"console-status-value\"></div></div>";
    container.querySelector(".console-status-value").textContent = label;
  }
  registry["console-status"] = { render: render };
}(window));
