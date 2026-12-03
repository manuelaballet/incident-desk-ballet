/* Page CV — script externe (la CSP de l'application interdit le JavaScript inline) */
(function () {
  "use strict";
  var root = document.documentElement;
  root.classList.add("js");
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function $(sel, ctx) { return (ctx || document).querySelector(sel); }
  function $all(sel, ctx) { return Array.prototype.slice.call((ctx || document).querySelectorAll(sel)); }

  /* ---------- Thème clair / sombre ---------- */
  var KEY = "cv-theme";
  function savedTheme() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function saveTheme(v) { try { localStorage.setItem(KEY, v); } catch (e) { /* stockage indisponible */ } }
  var initial = savedTheme();
  if (initial === "dark" || initial === "light") { root.setAttribute("data-theme", initial); }

  document.addEventListener("DOMContentLoaded", function () {
    var toggle = $("#theme-toggle");
    if (toggle) {
      toggle.addEventListener("click", function () {
        var attr = root.getAttribute("data-theme");
        var isDark = attr ? attr === "dark" : window.matchMedia("(prefers-color-scheme: dark)").matches;
        var next = isDark ? "light" : "dark";
        root.setAttribute("data-theme", next);
        saveTheme(next);
      });
    }

    /* ---------- Mots qui tournent dans l'accroche ---------- */
    var rot = $("#rotator");
    if (rot && !reduce) {
      var words = (rot.getAttribute("data-words") || "").split("|").filter(Boolean);
      var i = 0;
      if (words.length > 1) {
        setInterval(function () {
          rot.classList.add("is-out");
          setTimeout(function () {
            i = (i + 1) % words.length;
            rot.textContent = words[i];
            rot.classList.remove("is-out");
          }, 260);
        }, 2400);
      }
    }

    /* ---------- Apparition des sections ---------- */
    var reveals = $all(".reveal");
    if ("IntersectionObserver" in window && !reduce) {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (e) {
          if (e.isIntersecting) { e.target.classList.add("is-in"); io.unobserve(e.target); }
        });
      }, { threshold: 0.12 });
      reveals.forEach(function (el) { io.observe(el); });
    } else {
      reveals.forEach(function (el) { el.classList.add("is-in"); });
    }

    /* ---------- Compteurs animés ---------- */
    $all("[data-count]").forEach(function (el) {
      var target = parseInt(el.getAttribute("data-count"), 10);
      if (reduce || isNaN(target)) { el.textContent = target; return; }
      el.textContent = "0";
      var start = null;
      function step(ts) {
        if (start === null) { start = ts; }
        var p = Math.min((ts - start) / 1100, 1);
        el.textContent = String(Math.round(target * (1 - Math.pow(1 - p, 3))));
        if (p < 1) { requestAnimationFrame(step); }
      }
      setTimeout(function () { requestAnimationFrame(step); }, 300);
    });

    /* ---------- Filtre des compétences ---------- */
    var filters = $all(".filter");
    var groups = $all(".skill-group");
    filters.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var f = btn.getAttribute("data-filter");
        filters.forEach(function (b) {
          var on = b === btn;
          b.classList.toggle("is-on", on);
          b.setAttribute("aria-pressed", on ? "true" : "false");
        });
        groups.forEach(function (g) {
          g.classList.toggle("is-hidden", f !== "all" && g.getAttribute("data-group") !== f);
        });
      });
    });

    /* ---------- Tout déplier / replier ---------- */
    var all = $("#toggle-all");
    var cards = $all("details.card");
    if (all) {
      all.addEventListener("click", function () {
        var open = all.getAttribute("aria-pressed") !== "true";
        cards.forEach(function (c) { c.open = open; });
        all.setAttribute("aria-pressed", open ? "true" : "false");
        all.textContent = open ? "Tout replier" : "Tout déplier";
      });
    }

    /* ---------- Copier l'adresse e-mail ---------- */
    var copy = $("#copy-mail");
    if (copy) {
      copy.addEventListener("click", function () {
        var mail = copy.getAttribute("data-mail");
        function done() {
          var old = copy.textContent;
          copy.textContent = "Adresse copiée ✓";
          setTimeout(function () { copy.textContent = old; }, 1800);
        }
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(mail).then(done, function () { window.prompt("Copiez l'adresse :", mail); });
        } else {
          window.prompt("Copiez l'adresse :", mail);
        }
      });
    }

    /* ---------- Impression / PDF ---------- */
    var print = $("#print-btn");
    if (print) {
      print.addEventListener("click", function () {
        cards.forEach(function (c) { c.open = true; });
        window.print();
      });
    }
    window.addEventListener("beforeprint", function () { cards.forEach(function (c) { c.open = true; }); });

    /* ---------- Lien de navigation actif ---------- */
    var links = $all(".nav a");
    var map = {};
    links.forEach(function (a) { map[a.getAttribute("href").slice(1)] = a; });
    if ("IntersectionObserver" in window) {
      var spy = new IntersectionObserver(function (entries) {
        entries.forEach(function (e) {
          if (e.isIntersecting && map[e.target.id]) {
            links.forEach(function (a) { a.classList.remove("is-active"); });
            map[e.target.id].classList.add("is-active");
          }
        });
      }, { rootMargin: "-40% 0px -55% 0px" });
      Object.keys(map).forEach(function (id) { var s = document.getElementById(id); if (s) { spy.observe(s); } });
    }

    /* ---------- Barre de progression de lecture ---------- */
    var bar = $("#progress");
    if (bar) {
      var ticking = false;
      function update() {
        var h = document.documentElement.scrollHeight - window.innerHeight;
        var p = h > 0 ? window.scrollY / h : 0;
        bar.style.transform = "scaleX(" + p.toFixed(3) + ")"; /* via CSSOM : autorisé par la CSP */
        ticking = false;
      }
      window.addEventListener("scroll", function () {
        if (!ticking) { ticking = true; requestAnimationFrame(update); }
      }, { passive: true });
      update();
    }
  });
})();
