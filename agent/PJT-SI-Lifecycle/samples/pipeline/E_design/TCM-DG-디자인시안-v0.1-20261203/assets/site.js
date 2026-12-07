/* 테스트커머스 디자인 시안 — 메인 비주얼 전환.
   순서 막대가 5초 동안 차오르고 다 차면 다음 장 · 일시정지 버튼 · 포인터나 키보드 포커스가 머무는 동안 멈춤 ·
   동작 줄이기 설정이면 멈춘 채 시작 · 한 장뿐이면 전환과 조작부 없음. */
(function () {
  var root = document.querySelector("[data-hero]");
  if (!root) return;
  var slides = Array.prototype.slice.call(root.querySelectorAll(".hero__slide"));
  var dots = Array.prototype.slice.call(root.querySelectorAll(".hero__dot"));
  var toggle = root.querySelector(".hero__toggle");
  var stage = root.querySelector("[data-hero-stage]");
  var nowText = root.querySelector("[data-hero-now]");
  var paused = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var hover = false;
  var focus = false;
  var now = 0;
  root.classList.add("is-live");
  if (slides.length < 2) { root.classList.add("is-single"); return; }

  function show(n) {
    now = (n + slides.length) % slides.length;
    slides.forEach(function (s, k) {
      var on = k === now;
      s.classList.toggle("is-on", on);
      if (on) s.removeAttribute("inert"); else s.setAttribute("inert", "");
    });
    dots.forEach(function (d, k) {
      if (k === now) d.setAttribute("aria-current", "true"); else d.removeAttribute("aria-current");
    });
    root.setAttribute("data-tone", slides[now].getAttribute("data-tone") || "light");
    if (nowText) nowText.textContent = (now < 9 ? "0" : "") + (now + 1);
  }

  /* 순서 막대는 일시정지 · 포인터 · 포커스가 모두 아닐 때만 차오른다 (CSS 가 data-paused · data-hold 를 읽는다) */
  function hold() { root.setAttribute("data-hold", hover || focus ? "true" : "false"); }

  function setPaused(v) {
    paused = v;
    root.setAttribute("data-paused", v ? "true" : "false");
    toggle.setAttribute("data-paused", v ? "true" : "false");
    toggle.setAttribute("aria-label", v ? "자동 전환 다시 시작" : "자동 전환 일시정지");
    if (stage) stage.setAttribute("aria-live", v ? "polite" : "off");
  }

  root.addEventListener("animationend", function (e) { if (e.animationName === "hero-fill") show(now + 1); });
  dots.forEach(function (d, k) { d.addEventListener("click", function () { show(k); }); });
  toggle.addEventListener("click", function () { setPaused(!paused); });
  root.addEventListener("pointerenter", function () { hover = true; hold(); });
  root.addEventListener("pointerleave", function () { hover = false; hold(); });
  /* 키보드로 들어온 포커스일 때만 멈춘다 — 마우스로 누른 버튼에 남은 포커스는 세지 않는다 */
  function keyFocus(el) {
    if (!el || !root.contains(el)) return false;
    try { return el.matches(":focus-visible"); } catch (err) { return true; }
  }
  root.addEventListener("focusin", function (e) { focus = keyFocus(e.target); hold(); });
  root.addEventListener("focusout", function (e) { focus = keyFocus(e.relatedTarget); hold(); });

  show(0);
  setPaused(paused);
  hold();
})();
