/* Исправление контраста: единая тёмная палитра для нижних секций */
:root {
  --site-bg: #343a34 !important;
  --site-bg-soft: #3b423b !important;
  --site-card: rgba(43, 51, 44, .9) !important;
  --site-ink: #f4f1e9 !important;
  --site-muted: #d0d2c8 !important;
  --site-accent: #a8bdb0 !important;
  --site-accent-dark: #8ab9a7 !important;
  --site-line: rgba(238, 239, 229, .18) !important;
  --bg: #343a34 !important;
  --text: #f4f1e9 !important;
  --muted: #d0d2c8 !important;
  --gold: #a8bdb0 !important;
  --gold-soft: #c7d8ce !important;
}

html,
body {
  background: #343a34 !important;
  color: #f4f1e9 !important;
}

body {
  background: linear-gradient(180deg, #394039, #343a34 48%, #394039) !important;
}

.panel:not(.panel--hero),
#lead,
#quiz,
#contacts {
  background-color: #343a34 !important;
  color: #f4f1e9 !important;
}

/* Убираем белую вуаль с фотографий и затемняем их для читаемости */
.panel:not(.panel--hero) > .bg {
  opacity: .72 !important;
  filter: saturate(.82) brightness(.66) !important;
}

.panel:not(.panel--hero) > .bg:after,
.panel > .bg:after {
  background: linear-gradient(
    90deg,
    rgba(25, 31, 27, .78),
    rgba(25, 31, 27, .60) 50%,
    rgba(25, 31, 27, .78)
  ) !important;
}

/* Контраст заголовков и текста */
.panel:not(.panel--hero) h1,
.panel:not(.panel--hero) h2,
.panel:not(.panel--hero) h3,
.panel:not(.panel--hero) .sec-head h2,
.panel:not(.panel--hero) .k {
  color: #f4f1e9 !important;
  -webkit-text-fill-color: #f4f1e9 !important;
  background: none !important;
}

.panel:not(.panel--hero) p,
.panel:not(.panel--hero) .sub,
.panel:not(.panel--hero) li,
.panel:not(.panel--hero) .section-note {
  color: #d0d2c8 !important;
  -webkit-text-fill-color: #d0d2c8 !important;
}

.panel:not(.panel--hero) .kicker,
.panel:not(.panel--hero) .eyebrow,
.panel:not(.panel--hero) .sec-head .kicker {
  color: #b9d0c2 !important;
  -webkit-text-fill-color: #b9d0c2 !important;
  background: none !important;
}

/* Карточки */
.stat,
.svc,
.step,
.guar,
.city,
.about-card,
.rev-card,
.call-block,
.car-slide,
#lead .lead-shell,
.project-quiz {
  background: rgba(43, 51, 44, .9) !important;
  color: #f4f1e9 !important;
  border-color: rgba(238, 239, 229, .2) !important;
  box-shadow: 0 12px 30px rgba(0, 0, 0, .2) !important;
  backdrop-filter: blur(6px) !important;
  -webkit-backdrop-filter: blur(6px) !important;
}

/* Шапка и подвал */
#header,
#header.solid {
  background: rgba(39, 46, 40, .96) !important;
  color: #f4f1e9 !important;
  border-bottom: 1px solid rgba(238, 239, 229, .16) !important;
}

#header a,
#menu a,
#header .header-call,
#header .brand-txt .name {
  color: #f4f1e9 !important;
  -webkit-text-fill-color: #f4f1e9 !important;
  background: none !important;
}

#header .brand-txt .sub {
  color: #c5d2c8 !important;
  -webkit-text-fill-color: #c5d2c8 !important;
}

#menu {
  background: #303831 !important;
  border-color: rgba(238, 239, 229, .16) !important;
}

footer,
.footer {
  background: #292f2a !important;
  color: #d0d2c8 !important;
}

footer a,
.footer a,
footer .flogo {
  color: #f4f1e9 !important;
}

/* Поля формы */
#quiz .project-quiz,
#quiz .quiz-options label,
#quiz input:not([type="radio"]),
#quiz select,
#quiz textarea {
  background: rgba(29, 35, 31, .92) !important;
  color: #f4f1e9 !important;
  border-color: rgba(238, 239, 229, .26) !important;
}

#quiz .quiz-options label span,
#quiz label,
#quiz legend,
#quiz .quiz-step-label span {
  color: #f4f1e9 !important;
  -webkit-text-fill-color: #f4f1e9 !important;
}

/* Содержимое остаётся видимым, даже если скрипт анимации не запустился */
html.js .reveal:not(.in),
html.js .rv:not(.in) {
  opacity: 1 !important;
  visibility: visible !important;
  transform: none !important;
  filter: none !important;
  will-change: auto !important;
}
