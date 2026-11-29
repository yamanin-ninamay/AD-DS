(function () {
  "use strict";

  /* ---------------- Navigation ---------------- */
  var toggle = document.getElementById("menu-toggle");
  var sidebar = document.getElementById("sidebar");
  if (toggle && sidebar) {
    toggle.addEventListener("click", function () {
      var open = sidebar.classList.toggle("open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }

  var filter = document.getElementById("sidebar-filter");
  if (filter) {
    filter.addEventListener("input", function () {
      var q = filter.value.trim().toLowerCase();
      document.querySelectorAll(".nav-section").forEach(function (section) {
        var visible = 0;
        section.querySelectorAll("li").forEach(function (li) {
          var match = !q || li.textContent.toLowerCase().indexOf(q) !== -1;
          li.hidden = !match;
          if (match) visible++;
        });
        section.hidden = visible === 0 && q !== "";
        if (q && visible > 0) section.open = true;
      });
    });
  }

  /* ---------------- Search ---------------- */
  var searchInput = document.getElementById("site-search");
  var resultsBox = document.getElementById("search-results");
  var index = [];
  var activeIndex = -1;

  function loadIndex() {
    if (window.ADKB_SEARCH_INDEX && window.ADKB_SEARCH_INDEX.length) {
      index = window.ADKB_SEARCH_INDEX;
      return;
    }
    fetch("assets/search-index.json")
      .then(function (r) { return r.ok ? r.json() : Promise.reject(); })
      .then(function (data) { index = data || []; })
      .catch(function () { index = []; });
  }
  loadIndex();

  function escapeHtml(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  function fields(entry) {
    return {
      title: (entry.title || "").toLowerCase(),
      aliases: (entry.aliases || []).map(function (a) { return String(a).toLowerCase(); }),
      headings: (entry.headings || []).join(" ").toLowerCase(),
      summary: (entry.summary || "").toLowerCase(),
      body: (entry.body || "").toLowerCase()
    };
  }

  function termScore(f, t) {
    if (f.title === t) return 100;
    if (f.aliases.some(function (a) { return a === t; })) return 95;
    if (f.title.indexOf(t) === 0) return 80;
    if (f.aliases.some(function (a) { return a.indexOf(t) === 0; })) return 70;
    if (f.title.indexOf(t) !== -1) return 60;
    if (f.aliases.some(function (a) { return a.indexOf(t) !== -1; })) return 55;
    if (f.headings.indexOf(t) !== -1) return 40;
    if (f.summary.indexOf(t) !== -1) return 30;
    if (f.body.indexOf(t) !== -1) return 15;
    return 0;
  }

  function score(entry, q) {
    var terms = q.split(/\s+/).filter(Boolean);
    var f = fields(entry);
    var total = 0;
    for (var i = 0; i < terms.length; i++) {
      var s = termScore(f, terms[i]);
      if (!s) return 0;
      total += s;
    }
    var haystack = [f.title, f.aliases.join(" "), f.headings, f.summary, f.body].join(" ");
    if (haystack.indexOf(q) !== -1) total += 20;
    if (entry.section === "Glossary") total -= 10;
    return total;
  }

  function snippet(text, q) {
    var first = q.split(/\s+/).filter(Boolean)[0] || q;
    var i = text.toLowerCase().indexOf(first);
    if (i < 0) return text.slice(0, 130) + (text.length > 130 ? "…" : "");
    var start = Math.max(0, i - 40);
    var part = text.slice(start, i + first.length + 80);
    return (start ? "…" : "") + part + "…";
  }

  function render() {
    var q = searchInput.value.trim().toLowerCase();
    resultsBox.innerHTML = "";
    if (!q) { resultsBox.hidden = true; return; }
    var scored = index.map(function (entry) { return { entry: entry, s: score(entry, q) }; })
      .filter(function (x) { return x.s > 0; })
      .sort(function (a, b) { return b.s - a.s; });
    var seen = {};
    var matches = [];
    scored.forEach(function (x) {
      if (matches.length < 12 && !seen[x.entry.slug]) {
        seen[x.entry.slug] = true;
        matches.push(x);
      }
    });
    if (!matches.length) {
      resultsBox.innerHTML = '<div class="search-empty">No results for “' + escapeHtml(q) + '”</div>';
      resultsBox.hidden = false;
      return;
    }
    resultsBox.innerHTML = matches.map(function (x, i) {
      var e = x.entry;
      return '<a class="search-result' + (i === 0 ? " active" : "") + '" href="' + escapeHtml(e.slug) + '.html" role="option">' +
        '<span class="sr-title">' + escapeHtml(e.title) + '</span>' +
        '<span class="sr-section">' + escapeHtml(e.section) + '</span>' +
        '<span class="sr-snippet">' + escapeHtml(snippet(e.summary || e.body || "", q)) + "</span></a>";
    }).join("");
    resultsBox.hidden = false;
    activeIndex = 0;
  }

  if (searchInput && resultsBox) {
    searchInput.addEventListener("input", render);
    searchInput.addEventListener("keydown", function (ev) {
      var items = resultsBox.querySelectorAll(".search-result");
      if (ev.key === "ArrowDown") {
        ev.preventDefault();
        if (items.length) {
          activeIndex = Math.min(activeIndex + 1, items.length - 1);
          items.forEach(function (it, i) { it.classList.toggle("active", i === activeIndex); });
        }
      } else if (ev.key === "ArrowUp") {
        ev.preventDefault();
        activeIndex = Math.max(activeIndex - 1, 0);
        items.forEach(function (it, i) { it.classList.toggle("active", i === activeIndex); });
      } else if (ev.key === "Enter") {
        if (items.length && items[activeIndex]) { ev.preventDefault(); location.href = items[activeIndex].href; }
      } else if (ev.key === "Escape") {
        resultsBox.hidden = true;
        searchInput.value = "";
      }
    });
    document.addEventListener("click", function (ev) {
      if (!ev.target.closest(".search-wrap")) resultsBox.hidden = true;
    });
    document.addEventListener("keydown", function (ev) {
      if (ev.key === "/" && document.activeElement.tagName !== "INPUT") {
        ev.preventDefault();
        searchInput.focus();
      }
    });
  }

  /* ---------------- Diagrams ---------------- */
  function prepareDiagrams() {
    var codes = document.querySelectorAll("code.language-mermaid, pre code.mermaid");
    codes.forEach(function (code) {
      var pre = code.parentElement;
      var helper = document.createElement("textarea");
      helper.innerHTML = code.innerHTML;
      var source = helper.value;
      var wrap = document.createElement("div");
      wrap.className = "mermaid";
      wrap.textContent = source;
      var details = document.createElement("details");
      details.className = "diagram-source";
      var summary = document.createElement("summary");
      summary.textContent = "Diagram source";
      var srcPre = document.createElement("pre");
      srcPre.className = "mermaid-source";
      srcPre.textContent = source;
      details.appendChild(summary);
      details.appendChild(srcPre);
      if (pre && pre.parentNode) {
        pre.parentNode.replaceChild(wrap, pre);
        wrap.parentNode.insertBefore(details, wrap.nextSibling);
      }
    });
    return document.querySelectorAll(".mermaid");
  }

  function renderDiagrams() {
    var nodes = prepareDiagrams();
    if (!nodes.length || typeof window.mermaid === "undefined") return;
    var mermaid = window.mermaid;
    mermaid.initialize({ startOnLoad: false, securityLevel: "loose", theme: "neutral", flowchart: { curve: "basis" } });
    try {
      if (typeof mermaid.run === "function") {
        mermaid.run({ nodes: nodes });
      } else if (typeof mermaid.init === "function") {
        mermaid.init(undefined, nodes);
      }
    } catch (e) {
      /* Source remains available in <details> for transparency. */
      console.warn("Mermaid rendering failed:", e);
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", function () { setTimeout(renderDiagrams, 0); });
  } else {
    setTimeout(renderDiagrams, 0);
  }

  /* ---------------- TOC highlighting ---------------- */
  var links = Array.prototype.slice.call(document.querySelectorAll(".toc a[href^='#']"));
  if (links.length && "IntersectionObserver" in window) {
    var byId = {};
    links.forEach(function (a) {
      var id = a.getAttribute("href").slice(1);
      var target = document.getElementById(id);
      if (target) byId[id] = a;
    });
    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          links.forEach(function (a) { a.style.fontWeight = ""; });
          var a = byId[entry.target.id];
          if (a) a.style.fontWeight = "600";
        }
      });
    }, { rootMargin: "0px 0px -80% 0px" });
    Object.keys(byId).forEach(function (id) {
      var target = document.getElementById(id);
      if (target) observer.observe(target);
    });
  }
})();
