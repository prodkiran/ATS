(function () {
  'use strict';

  if (!window.matchMedia('(pointer: fine)').matches) return;
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

  var dot = document.querySelector('.cursor-dot');
  var ring = document.querySelector('.cursor-ring');
  var glow = document.querySelector('.cursor-glow');
  if (!dot || !ring || !glow) return;

  document.body.classList.add('custom-cursor');

  var mouse = { x: -100, y: -100 };
  var dotPos = { x: -100, y: -100 };
  var ringPos = { x: -100, y: -100 };
  var glowPos = { x: -100, y: -100 };
  var visible = false;

  var INTERACTIVE = 'a, button, .btn, .tab, .dropzone, .history-item, input, textarea, select, [role="button"], [role="tab"], label';

  function lerp(a, b, t) {
    return a + (b - a) * t;
  }

  function setTransform(el, x, y) {
    el.style.transform = 'translate3d(' + x + 'px,' + y + 'px,0)';
  }

  function tick() {
    dotPos.x = lerp(dotPos.x, mouse.x, 0.55);
    dotPos.y = lerp(dotPos.y, mouse.y, 0.55);
    ringPos.x = lerp(ringPos.x, mouse.x, 0.14);
    ringPos.y = lerp(ringPos.y, mouse.y, 0.14);
    glowPos.x = lerp(glowPos.x, mouse.x, 0.08);
    glowPos.y = lerp(glowPos.y, mouse.y, 0.08);

    setTransform(dot, dotPos.x, dotPos.y);
    setTransform(ring, ringPos.x, ringPos.y);
    setTransform(glow, glowPos.x, glowPos.y);

    requestAnimationFrame(tick);
  }

  document.addEventListener('mousemove', function (e) {
    mouse.x = e.clientX;
    mouse.y = e.clientY;
    if (!visible) {
      visible = true;
      document.body.classList.remove('cursor-hidden');
    }
  });

  document.addEventListener('mouseleave', function () {
    document.body.classList.add('cursor-hidden');
    visible = false;
  });

  document.addEventListener('mouseenter', function () {
    if (visible) document.body.classList.remove('cursor-hidden');
  });

  document.addEventListener('mousedown', function () {
    document.body.classList.add('cursor-click');
  });

  document.addEventListener('mouseup', function () {
    document.body.classList.remove('cursor-click');
  });

  document.addEventListener('mouseover', function (e) {
    var t = e.target.closest(INTERACTIVE);
    document.body.classList.toggle('cursor-hover', !!t);
    document.body.classList.toggle('cursor-text', !!(t && t.matches('input, textarea')));
  });

  requestAnimationFrame(tick);
})();
