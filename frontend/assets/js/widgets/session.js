(function (global) {
  "use strict";
  var registry = global.DashboardWidgets = global.DashboardWidgets || {};
  function pad(value) { return value < 10 ? "0" + value : String(value); }
  function formatElapsed(milliseconds) {
    var total = Math.max(0, Math.floor(milliseconds / 1000));
    var hours = Math.floor(total / 3600);
    var minutes = Math.floor((total % 3600) / 60);
    var seconds = total % 60;
    return pad(hours) + ":" + pad(minutes) + ":" + pad(seconds);
  }
  function render(container, status) {
    var activity = status && status.activity;
    var start = activity && activity.session_started_at ? Date.parse(activity.session_started_at) : NaN;
    if (!activity || activity.status !== "playing" || !isFinite(start)) {
      container.hidden = true;
      return;
    }
    container.hidden = false;
    container.innerHTML = "<div class=\"session-dot\"></div><div><div class=\"session-caption\">Durata sessione</div><div class=\"session-time\"></div></div>";
    var time = container.querySelector(".session-time");
    function update() { time.textContent = formatElapsed(new Date().getTime() - start); }
    update();
    if (container._timer) { global.clearInterval(container._timer); }
    container._timer = global.setInterval(update, 1000);
  }
  registry.session = { render: render };
}(window));
