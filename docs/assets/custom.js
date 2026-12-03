/* 鸣潮剧情全书 · 阅读增强脚本 */
(function () {
  "use strict";

  function readingTime(text) {
    // 中文按字数、英文按词数估算；默认 400 字/分钟
    var cjk = (text.match(/[\u4e00-\u9fff]/g) || []).length;
    var words = (text.replace(/[\u4e00-\u9fff]/g, " ").match(/[A-Za-z0-9_]+/g) || []).length;
    var minutes = Math.max(1, Math.round((cjk + words * 1.6) / 400));
    return { chars: cjk, minutes: minutes };
  }

  function icon(path) {
    return (
      '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="' + path + '"/></svg>'
    );
  }

  var ICONS = {
    clock: "M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zm0 18a8 8 0 1 1 0-16 8 8 0 0 1 0 16zm.75-13h-1.5v6l5.25 3.1.75-1.23-4.5-2.67z",
    doc: "M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8zm-1 7V3.5L18.5 9zM6 20V4h6v7h6v9z",
    pin: "M12 2a7 7 0 0 0-7 7c0 5.25 7 13 7 13s7-7.75 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6a2.5 2.5 0 0 1 0 5.5z",
    tag: "M21.41 11.58l-9-9A2 2 0 0 0 11 2H4a2 2 0 0 0-2 2v7a2 2 0 0 0 .59 1.42l9 9a2 2 0 0 0 2.82 0l7-7a2 2 0 0 0 0-2.84zM6.5 8A1.5 1.5 0 1 1 8 6.5 1.5 1.5 0 0 1 6.5 8z",
  };


  // 表格包裹为可横向滚动的容器（移动端体验）；记录列数供 CSS 做紧凑处理
  function wrapTables() {
    document.querySelectorAll(".md-typeset table").forEach(function (table) {
      var head = table.querySelector("tr");
      if (head) table.setAttribute("data-cols", head.children.length);
      if (table.parentNode.classList.contains("md-typeset__table")) return;
      var wrap = document.createElement("div");
      wrap.className = "md-typeset__table";
      table.parentNode.insertBefore(wrap, table);
      wrap.appendChild(table);
    });
  }

  // 语义化标题：单幕页与多幕页的 h2/h3/h4 层级不同，按标题文字统一样式
  function normalizeHeadings() {
    document.querySelectorAll(".md-typeset h2, .md-typeset h3, .md-typeset h4").forEach(function (h) {
      var t = h.textContent.replace(/¶/g, "").trim();
      if (/^(梗概|详细剧情)$/.test(t)) h.classList.add("hd-label");
      else if (/^[一二三四五六七八九十]+、/.test(t)) h.classList.add("hd-sub");
      else if (/^(序幕|第[一二三四五六七八九十]+幕|幕间|间章|潮汐序曲|外传|奇谭|终章)\s*·/.test(t)) h.classList.add("hd-act");
    });
  }

  function injectMeta() {
    var article = document.querySelector(".md-content__article, article.md-content__inner");
    if (!article) return;
    // 首页与目录页不加阅读信息
    if (article.querySelector(".book-hero")) return;
    if (article.querySelector(".book-meta")) return;

    var h1 = article.querySelector("h1");
    if (!h1) return;

    var clone = article.cloneNode(true);
    clone.querySelectorAll("script,style,.book-meta").forEach(function (n) {
      n.remove();
    });
    var info = readingTime(clone.textContent || "");

    // 从 URL 推断所属篇章（目录是「第X章-XX篇」，显示为「第X部 · XX篇」）
    var path = decodeURIComponent(location.pathname);
    var part = "附录";
    var chapter = path.match(/第([一二三四])章-([^/]+)/);
    if (chapter) part = "第" + chapter[1] + "部 · " + chapter[2];
    else if (/伴星/.test(path)) part = "外传 · 伴星任务";
    else if (/危行/.test(path)) part = "外传 · 危行任务";
    else if (/活动/.test(path)) part = "外传 · 活动剧情";
    else if (/导读|版本年表/.test(path)) part = "序卷";

    var meta = document.createElement("div");
    meta.className = "book-meta";
    meta.innerHTML =
      '<span>' + icon(ICONS.pin) + part + "</span>" +
      '<span>' + icon(ICONS.doc) + "约 " + info.chars.toLocaleString("zh-CN") + " 字</span>" +
      '<span>' + icon(ICONS.clock) + "阅读约 " + info.minutes + " 分钟</span>";
    h1.parentNode.insertBefore(meta, h1.nextSibling);
  }

  // 外链新窗口打开
  function externalLinks() {
    document.querySelectorAll(".md-typeset a[href^='http']").forEach(function (a) {
      var host = a.hostname;
      if (host && host !== location.hostname) {
        a.setAttribute("target", "_blank");
        a.setAttribute("rel", "noopener noreferrer");
      }
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", function () {
      normalizeHeadings();
      wrapTables();
      injectMeta();
      externalLinks();
    });
  } else {
    normalizeHeadings();
    wrapTables();
    injectMeta();
    externalLinks();
  }

  // navigation.instant 切页后重新注入
  if (window.document$) {
    window.document$.subscribe(function () {
      normalizeHeadings();
      wrapTables();
      injectMeta();
      externalLinks();
    });
  }
})();
