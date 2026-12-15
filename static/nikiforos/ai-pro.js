/* Niki.4Ø4.OS: the finish on the chat (with ai-pro.css). personal_ai.js still does all the talking
   to Flask and runs the thinking / speaking pictures; this file only dresses what it puts on the page:
     - each message gets the assistant's picture, the time, and a copy button; code blocks get a title
       bar with the language and their own copy button
     - the welcome screen greets by the time of day; its four cards start a message for you
     - the list of conversations can be searched
     - the send button wakes up when there is something to send; a button brings you back to the
       latest message when you have scrolled up                                                    */
(function () {
  "use strict";
  var doc = document, shell = doc.getElementById("shell");
  if (!shell) return;
  var L = shell.dataset;
  var list = doc.getElementById("messages"), inner = doc.getElementById("messages-inner");
  var form = doc.getElementById("composer"), input = doc.getElementById("message");
  var COPY = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="9" y="9" width="11" height="11" rx="2.5"/><path d="M5 15V6.5A2.5 2.5 0 0 1 7.5 4H15"/></svg>';
  var DONE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m5 12.5 4.5 4.5L19 7.5"/></svg>';

  function copy(text, btn) {
    var ok = function () {
      var label = btn.querySelector("span");
      btn.classList.add("is-done"); btn.firstChild.outerHTML = DONE; if (label) label.textContent = L.labelCopied;
      clearTimeout(btn._t); btn._t = setTimeout(function () { btn.classList.remove("is-done"); btn.firstChild.outerHTML = COPY; if (label) label.textContent = L.labelCopy; }, 1600);
    };
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(ok, function () {});
    else {                                                // older browsers
      var ta = doc.createElement("textarea"); ta.value = text; ta.style.cssText = "position:fixed;opacity:0"; doc.body.appendChild(ta); ta.select();
      try { doc.execCommand("copy"); ok(); } catch (e) {} ta.remove();
    }
  }
  function copyBtn(cls, withLabel) {
    var b = doc.createElement("button"); b.type = "button"; b.className = cls; b.innerHTML = COPY + (withLabel ? "<span></span>" : "");
    if (withLabel) b.lastChild.textContent = L.labelCopy;
    b.setAttribute("aria-label", L.labelCopy); b.title = L.labelCopy;
    return b;
  }

  /* ---------- dress each message as it arrives ---------- */
  function codeBlocks(body) {
    [].forEach.call(body.querySelectorAll("pre"), function (pre) {
      if (pre.parentNode.classList.contains("code")) return;
      var code = pre.querySelector("code"), m = code && /language-([\w+#.-]+)/.exec(code.className || "");
      var box = doc.createElement("div"); box.className = "code";
      var bar = doc.createElement("div"); bar.className = "code__bar";
      var lang = doc.createElement("span"); lang.className = "code__lang"; lang.textContent = m ? m[1] : L.labelCode;
      var btn = copyBtn("code__copy", true);
      btn.addEventListener("click", function () { copy((code || pre).innerText.replace(/\n$/, ""), btn); });
      bar.appendChild(lang); bar.appendChild(btn);
      pre.parentNode.insertBefore(box, pre); box.appendChild(bar); box.appendChild(pre);
    });
  }
  function dress(msg) {
    if (msg._dressed) return; msg._dressed = true;
    var ai = msg.classList.contains("msg--ai"), body = msg.querySelector(".msg__body"), typing = msg.querySelector(".typing");
    var old = inner.classList.contains("no-anim");          // history loaded with the page: no clock time to show
    if (ai) {
      var av = doc.createElement("span"); av.className = "msg__avatar"; av.setAttribute("aria-hidden", "true");
      var img = doc.createElement("img"); img.src = L.avatar; img.alt = ""; av.appendChild(img);
      msg.insertBefore(av, msg.firstChild);
    }
    if (typing) {                                           // the waiting dots get a word next to them
      msg.classList.add("msg--thinking");
      var word = doc.createElement("span"); word.className = "typing__label"; word.textContent = L.labelThinking; typing.appendChild(word);
      return;
    }
    if (!body) return;
    if (!old) {
      var who = msg.querySelector(".msg__who"), time = doc.createElement("time");
      var d = new Date(); time.className = "msg__time"; time.dateTime = d.toISOString();
      time.textContent = d.toLocaleTimeString(doc.documentElement.lang || "el", { hour: "2-digit", minute: "2-digit", hour12: false });
      if (who) who.appendChild(time);
    }
    if (ai) codeBlocks(body);
    var tools = doc.createElement("div"); tools.className = "msg__tools";
    var btn = copyBtn("msg__tool", true);
    btn.addEventListener("click", function () { copy(ai ? body.innerText.trim() : body.textContent, btn); });
    tools.appendChild(btn); msg.appendChild(tools);
  }
  if (inner) {
    [].forEach.call(inner.querySelectorAll(".msg"), dress);
    if (window.MutationObserver) new MutationObserver(function (changes) {
      changes.forEach(function (c) { [].forEach.call(c.addedNodes, function (n) { if (n.nodeType === 1 && n.classList.contains("msg")) dress(n); }); });
      shell.classList.toggle("has-messages", !!inner.querySelector(".msg"));
      nearBottom();
    }).observe(inner, { childList: true });
    shell.classList.toggle("has-messages", !!inner.querySelector(".msg"));
  }

  /* ---------- welcome screen ---------- */
  var hello = doc.querySelector("[data-hello]");
  if (hello) { var h = new Date().getHours(); if (h >= 5 && h < 12) hello.textContent = hello.dataset.morning; else if (h >= 17 || h < 5) hello.textContent = hello.dataset.evening; }
  [].forEach.call(doc.querySelectorAll("[data-prompt]"), function (b) {
    b.addEventListener("click", function () {
      input.value = b.getAttribute("data-prompt");
      input.dispatchEvent(new Event("input", { bubbles: true }));       // grows the box (personal_ai.js) and wakes the send button
      input.focus(); try { input.setSelectionRange(input.value.length, input.value.length); } catch (e) {}
    });
  });
  // the pencil in the header is the same as "new conversation" in the sidebar
  [].forEach.call(doc.querySelectorAll("[data-new-chat]"), function (b) {
    b.addEventListener("click", function () { var real = doc.getElementById("new-chat"); if (real) real.click(); });
  });

  /* ---------- composer: the send button wakes up when there is something to send ---------- */
  function ready() { if (form) form.classList.toggle("has-text", !!input.value.trim()); }
  if (input) { input.addEventListener("input", ready); form.addEventListener("submit", function () { setTimeout(ready, 0); }); ready(); }

  /* ---------- back to the latest message ---------- */
  var down = doc.getElementById("to-bottom");
  function nearBottom() { if (down && list) down.hidden = list.scrollHeight - list.scrollTop - list.clientHeight < 260; }
  if (down && list) {
    list.addEventListener("scroll", nearBottom, { passive: true });
    down.addEventListener("click", function () { list.scrollTo({ top: list.scrollHeight, behavior: "smooth" }); });
    nearBottom();
  }

  /* ---------- search the conversations ---------- */
  var search = doc.getElementById("session-search"), none = doc.getElementById("session-none");
  if (search) {
    var plain = function (s) { return s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, ""); };   // accents don't matter
    search.addEventListener("input", function () {
      var q = plain(search.value.trim()), shown = 0;
      [].forEach.call(doc.querySelectorAll("#session-list .session"), function (li) {
        var hit = !q || plain(li.textContent).indexOf(q) >= 0; li.hidden = !hit; if (hit) shown++;
      });
      if (none) none.hidden = shown > 0;
    });
    search.addEventListener("keydown", function (e) { if (e.key === "Escape" && search.value) { e.stopPropagation(); search.value = ""; search.dispatchEvent(new Event("input")); } });
  }

  /* ---------- your initial next to your name follows the name you save ---------- */
  var me = doc.getElementById("open-prefs"), badge = me && me.querySelector(".me__badge");
  if (badge && window.MutationObserver) new MutationObserver(function () {
    var name = (me.lastChild.textContent || "").trim(); var ch = name.charAt(0).toUpperCase(); if (name && badge.textContent !== ch) badge.textContent = ch;
  }).observe(me, { characterData: true, childList: true, subtree: true });

})();
