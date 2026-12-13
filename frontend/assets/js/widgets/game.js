(function (global) {
  "use strict";
  var registry = global.DashboardWidgets = global.DashboardWidgets || {};

  function allowedImageUrl(value) {
    return typeof value === "string" && /^https?:\/\//i.test(value);
  }
  function showMessage(container, text, isError) {
    container.innerHTML = "<div class=\"game-message\"></div>";
    var message = container.querySelector(".game-message");
    message.textContent = text;
    if (isError) { message.className += " game-message--error"; }
  }
  function render(container, status) {
    var psn = status && status.psn;
    var activity = status && status.activity;
    var game = activity && activity.game;
    if (!psn || psn.status === "unavailable") {
      container.hidden = false;
      showMessage(container, psn && psn.error ? psn.error.message : "Dati PSN non disponibili.", true);
      return;
    }
    if (psn.status === "not_checked") {
      container.hidden = false;
      showMessage(container, "In attesa dei dati PSN…", false);
      return;
    }
    if (!activity || activity.status === "idle") {
      container.hidden = true;
      return;
    }
    if (activity.status === "unknown") {
      container.hidden = false;
      showMessage(container, "Attività PSN non disponibile.", false);
      return;
    }
    if (activity.status === "metadata_incomplete" || !game || !game.title) {
      container.hidden = false;
      showMessage(container, "Gioco rilevato, ma i dettagli non sono disponibili.", false);
      return;
    }
    container.hidden = false;
    container.innerHTML = "<div class=\"eyebrow\">In riproduzione</div><div class=\"artwork-slot\"></div><h2 class=\"game-title\"></h2>";
    container.querySelector(".game-title").textContent = game.title;
    var slot = container.querySelector(".artwork-slot");
    if (allowedImageUrl(game.icon_url)) {
      var image = document.createElement("img");
      image.className = "game-artwork";
      image.alt = "Icona di " + game.title;
      image.onload = function () { slot.innerHTML = ""; slot.appendChild(image); };
      image.onerror = function () {
        slot.innerHTML = "<div class=\"game-artwork-placeholder\">Copertina non disponibile</div>";
      };
      image.src = game.icon_url;
      return;
    }
    slot.innerHTML = "<div class=\"game-artwork-placeholder\">Copertina non disponibile</div>";
  }
  registry.game = { render: render };
}(window));
