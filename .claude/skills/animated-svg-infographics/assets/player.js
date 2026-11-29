/* One state function owns all visible motion. The playback clock is an adapter. */
(() => {
  "use strict";
  const root = document.getElementById("asvg-player");
  const specification = JSON.parse(document.getElementById("asvg-data").textContent);
  const ui = specification.ui;
  const duration = specification.durationSeconds;
  const formatSeconds = number => number.toLocaleString(specification.language, {
    minimumFractionDigits: 1, maximumFractionDigits: 1
  });
  const playButton = document.getElementById("asvg-play");
  const overviewButton = document.getElementById("asvg-overview");
  const stepButton = document.getElementById("asvg-step");
  const slider = document.getElementById("asvg-timeline");
  const clock = document.getElementById("asvg-time");
  const status = document.getElementById("asvg-status");
  const preference = window.matchMedia("(prefers-reduced-motion: reduce)");
  const targets = new Map();
  for (const element of root.querySelectorAll("[data-motion-target]")) {
    const key = element.dataset.motionTarget;
    if (!targets.has(key)) targets.set(key, []);
    targets.get(key).push(element);
  }
  const arrows = Array.from(root.querySelectorAll("[data-arrow-for]"));
  const labels = Array.from(root.querySelectorAll("[data-edge-label-for]"));
  const pulsePaths = new Map();
  for (const pulse of root.querySelectorAll("[data-path-target]")) {
    const local = pulse.closest("svg");
    const path = local.querySelector(`[data-motion-target="${pulse.dataset.pathTarget}"]`);
    pulsePaths.set(pulse, {path, length: path.getTotalLength()});
  }
  let time = duration;
  let playing = false;
  let animationFrame = 0;
  let origin = 0;
  const clamp = number => Math.max(0, Math.min(1, number));
  const progress = (t, beat) => clamp((t - beat.start) / beat.duration);
  const smooth = number => number * number * (3 - 2 * number);
  const stepStops = [...new Set([0, ...specification.beats.map(beat =>
    Math.min(duration, beat.start + beat.duration)), duration])]
    .filter(Number.isFinite).sort((a, b) => a - b);

  function applyAt(seconds) {
    if (typeof seconds !== "number" || !Number.isFinite(seconds)) {
      throw new TypeError(ui.invalidTime);
    }
    time = Math.max(0, Math.min(duration, seconds));
    // Restore every property we own before deriving the requested state.
    for (const [key, elements] of targets) {
      for (const element of elements) {
        element.style.opacity = key.startsWith("pulse-") ? "0" : "1";
        element.style.transform = "none";
        if (key.startsWith("edge-")) element.style.strokeDashoffset = "0";
        if (key.startsWith("pulse-")) {
          element.setAttribute("cx", "0");
          element.setAttribute("cy", "0");
        }
      }
    }
    arrows.forEach(element => { element.style.opacity = "1"; });
    labels.forEach(element => { element.style.opacity = "1"; });
    for (const beat of specification.beats) {
      const p = progress(time, beat);
      for (const element of targets.get(beat.target) || []) {
        if (beat.effect === "reveal") {
          const eased = 1 - (1 - p) ** 3;
          element.style.opacity = String(eased);
          element.style.transform = `translateY(${8 * (1 - eased)}px)`;
        } else if (beat.effect === "draw") {
          element.style.strokeDashoffset = String(1 - smooth(p));
        } else if (beat.effect === "flow" && p > 0 && p < 1) {
          const geometry = pulsePaths.get(element);
          if (geometry) {
            const point = geometry.path.getPointAtLength(geometry.length * p);
            element.setAttribute("cx", String(point.x));
            element.setAttribute("cy", String(point.y));
            element.style.opacity = "1";
          }
        }
      }
      if (beat.effect === "draw") {
        const alpha = String(clamp((time - beat.start - beat.duration) / .12));
        arrows.filter(element => element.dataset.arrowFor === beat.target)
          .forEach(element => { element.style.opacity = alpha; });
        labels.filter(element => element.dataset.edgeLabelFor === beat.target)
          .forEach(element => { element.style.opacity = alpha; });
      }
    }
    slider.value = String(time);
    const current = formatSeconds(time), total = formatSeconds(duration);
    slider.setAttribute("aria-valuetext", ui.timeAria.replace("{time}", current).replace("{duration}", total));
    clock.textContent = `${current} / ${total} s`;
  }

  function pause() {
    playing = false;
    cancelAnimationFrame(animationFrame);
    playButton.textContent = ui.play;
    playButton.setAttribute("aria-label", time >= duration ? ui.playFromStart : ui.playAnimation);
    status.textContent = preference.matches ? ui.reducedMotion :
      time >= duration ? ui.complete : ui.paused;
  }

  function renderAt(seconds) {
    applyAt(seconds);
    pause();
  }

  function showStatic() {
    renderAt(duration);
  }

  function nextStep() {
    // All state is reconstructed from absolute time; stepping never resumes
    // a previous requestAnimationFrame or accumulates transforms.
    const reference = time >= duration - 0.001 ? 0 : time;
    const next = stepStops.find(value => value > reference + 0.001);
    renderAt(next === undefined ? duration : next);
  }

  function tick(now) {
    if (!playing) return;
    applyAt((now - origin) / 1000);
    if (time >= duration) pause();
    else animationFrame = requestAnimationFrame(tick);
  }

  function play() {
    if (preference.matches) {
      showStatic();
      return;
    }
    if (playing) return;
    if (time >= duration) applyAt(0);
    origin = performance.now() - time * 1000;
    playing = true;
    playButton.textContent = ui.pause;
    playButton.setAttribute("aria-label", ui.pauseAnimation);
    status.textContent = ui.playing;
    animationFrame = requestAnimationFrame(tick);
  }

  function preferenceChanged() {
    if (preference.matches) showStatic();
    else pause();
    playButton.disabled = preference.matches;
  }

  playButton.addEventListener("click", () => playing ? pause() : play());
  overviewButton.addEventListener("click", showStatic);
  if (stepButton) stepButton.addEventListener("click", nextStep);
  slider.addEventListener("input", () => renderAt(Number(slider.value)));
  preference.addEventListener("change", preferenceChanged);
  window.addEventListener("beforeprint", showStatic);
  document.addEventListener("visibilitychange", () => { if (document.hidden) pause(); });
  window.infographic = Object.freeze({durationSeconds: duration, renderAt, showStatic, nextStep, play, pause,
    getTime: () => time, isPlaying: () => playing});
  showStatic();
  preferenceChanged();
})();
