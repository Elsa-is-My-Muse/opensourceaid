/* OpenSourceAid dashboard — vanilla JS, no dependencies. */
(function () {
  "use strict";

  var $ = function (id) { return document.getElementById(id); };
  var LANG_ORDER = ["en", "zh-CN", "ja", "ko", "es", "de", "fr", "pt-BR", "ru"];
  var DATA = null;
  var REQUESTS = [];
  var currentLang = "en";
  var currentFilter = "all";

  var TEXT_MAP = {
    brandTag: "brandTag", brandTag2: "brandTag", heroTitle: "heroTitle", heroLead: "heroLead",
    ctaAsk: "ctaAsk", ctaHelp: "ctaHelp", ctaRegister: "ctaRegister", ctaGuide: "ctaGuide",
    navRequests: "navRequests", navHall: "navHall", navLedger: "navLedger",
    lblContributors: "statContributors", lblProjects: "statProjects", lblPRs: "statPRs", lblAccepted: "statAccepted",
    howTitle: "howTitle", howSub: "howSub", seekTitle: "seekTitle", seek1: "seek1", seek2: "seek2", seek3: "seek3",
    helpTitle: "helpTitle", help1: "help1", help2: "help2", help3: "help3",
    reqTitle: "reqTitle", reqSub: "reqSub", hallTitle: "hallTitle", hallSub: "hallSub",
    ledgerTitle: "ledgerTitle", ledgerSub: "ledgerSub",
    filterAll: "filterAll", filterMerged: "filterMerged", filterAccepted: "filterAccepted",
    filterOpen: "filterOpen", filterOther: "filterOther",
    thDate: "thDate", thWho: "thWho", thProject: "thProject", thStatus: "thStatus", thWhat: "thWhat",
    trustTitle: "trustTitle", trust1Title: "trust1Title", trust1: "trust1", trust2Title: "trust2Title", trust2: "trust2",
    trust3Title: "trust3Title", trust3: "trust3", trust4Title: "trust4Title", trust4: "trust4",
    footerTagline: "footerTagline", footerGuides: "footerGuides", footerContribute: "footerContribute",
    footerRules: "footerRules", footerCoC: "footerCoC", footerSecurity: "footerSecurity",
    footerSource: "footerSource", footerLicense: "footerLicense"
  };

  function t(key) {
    var dict = (window.I18N && window.I18N[currentLang]) || {};
    var en = (window.I18N && window.I18N.en) || {};
    return dict[key] != null ? dict[key] : (en[key] != null ? en[key] : key);
  }

  function detectLang() {
    try {
      var saved = localStorage.getItem("osa-lang");
      if (saved && window.I18N && window.I18N[saved]) return saved;
    } catch (e) { /* ignore */ }
    var cands = navigator.languages || [navigator.language || "en"];
    for (var i = 0; i < cands.length; i++) {
      var c = String(cands[i] || "");
      if (window.I18N && window.I18N[c]) return c;
      var low = c.toLowerCase();
      if (low.indexOf("zh") === 0) return "zh-CN";
      if (low.indexOf("pt") === 0) return "pt-BR";
      if (low.indexOf("ja") === 0) return "ja";
      if (low.indexOf("ko") === 0) return "ko";
      if (low.indexOf("es") === 0) return "es";
      if (low.indexOf("de") === 0) return "de";
      if (low.indexOf("fr") === 0) return "fr";
      if (low.indexOf("ru") === 0) return "ru";
    }
    return "en";
  }

  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;").replace(/'/g, "&#39;");
  }

  function inferRepoUrl() {
    if (DATA && DATA.meta && DATA.meta.repo_url) return DATA.meta.repo_url;
    var host = location.hostname || "";
    var parts = (location.pathname || "").split("/").filter(Boolean);
    if (/\.github\.io$/i.test(host) && parts.length > 0) {
      return "https://github.com/" + host.split(".")[0] + "/" + parts[0];
    }
    return "";
  }

  function wireLinks() {
    var repo = inferRepoUrl();
    function set(id, href) {
      var el = $(id);
      if (el && href) el.setAttribute("href", href);
    }
    if (repo) {
      set("ctaAsk", repo + "/issues/new?template=project-help.yml");
      set("ctaHelp", repo + "/issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22");
      set("ctaRegister", repo + "/issues/new?template=contribution.yml");
      set("ctaGuide", repo + "/blob/main/docs/guides/for-help-seekers.md");
      set("ghLink", repo);
      set("footerSource", repo);
      var nodes = document.querySelectorAll("[data-repo-path]");
      for (var i = 0; i < nodes.length; i++) {
        nodes[i].setAttribute("href", repo + "/blob/main/" + nodes[i].getAttribute("data-repo-path"));
      }
    } else {
      set("ctaGuide", "guides/for-help-seekers.md");
    }
  }

  function applyStaticText() {
    Object.keys(TEXT_MAP).forEach(function (id) {
      var el = $(id);
      if (el) el.textContent = t(TEXT_MAP[id]);
    });
    var guide = $("ctaGuide");
    if (guide) guide.textContent = t("ctaGuide") + " →";
    document.documentElement.lang = currentLang;
  }

  function renderStats() {
    if (!DATA) return;
    var s = DATA.stats || {};
    $("statContributors").textContent = s.contributors || 0;
    $("statProjects").textContent = s.projects || 0;
    $("statPRs").textContent = s.pr_total || 0;
    $("statAccepted").textContent = s.accepted || 0;
    $("statAsOf").textContent = t("statAsOf").replace("{date}", s.as_of || "");
  }

  function renderRequests() {
    var box = $("requestsList");
    var list = (REQUESTS && REQUESTS.requests) || [];
    if (!list.length) {
      box.innerHTML = '<div class="empty">' + esc(t("reqEmpty")) + "</div>";
      return;
    }
    var html = "";
    list.slice(0, 30).forEach(function (r) {
      var tags = (r.labels || []).map(function (l) {
        var cls = l === "help wanted" ? "wanted" : (l === "needs-compute" ? "compute" : "");
        return '<span class="tag ' + cls + '">' + esc(l) + "</span>";
      }).join("");
      var when = (r.updated_at || r.created_at || "").slice(0, 10);
      html += '<a class="request" href="' + esc(r.url) + '" target="_blank" rel="noopener">' +
        "<h4>#" + esc(r.number) + " · " + esc(r.title) + "</h4>" +
        (r.excerpt ? "<p>" + esc(r.excerpt) + "</p>" : "") +
        '<div class="meta">' + tags + "<span>" + esc(t("reqUpdated")) + " " + esc(when) +
        " · @" + esc(r.author || "someone") + " · " + esc(t("reqOpenIssue")) + " ↗</span></div></a>";
    });
    box.innerHTML = html;
  }

  function tierLabel(key) {
    if (key === "core") return t("tierCore");
    if (key === "skilled") return t("tierSkilled");
    if (key === "rising") return t("tierRising");
    if (key === "newcomer") return t("tierNewcomer");
    return "";
  }

  function renderPeople() {
    var box = $("peopleList");
    if (!DATA) return;
    var list = (DATA.volunteers || []).filter(function (p) {
      return p.registered || p.accepted > 0 || p.pr_total > 0 || p.other > 0;
    });
    if (!list.length) {
      box.innerHTML = '<div class="empty">' + esc(t("hallEmpty")) + "</div>";
      return;
    }
    var html = "";
    list.forEach(function (p) {
      var initial = (p.name || p.github || "?").trim().charAt(0).toUpperCase();
      var badge = p.tier_key
        ? '<span class="tier ' + esc(p.tier_key) + '">' + esc(tierLabel(p.tier_key) || p.tier) + "</span>"
        : '<span class="tier">' + esc(t("tierRegistered")) + "</span>";
      var bits = [];
      if (p.merged) bits.push(p.merged + " " + t("hallMerged"));
      if (p.accepted_manually) bits.push(p.accepted_manually + " " + t("hallAccepted"));
      if (p.other) bits.push(p.other + " " + t("hallOther"));
      var meta = bits.length ? "<p>" + esc(bits.join(" · ")) + "</p>" : "";
      var skills = (p.skills || []).slice(0, 4).map(function (s) { return '<span class="tag">' + esc(s) + "</span>"; }).join(" ");
      html += '<div class="person"><div class="person-head"><span class="avatar">' + esc(initial) + "</span>" +
        '<a class="name" href="https://github.com/' + encodeURIComponent(p.github) + '" target="_blank" rel="noopener">' + esc(p.name || p.github) + "</a>" +
        badge + "</div>" +
        (p.intro ? "<p>" + esc(p.intro) + "</p>" : "") + meta +
        (skills ? '<div class="meta" style="margin-top:6px">' + skills + "</div>" : "") +
        "</div>";
    });
    box.innerHTML = html;
  }

  function renderLedger() {
    var tbody = $("ledgerBody");
    var empty = $("ledgerEmpty");
    if (!DATA) return;
    var recs = (DATA.records || []).filter(function (r) {
      if (currentFilter === "all") return true;
      if (currentFilter === "other") return r.kind !== "pr";
      return r.kind === "pr" && r.status === currentFilter;
    });
    if (!recs.length) {
      tbody.innerHTML = "";
      empty.textContent = t("ledgerEmpty");
      empty.hidden = false;
      return;
    }
    empty.hidden = true;
    var html = "";
    recs.forEach(function (r) {
      var statusKey = "status_" + (r.status || "delivered");
      var who = '<a href="https://github.com/' + encodeURIComponent(r.contributor) + '" target="_blank" rel="noopener">@' + esc(r.contributor) + "</a>";
      (r.co_contributors || []).forEach(function (c) {
        who += ', <a href="https://github.com/' + encodeURIComponent(c) + '" target="_blank" rel="noopener">@' + esc(c) + "</a>";
      });
      html += "<tr>" +
        "<td>" + esc(r.date || "") + "</td>" +
        "<td>" + who + "</td>" +
        '<td><a href="' + esc(r.url) + '" target="_blank" rel="noopener">' + esc(r.repo) + " ↗</a></td>" +
        '<td><span class="status ' + esc(r.status || "delivered") + '">' + esc(t(statusKey)) + "</span></td>" +
        "<td>" + esc(r.summary || "") + "</td>" +
        "</tr>";
    });
    tbody.innerHTML = html;
  }

  function renderAll() {
    applyStaticText();
    renderStats();
    renderRequests();
    renderPeople();
    renderLedger();
    var sel = $("langSelect");
    if (sel && window.I18N) {
      sel.innerHTML = "";
      LANG_ORDER.forEach(function (code) {
        if (!window.I18N[code]) return;
        var opt = document.createElement("option");
        opt.value = code;
        opt.textContent = window.I18N[code].langName || code;
        if (code === currentLang) opt.selected = true;
        sel.appendChild(opt);
      });
    }
  }

  function loadJSON(url, fallback) {
    return fetch(url, { cache: "no-store" })
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
      .catch(function () { return fallback; });
  }

  function boot() {
    currentLang = detectLang();
    var sel = $("langSelect");
    if (sel) {
      sel.addEventListener("change", function () {
        currentLang = sel.value;
        try { localStorage.setItem("osa-lang", currentLang); } catch (e) { /* ignore */ }
        renderAll();
      });
    }
    var filters = $("ledgerFilters");
    if (filters) {
      filters.addEventListener("click", function (ev) {
        var btn = ev.target.closest ? ev.target.closest(".chip") : null;
        if (!btn) return;
        currentFilter = btn.getAttribute("data-filter") || "all";
        var chips = filters.querySelectorAll(".chip");
        for (var i = 0; i < chips.length; i++) chips[i].classList.toggle("active", chips[i] === btn);
        renderLedger();
      });
    }
    Promise.all([
      loadJSON("data.json", null),
      loadJSON("requests.json", { requests: [] })
    ]).then(function (res) {
      DATA = res[0] || { meta: {}, stats: {}, volunteers: [], records: [] };
      REQUESTS = res[1] || { requests: [] };
      if (DATA.meta && DATA.meta.name) {
        document.title = DATA.meta.name + " — " + (DATA.meta.tagline || "");
      }
      wireLinks();
      renderAll();
    });
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
  else boot();
})();
