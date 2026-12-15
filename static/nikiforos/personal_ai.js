/* Personal AI — chat, sessions and preferences. Talks to personal_ai_flask.py:
   POST /chat {message} -> {response}       GET /get_all_messages -> {messages:[{role, content}]}
   POST /new_session                         POST /delete_session {session_name}
   POST /save_preferences {users_name, about_user}                                            */
(function () {
  "use strict";
  var shell = document.getElementById("shell");
  if (!shell) return;
  var URL_ = {
    chat: shell.dataset.urlChat, messages: shell.dataset.urlMessages,
    fresh: shell.dataset.urlNew, del: shell.dataset.urlDelete, prefs: shell.dataset.urlPrefs
  };
  var list = document.getElementById("messages");
  var inner = document.getElementById("messages-inner");
  var empty = document.getElementById("empty");
  var form = document.getElementById("composer");
  var input = document.getElementById("message");
  var sendBtn = form.querySelector("button[type=submit]");
  var title = document.getElementById("chat-title");
  var toast = function (m, c) { if (window.nikToast) window.nikToast(m, c); };
  var busy = false;

  /* ---------- cameos: "thinking" loops while we wait, "speaking" plays for 2 s when the reply lands ---------- */
  var cameo = document.getElementById("ai-cameo");
  var composerBox = document.querySelector(".composer");
  var CAMEO_MS = 2050;                                    // how long the speaking cameo stays up
  var blobs = {}, cameoTimer = 0, cameoHide = 0, cameoToken = 0;
  function preload(key, src) {
    fetch(src).then(function (r) { return r.ok ? r.blob() : null; })
      .then(function (b) { blobs[key] = b; }).catch(function () {});
  }
  if (cameo) { preload("speak", cameo.dataset.src); preload("think", cameo.dataset.thinking); }

  // swap the image (a fresh object URL each time so the animation starts on its first frame), then slide it up
  function showCameo(key, then) {
    if (!cameo) return;
    var token = ++cameoToken, old = cameo.src;
    var src = key === "think" ? cameo.dataset.thinking : cameo.dataset.src;
    var url = blobs[key] ? URL.createObjectURL(blobs[key]) : src + "?t=" + Date.now();
    clearTimeout(cameoTimer); clearTimeout(cameoHide);
    cameo.onload = function () {
      cameo.onload = null;
      if (token !== cameoToken) return;                   // a newer swap won
      if (old && old.indexOf("blob:") === 0) URL.revokeObjectURL(old);
      if (composerBox) cameo.style.bottom = (composerBox.offsetHeight - 12) + "px";
      var wasUp = !cameo.hidden && cameo.classList.contains("is-on");
      cameo.hidden = false;
      if (!wasUp) requestAnimationFrame(function () { requestAnimationFrame(function () { cameo.classList.add("is-on"); }); });
      if (then) then();
    };
    cameo.src = url;
  }
  function hideCameo() {
    if (!cameo) return;
    cameoToken++;
    clearTimeout(cameoTimer); clearTimeout(cameoHide);
    cameo.classList.remove("is-on");
    cameoHide = setTimeout(function () { cameo.hidden = true; }, 280);
  }
  function thinkCameo() { showCameo("think"); }
  function playCameo() {
    showCameo("speak", function () { cameoTimer = setTimeout(hideCameo, CAMEO_MS); });   // the 1 s animation plays twice
  }

  function postJSON(url, body) {
    return fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      credentials: "same-origin",
      body: JSON.stringify(body || {})
    });
  }
  // A logged-out request gets redirected to auth.nikiforos.vip, which fetch can't follow cross-origin.
  function expired(err) { return err && err.name === "TypeError"; }
  function failMsg(err) {
    return T(expired(err) ? "Η σύνδεση χάθηκε ή έληξε. Ανανέωσε τη σελίδα." : "Κάτι πήγε στραβά. Δοκίμασε ξανά.");
  }

  /* ---------- rendering ---------- */
  function renderText(el, text) {
    if (window.marked && window.DOMPurify) {
      el.innerHTML = window.DOMPurify.sanitize(window.marked.parse(String(text), { breaks: true }));
      el.querySelectorAll("a").forEach(function (a) { a.target = "_blank"; a.rel = "noopener noreferrer"; });
    } else {
      el.textContent = text;
      el.style.whiteSpace = "pre-wrap";
    }
  }
  function addMessage(role, text) {
    if (empty) empty.hidden = true;
    var wrap = document.createElement("article");
    wrap.className = "msg msg--" + (role === "user" ? "user" : "ai");
    var who = document.createElement("span");
    who.className = "msg__who";
    who.textContent = T(role === "user" ? "Εσύ" : "Νικηφόρος");
    var body = document.createElement("div");
    body.className = "msg__body";
    if (role === "user") body.textContent = text; else renderText(body, text);
    wrap.appendChild(who); wrap.appendChild(body);
    inner.appendChild(wrap);
    scrollDown();
    return wrap;
  }
  function addTyping() {
    var wrap = document.createElement("article");
    wrap.className = "msg msg--ai";
    wrap.innerHTML = '<span class="msg__who">' + T("Νικηφόρος") + '</span><div class="typing" aria-label="' + T("Ο Νικηφόρος γράφει") + '"><span></span><span></span><span></span></div>';
    inner.appendChild(wrap);
    scrollDown();
    return wrap;
  }
  function scrollDown() { list.scrollTop = list.scrollHeight; }
  function clearChat() {
    inner.querySelectorAll(".msg").forEach(function (m) { m.remove(); });
    if (empty) empty.hidden = false;
  }

  /* ---------- load an active session ---------- */
  function loadHistory() {
    fetch(URL_.messages, { credentials: "same-origin" })
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(function (data) {
        var msgs = (data && data.messages) || [];
        if (!msgs.length) { if (empty) empty.hidden = false; return; }
        inner.classList.add("no-anim");                     // old messages appear at once
        msgs.forEach(function (m) { addMessage(m.role, m.content); });
        list.style.scrollBehavior = "auto"; scrollDown(); list.style.scrollBehavior = "";
        requestAnimationFrame(function () { requestAnimationFrame(function () { inner.classList.remove("no-anim"); }); });
      })
      .catch(function (err) { if (empty) empty.hidden = false; toast(failMsg(err), "error"); });
  }
  // marked/DOMPurify load with defer; wait for them so history renders as Markdown
  if (shell.dataset.active === "true") {
    if (document.readyState === "complete") loadHistory(); else addEventListener("load", loadHistory);
  }

  /* ---------- composer ---------- */
  function grow() { input.style.height = "auto"; input.style.height = Math.min(input.scrollHeight, 220) + "px"; }
  input.addEventListener("input", grow);
  input.addEventListener("keydown", function (e) {
    if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); form.requestSubmit ? form.requestSubmit() : form.dispatchEvent(new Event("submit", { cancelable: true })); }
  });
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var text = input.value.trim();
    if (!text || busy) return;
    busy = true; sendBtn.disabled = true;
    var mine = addMessage("user", text);
    input.value = ""; grow();
    var typing = addTyping();
    thinkCameo();
    title.textContent = text.length > 60 ? text.slice(0, 60) + "…" : text;

    postJSON(URL_.chat, { message: text })
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(function (data) { typing.remove(); addMessage("ai", data.response); playCameo(); })
      .catch(function (err) {
        typing.remove();
        hideCameo();
        mine.classList.add("msg--failed");
        if (!input.value) { input.value = text; grow(); }
        toast(failMsg(err), "error");
      })
      .then(function () { busy = false; sendBtn.disabled = false; input.focus(); });
  });

  /* ---------- new session ---------- */
  function newSession(silent) {
    return postJSON(URL_.fresh).then(function (r) {
      if (!r.ok) throw new Error(r.status);
      clearChat();
      title.textContent = T("Νέα συζήτηση");
      document.querySelectorAll(".session.is-active").forEach(function (li) {
        li.classList.remove("is-active");
        var b = li.querySelector(".session__open"); if (b) b.removeAttribute("aria-current");
      });
      closeNav();
      input.focus();
    }).catch(function (err) { if (!silent) toast(failMsg(err), "error"); });
  }
  document.getElementById("new-chat").addEventListener("click", function () { newSession(false); });

  /* ---------- delete a session: click once to arm, again to confirm ---------- */
  document.querySelectorAll(".session__del").forEach(function (btn) {
    var timer, original = btn.innerHTML, label = btn.getAttribute("aria-label");
    function disarm() { btn.classList.remove("is-armed"); btn.innerHTML = original; btn.setAttribute("aria-label", label); }
    btn.addEventListener("click", function () {
      if (!btn.classList.contains("is-armed")) {
        btn.classList.add("is-armed");
        btn.textContent = T("Διαγραφή;");
        btn.setAttribute("aria-label", T("Πάτα ξανά για επιβεβαίωση:") + " " + label);
        clearTimeout(timer); timer = setTimeout(disarm, 4000);
        return;
      }
      clearTimeout(timer);
      var li = btn.closest(".session");
      var wasActive = li.classList.contains("is-active");
      btn.disabled = true;
      postJSON(URL_.del, { session_name: btn.dataset.sessionName })
        .then(function (r) { return r.text().then(function (t) { return { ok: r.ok, text: t }; }); })
        .then(function (res) {
          if (!res.ok) throw Object.assign(new Error("delete"), { serverText: res.text });
          li.remove();
          toast(T(res.text || "Η συζήτηση διαγράφηκε."), "success");
          var ul = document.getElementById("session-list");
          if (ul && !ul.children.length) {
            var p = document.createElement("p"); p.className = "sessions__empty"; p.textContent = T("Δεν υπάρχουν ακόμα συζητήσεις.");
            ul.replaceWith(p);
          }
          if (wasActive) newSession(true);
        })
        .catch(function (err) { btn.disabled = false; disarm(); toast(err.serverText ? T(err.serverText) : failMsg(err), "error"); });
    });
  });

  /* ---------- preferences ---------- */
  var dlg = document.getElementById("prefs");
  var prefsForm = document.getElementById("prefs-form");
  function openPrefs() { closeNav(); window.nikModal.open(dlg); }
  document.getElementById("open-prefs").addEventListener("click", openPrefs);
  document.querySelectorAll("[data-open-prefs]").forEach(function (b) { b.addEventListener("click", openPrefs); });
  document.querySelectorAll("[data-close-prefs]").forEach(function (b) { b.addEventListener("click", function () { window.nikModal.close(dlg); }); });
  prefsForm.addEventListener("submit", function (e) {
    e.preventDefault();
    var save = prefsForm.querySelector("button[type=submit]");
    save.disabled = true;
    postJSON(URL_.prefs, { users_name: prefsForm.users_name.value.trim(), about_user: prefsForm.about_user.value.trim() })
      .then(function (r) {
        if (!r.ok) throw new Error(r.status);
        window.nikModal.close(dlg);
        toast(T("Αποθηκεύτηκε. Θα το θυμάμαι."), "success");
        var n = prefsForm.users_name.value.trim();
        var who = document.getElementById("open-prefs");
        if (n && who) who.lastChild.textContent = " " + n;
      })
      .catch(function (err) { toast(failMsg(err), "error"); })
      .then(function () { save.disabled = false; });
  });

  /* ---------- mobile drawer ---------- */
  var openBtn = document.getElementById("open-nav");
  function closeNav() { shell.classList.remove("nav-open"); if (openBtn) openBtn.setAttribute("aria-expanded", "false"); }
  if (openBtn) openBtn.addEventListener("click", function () { shell.classList.add("nav-open"); openBtn.setAttribute("aria-expanded", "true"); });
  document.querySelectorAll("[data-nav-close]").forEach(function (el) { el.addEventListener("click", closeNav); });
  addEventListener("keydown", function (e) { if (e.key === "Escape" && shell.classList.contains("nav-open")) closeNav(); });
})();
