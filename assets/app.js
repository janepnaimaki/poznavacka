/* Poznávačka – logika stránky */
(function () {
  "use strict";

  var GROUPS = ["NON-BILATERALIA", "PLOŠTĚNCI", "KROUŽKOVCI", "MĚKKÝŠI", "HLÍSTICE", "OSTATNÍ"];
  var GROUP_LABEL = {
    "NON-BILATERALIA": "Non-bilateralia",
    "PLOŠTĚNCI": "Ploštěnci",
    "KROUŽKOVCI": "Kroužkovci",
    "MĚKKÝŠI": "Měkkýši",
    "HLÍSTICE": "Hlístice",
    "OSTATNÍ": "Ostatní"
  };

  var data = (window.ORGANISMS || []).slice();
  var activeGroups = new Set(GROUPS);
  var pool = [];
  var index = 0;
  var current = null;
  var answered = false;
  var score = { correct: 0, total: 0, streak: 0 };
  var mode = "quiz";
  var cardIndex = 0;

  /* ---------- pomocné ---------- */
  function normalize(text) {
    return String(text || "")
      .toLowerCase()
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .replace(/[^a-z0-9 ]/g, " ")
      .replace(/\s+/g, " ")
      .trim();
  }

  function shuffle(arr) {
    var a = arr.slice();
    for (var i = a.length - 1; i > 0; i--) {
      var j = Math.floor(Math.random() * (i + 1));
      var t = a[i]; a[i] = a[j]; a[j] = t;
    }
    return a;
  }

  function filtered() {
    return data.filter(function (o) { return activeGroups.has(o.group); });
  }

  function $(id) { return document.getElementById(id); }

  /* ---------- filtry skupin ---------- */
  function buildChips() {
    var box = $("groupChips");
    box.innerHTML = "";

    var all = document.createElement("button");
    all.className = "chip on";
    all.textContent = "Vše (" + data.length + ")";
    all.onclick = function () {
      var everythingOn = activeGroups.size === GROUPS.length;
      activeGroups = everythingOn ? new Set() : new Set(GROUPS);
      syncChips();
    };
    box.appendChild(all);

    GROUPS.forEach(function (g) {
      var count = data.filter(function (o) { return o.group === g; }).length;
      if (!count) return;
      var b = document.createElement("button");
      b.className = "chip on";
      b.dataset.group = g;
      b.textContent = GROUP_LABEL[g] + " (" + count + ")";
      b.onclick = function () {
        if (activeGroups.has(g)) activeGroups.delete(g);
        else activeGroups.add(g);
        if (!activeGroups.size) activeGroups.add(g);
        syncChips();
      };
      box.appendChild(b);
    });
  }

  function syncChips() {
    var chips = $("groupChips").querySelectorAll(".chip");
    chips[0].classList.toggle("on", activeGroups.size === GROUPS.length);
    for (var i = 1; i < chips.length; i++) {
      chips[i].classList.toggle("on", activeGroups.has(chips[i].dataset.group));
    }
    restart();
    renderList();
  }

  /* ---------- kvíz ---------- */
  function restart() {
    pool = shuffle(filtered());
    index = 0;
    score = { correct: 0, total: 0, streak: 0 };
    updateScore();
    nextQuestion();
  }

  function nextQuestion() {
    if (!pool.length) {
      current = null;
      $("quizImage").removeAttribute("src");
      $("quizGroup").textContent = "–";
      $("quizCounter").textContent = "";
      $("answer").value = "";
      $("answer").disabled = true;
      $("feedback").className = "feedback";
      $("feedback").textContent = "Vyber aspoň jednu skupinu organismů.";
      $("progressBar").style.width = "0%";
      $("progressText").textContent = "Žádný organismus ve výběru";
      return;
    }
    if (index >= pool.length) {
      pool = shuffle(pool);
      index = 0;
    }
    current = pool[index];
    answered = false;
    $("answer").value = "";
    $("answer").disabled = false;
    $("feedback").textContent = "";
    $("feedback").className = "feedback";
    $("hint").textContent = "";
    $("quizImage").src = current.img;
    $("quizImage").alt = "obrázek: " + current.group.toLowerCase();
    $("quizGroup").textContent = GROUP_LABEL[current.group];
    $("quizCounter").textContent = (index + 1) + " / " + pool.length;
    $("answer").focus();
    $("submitBtn").textContent = "Odeslat";
    updateProgress();
  }

  function updateProgress() {
    var pct = pool.length ? (index / pool.length) * 100 : 0;
    $("progressBar").style.width = pct + "%";
    $("progressText").textContent = pool.length
      ? "Otázka " + Math.min(index + 1, pool.length) + " z " + pool.length
      : "Vyber aspoň jednu skupinu";
  }

  function updateScore() {
    $("scoreCorrect").textContent = score.correct;
    $("scoreTotal").textContent = score.total;
    $("scoreStreak").textContent = score.streak;
  }

  function matches(answer) {
    var a = normalize(answer);
    if (!a) return false;
    if (a === normalize(current.name)) return true;
    return (current.aliases || []).some(function (alias) {
      return normalize(alias) === a;
    });
  }

  function submit() {
    if (!current) return;
    if (answered) { index++; nextQuestion(); return; }

    var value = $("answer").value.trim();
    if (!value) { $("answer").focus(); return; }

    answered = true;
    score.total++;
    var fb = $("feedback");

    if (matches(value)) {
      score.correct++;
      score.streak++;
      fb.className = "feedback ok";
      fb.innerHTML = "✅ Správně — " + current.name;
    } else {
      score.streak = 0;
      fb.className = "feedback bad";
      fb.innerHTML = "❌ Špatně. Správně je <strong>" + current.name + "</strong>" +
        (current.latin ? "<small>" + current.latin + "</small>" : "");
    }

    updateScore();
    $("answer").disabled = true;
    $("submitBtn").textContent = "Další →";
  }

  function skip() {
    if (!current) return;
    if (answered) { index++; nextQuestion(); return; }
    answered = true;
    score.total++;
    score.streak = 0;
    updateScore();
    $("feedback").className = "feedback bad";
    $("feedback").innerHTML = "➡️ Správně je <strong>" + current.name + "</strong>" +
      (current.latin ? "<small>" + current.latin + "</small>" : "");
    $("answer").disabled = true;
    $("submitBtn").textContent = "Další →";
  }

  function hint() {
    if (!current || answered) return;
    $("hint").textContent = "Napověda: " + current.name[0].toUpperCase() +
      "… (" + current.name.length + " znaků, " + GROUP_LABEL[current.group] + ")";
  }

  /* ---------- kartičky ---------- */
  function showCard() {
    var list = filtered();
    if (!list.length) return;
    if (cardIndex >= list.length) cardIndex = 0;
    if (cardIndex < 0) cardIndex = list.length - 1;
    var item = list[cardIndex];
    $("cardImage").src = item.img;
    $("cardImage").alt = "obrázek: " + item.group.toLowerCase();
    $("cardGroup").textContent = GROUP_LABEL[item.group];
    $("cardCounter").textContent = (cardIndex + 1) + " / " + list.length;
    $("cardName").textContent = item.name;
    $("cardLatin").textContent = item.latin || "";
    $("cardAnswer").classList.add("hidden");
    $("revealBtn").classList.remove("hidden");
  }

  /* ---------- přehled ---------- */
  function renderList() {
    var grid = $("listGrid");
    var q = normalize($("search").value);
    var items = filtered().filter(function (o) {
      if (!q) return true;
      return normalize(o.name).indexOf(q) !== -1 || normalize(o.latin || "").indexOf(q) !== -1;
    });

    grid.innerHTML = items.map(function (o) {
      return '<article class="tile">' +
        '<img src="' + o.img + '" alt="' + o.name + '" loading="lazy">' +
        '<div class="tile-body"><strong>' + o.name + '</strong>' +
        '<span>' + GROUP_LABEL[o.group] + '</span></div></article>';
    }).join("");

    $("listCount").textContent = items.length + " druhů";
  }

  /* ---------- přepínání ---------- */
  function setMode(next) {
    mode = next;
    document.querySelectorAll(".tab").forEach(function (t) {
      t.classList.toggle("active", t.dataset.mode === next);
    });
    document.querySelectorAll(".panel").forEach(function (p) {
      p.classList.toggle("active", p.id === next);
    });
    if (next === "cards") showCard();
    if (next === "list") renderList();
    if (next === "quiz") $("answer").focus();
  }

  /* ---------- události ---------- */
  document.querySelectorAll(".tab").forEach(function (tab) {
    tab.onclick = function () { setMode(tab.dataset.mode); };
  });

  $("submitBtn").onclick = submit;
  $("skipBtn").onclick = skip;
  $("hintBtn").onclick = hint;
  $("revealBtn").onclick = function () {
    $("cardAnswer").classList.remove("hidden");
    $("revealBtn").classList.add("hidden");
  };
  $("nextBtn").onclick = function () { cardIndex++; showCard(); };
  $("prevBtn").onclick = function () { cardIndex--; showCard(); };
  $("search").oninput = renderList;

  document.addEventListener("keydown", function (e) {
    if (e.target.tagName === "INPUT" && e.target.type === "search") return;
    if (mode === "quiz") {
      if (e.key === "Enter" && e.target.id === "answer") { e.preventDefault(); submit(); }
      if (e.key === "Escape") { e.preventDefault(); skip(); }
      if (e.key.toLowerCase() === "h" && e.target.id !== "answer") { hint(); }
    } else if (mode === "cards") {
      if (e.key === "ArrowRight") showCardBy(1);
      if (e.key === "ArrowLeft") showCardBy(-1);
      if (e.key === " ") { e.preventDefault(); $("revealBtn").click(); }
    }
  });

  function showCardBy(delta) { cardIndex += delta; showCard(); }

  /* ---------- start ---------- */
  buildChips();
  restart();
  showCard();
  renderList();
})();
