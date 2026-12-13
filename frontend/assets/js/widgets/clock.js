(function (global) {
  "use strict";
  var registry = global.DashboardWidgets = global.DashboardWidgets || {};
  var months = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"];
  var weekdays = ["domenica", "lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato"];

  function pad(value) { return value < 10 ? "0" + value : String(value); }
  function update(timeNode, dateNode) {
    var now = new Date();
    timeNode.textContent = pad(now.getHours()) + ":" + pad(now.getMinutes());
    dateNode.textContent = weekdays[now.getDay()] + " " + now.getDate() + " " + months[now.getMonth()];
  }
  function render(container) {
    container.className += " clock-widget";
    container.innerHTML = "<div class=\"clock-label\">Ora</div><time class=\"clock-time\" aria-label=\"Ora locale\">--:--</time><div class=\"clock-date\"></div>";
    var timeNode = container.querySelector(".clock-time");
    var dateNode = container.querySelector(".clock-date");
    update(timeNode, dateNode);
    global.setInterval(function () { update(timeNode, dateNode); }, 1000);
  }
  registry.clock = { render: render };
}(window));
