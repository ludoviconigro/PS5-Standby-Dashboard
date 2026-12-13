(function (global) {
  "use strict";
  var widgets = global.DashboardWidgets = global.DashboardWidgets || {};
  var pageNodes = [];
  var navigation = null;
  var lastStatus = {
    psn: { status: "not_checked", error: null },
    console: { status: "unknown" },
    activity: { status: "unknown", game: null, session_id: null, session_started_at: null }
  };

  function validPlacement(widget) {
    return widget && widget.position && widget.dimensions &&
      widget.position.column >= 1 && widget.position.column <= 12 &&
      widget.position.row >= 1 && widget.position.row <= 6 &&
      widget.dimensions.columns >= 1 && widget.dimensions.columns <= 12 &&
      widget.dimensions.rows >= 1 && widget.dimensions.rows <= 6;
  }
  function buildPage(page, track, dots, pageIndex) {
    var pageNode = document.createElement("section");
    pageNode.className = "dashboard-page";
    pageNode.setAttribute("aria-label", page.title);
    page.widgets.forEach(function (definition) {
      if (!validPlacement(definition) || !widgets[definition.type]) { return; }
      var node = document.createElement("section");
      node.className = "widget widget--" + definition.type;
      node.setAttribute("data-widget-id", definition.id);
      node.style.gridColumn = definition.position.column + " / span " + definition.dimensions.columns;
      node.style.gridRow = definition.position.row + " / span " + definition.dimensions.rows;
      pageNode.appendChild(node);
      pageNodes.push({ definition: definition, node: node });
      if (definition.type === "clock") { widgets.clock.render(node); }
      else if (definition.type === "controls") { widgets.controls.render(node); }
      else if (definition.type === "console-status") { widgets[definition.type].render(node, lastStatus); }
      else { node.innerHTML = ""; }
    });
    track.appendChild(pageNode);

    var dot = document.createElement("button");
    dot.className = "page-dot";
    dot.type = "button";
    dot.setAttribute("aria-label", "Apri pagina " + page.title);
    if (pageIndex === 0) { dot.setAttribute("aria-current", "page"); }
    dots.appendChild(dot);
  }
  function renderStatus(status) {
    lastStatus = status;
    pageNodes.forEach(function (entry) {
      var renderer = widgets[entry.definition.type];
      if (renderer && renderer.render) { renderer.render(entry.node, status); }
    });
  }
  function showConnectionError() {
    renderStatus({
      psn: { status: "unavailable", error: { message: "Server dashboard non raggiungibile." } },
      console: { status: "unknown" },
      activity: { status: "unknown", game: null, session_id: null, session_started_at: null }
    });
  }
  function poll() {
    global.DashboardAPI.readStatus(function (error, status) {
      if (error || !status || typeof status !== "object") { showConnectionError(); return; }
      renderStatus(status);
    });
  }
  function init(layout) {
    if (!layout || !layout.pages || layout.pages.length < 1) { showConnectionError(); return; }
    var track = document.getElementById("pages-track");
    var dots = document.getElementById("page-dots");
    layout.pages.forEach(function (page, index) { buildPage(page, track, dots, index); });
    navigation = global.DashboardNavigation.create(track, dots, layout.pages.length);
    navigation.bindSwipe(document.getElementById("pages-window"));
    dots.addEventListener("click", function (event) {
      var target = event.target;
      if (target && target.className.indexOf("page-dot") !== -1) {
        var children = dots.querySelectorAll("button");
        for (var i = 0; i < children.length; i += 1) {
          if (children[i] === target) { navigation.select(i); break; }
        }
      }
    }, false);
    document.addEventListener("keydown", function (event) {
      if (event.keyCode === 37) { navigation.select(0); }
      if (event.keyCode === 39) { navigation.select(1); }
    }, false);
    poll();
    global.setInterval(poll, 10000);
  }
  function loadLayout() {
    var request = new XMLHttpRequest();
    request.open("GET", "/layout.json", true);
    request.onreadystatechange = function () {
      if (request.readyState !== 4) { return; }
      if (request.status < 200 || request.status >= 300) { showConnectionError(); return; }
      try { init(JSON.parse(request.responseText)); }
      catch (error) { showConnectionError(); }
    };
    request.onerror = showConnectionError;
    request.send(null);
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", loadLayout, false);
  } else { loadLayout(); }
}(window));
