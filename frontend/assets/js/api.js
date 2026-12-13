(function (global) {
  "use strict";

  function readStatus(callback) {
    var request = new XMLHttpRequest();
    var completed = false;
    function finish(error, data) {
      if (completed) { return; }
      completed = true;
      callback(error, data);
    }
    request.open("GET", "/stato", true);
    request.timeout = 8000;
    request.onreadystatechange = function () {
      if (request.readyState !== 4) { return; }
      if (request.status < 200 || request.status >= 300) {
        finish("server", null);
        return;
      }
      try {
        finish(null, JSON.parse(request.responseText));
      } catch (error) {
        finish("json", null);
      }
    };
    request.onerror = function () { finish("network", null); };
    request.ontimeout = function () { finish("timeout", null); };
    try { request.send(null); } catch (error) { finish("network", null); }
  }

  global.DashboardAPI = { readStatus: readStatus };
}(window));
