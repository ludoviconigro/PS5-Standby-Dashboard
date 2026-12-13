(function (global) {
  "use strict";
  function create(track, dots, pageCount) {
    var current = 0;
    function select(index) {
      if (index < 0) { index = 0; }
      if (index >= pageCount) { index = pageCount - 1; }
      current = index;
      track.style.transform = "translateX(-" + (100 * current) + "%)";
      var buttons = dots.querySelectorAll("button");
      for (var i = 0; i < buttons.length; i += 1) {
        if (i === current) { buttons[i].setAttribute("aria-current", "page"); }
        else { buttons[i].removeAttribute("aria-current"); }
      }
    }
    function bindSwipe(element) {
      var startX = null;
      var startY = null;
      element.addEventListener("touchstart", function (event) {
        if (!event.touches || event.touches.length !== 1) { return; }
        startX = event.touches[0].clientX;
        startY = event.touches[0].clientY;
      }, false);
      element.addEventListener("touchend", function (event) {
        if (startX === null || !event.changedTouches || !event.changedTouches.length) { return; }
        var dx = event.changedTouches[0].clientX - startX;
        var dy = event.changedTouches[0].clientY - startY;
        if (Math.abs(dx) > 55 && Math.abs(dx) > Math.abs(dy)) { select(current + (dx < 0 ? 1 : -1)); }
        startX = null;
        startY = null;
      }, false);
      element.addEventListener("touchcancel", function () { startX = null; startY = null; }, false);
    }
    return { select: select, bindSwipe: bindSwipe };
  }
  global.DashboardNavigation = { create: create };
}(window));
