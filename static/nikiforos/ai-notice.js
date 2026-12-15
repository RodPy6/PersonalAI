/* Niki.4Ø4.OS: the notice about the small local model (with ai-notice.css). On its own, so it works
   whatever the rest of the page does. */
(function () {
  "use strict";
  /* ---------- the notice about the small local model ----------
     The first time the message box is clicked on each visit it pops up above the box with a short "blip"
     (made by the browser, no sound file) and stays until "Got it" or × is pressed. You can keep typing
     while it is open. It comes back on the next visit. */
  var doc = document, notice = doc.getElementById("ai-notice"), box = doc.getElementById("message"), shown = false;
  function blip() {
    try {
      var AC = window.AudioContext || window.webkitAudioContext; if (!AC) return;
      var ac = blip.ac || (blip.ac = new AC()); if (ac.state === "suspended") ac.resume();
      var t = ac.currentTime + .01;
      [[880, 0], [1320, .09]].forEach(function (n) {
        var o = ac.createOscillator(), g = ac.createGain();
        o.type = "sine"; o.frequency.setValueAtTime(n[0], t + n[1]);
        g.gain.setValueAtTime(0, t + n[1]); g.gain.linearRampToValueAtTime(.18, t + n[1] + .012); g.gain.exponentialRampToValueAtTime(.0001, t + n[1] + .16);
        o.connect(g); g.connect(ac.destination); o.start(t + n[1]); o.stop(t + n[1] + .18);
      });
    } catch (e) {}
  }
  function showNotice() {
    if (shown || !notice) return;
    shown = true; notice.hidden = false; blip();
  }
  if (notice && box) {
    box.addEventListener("pointerdown", showNotice);
    box.addEventListener("focus", showNotice);
    [].forEach.call(notice.querySelectorAll("[data-notice-close]"), function (b) {
      b.addEventListener("click", function () { notice.classList.add("is-leaving"); setTimeout(function () { notice.hidden = true; notice.classList.remove("is-leaving"); box.focus({ preventScroll: true }); }, 220); });
    });
  }
})();
