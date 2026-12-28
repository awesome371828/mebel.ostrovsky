/* ============================================================================
   Заявки в админке: полный состав данных, IP для сверки города,
   только два действия — «Пометить прочитанным» и «Удалить заявку».
   ========================================================================== */
(function () {
  'use strict';

  var LABELS = {
    name: 'Имя', phone: 'Телефон', city: 'Город', furniture_type: 'Тип мебели',
    style: 'Стиль', color: 'Цвет', shape: 'Форма', sections_count: 'Секций',
    appliances: 'Техника', facade: 'Фасад', countertop: 'Столешница', handle: 'Ручки',
    dimensions: 'Размеры помещения', details: 'Пожелания к проекту', additional: 'Дополнительно',
    contact_method: 'Способ связи', source: 'Источник', notes: 'Заметки',
    message: 'Сообщение', attachments: 'Вложения', photo_url: 'Фото помещения'
  };

  /* Служебные поля не дублируем в сетке — для них есть отдельный блок. */
  var HIDDEN = { id: 1, client_token: 1, ip_hash: 1, read: 1, at: 1, ip: 1, ua: 1,
                 page: 1, message: 1, attachments: 1, photo_url: 1,
                 personal_data_consent: 1, personal_data_consent_at: 1,
                 name: 1, phone: 1,
                 /* служебные статусы больше не показываем */
                 status: 1, responsible: 1, priority: 1 };

  var ORDER = ['city', 'furniture_type', 'style', 'color', 'shape', 'sections_count',
               'appliances', 'facade', 'countertop', 'handle', 'dimensions', 'details',
               'additional', 'contact_method', 'source', 'notes', 'repeat_client'];

  function text(value) {
    if (value === true) return 'Да';
    if (value === false) return 'Нет';
    if (value === null || value === undefined) return '';
    if (Array.isArray(value)) return value.join(', ');
    if (typeof value === 'object') return JSON.stringify(value);
    return String(value);
  }

  var VALUE_MAP = { site: 'Сайт', quiz: 'Форма расчёта', call: 'Звонок' };

  function value(raw) {
    var s = text(raw).trim();
    return VALUE_MAP[s.toLowerCase()] || s;
  }

  function label(key) {
    if (LABELS[key]) return LABELS[key];
    return String(key).replace(/_/g, ' ').replace(/^./, function (c) { return c.toUpperCase(); });
  }

  function prettyDate(raw) {
    var s = String(raw || '').replace('T', ' ');
    var m = s.match(/^(\d{4})-(\d{2})-(\d{2})[ ]?(\d{2}:\d{2})?/);
    if (!m) return s;
    return m[3] + '.' + m[2] + '.' + m[1] + (m[4] ? ', ' + m[4] : '');
  }

  /* Собираем все поля заявки: сначала осмысленные, затем любые незнакомые. */
  function facts(item) {
    var out = [], used = {};
    ORDER.forEach(function (key) {
      if (HIDDEN[key] || used[key]) return;
      if (item[key] === false) return;
      var v = text(item[key]).trim();
      if (!v) return;
      used[key] = 1;
      out.push({ key: key, label: label(key), value: value(v) });
    });
    Object.keys(item).forEach(function (key) {
      if (HIDDEN[key] || used[key]) return;
      if (item[key] === false) return;
      var v = text(item[key]).trim();
      if (!v) return;
      out.push({ key: key, label: label(key), value: value(v) });
    });
    return out;
  }

  function errorCard(message) {
    return '<div class="lead-empty">'
      + '<strong>Не удалось загрузить заявки</strong>'
      + '<span>' + esc(message || 'Сервер не ответил') + '</span>'
      + '<span style="margin-top:10px"><button class="btn" id="leadsRetry">Повторить</button></span>'
      + '</div>';
  }

  /* ------------------------------------------------------------- список */
  window.renderLeadList = function renderLeadList() {
    var out = q('#leadsOut');
    if (!out) return;

    var cache = window.LEADS_CACHE || [];
    var needle = String((q('#leadSearch') || {}).value || '').toLowerCase().trim();
    var filter = (q('#leadFilter') || {}).value || 'all';

    var items = cache.filter(function (item) {
      if (filter === 'new' && item.read) return false;
      if (filter === 'read' && !item.read) return false;
      if (!needle) return true;
      var haystack = Object.keys(item).map(function (k) { return text(item[k]); })
        .join(' ').toLowerCase();
      return haystack.indexOf(needle) >= 0;
    });

    var sort = (q('#leadSort') || {}).value;
    items.sort(function(a,b) {
      if (sort === 'unread' && !!a.read !== !!b.read) return a.read ? 1 : -1;
      var diff = String(b.at || '').localeCompare(String(a.at || ''));
      return sort === 'oldest' ? -diff : diff;
    });
    if (!items.length) {
      out.innerHTML = '<div class="lead-empty">'
        + '<strong>' + (cache.length ? 'Ничего не найдено' : 'Заявок пока нет') + '</strong>'
        + '<span>' + (cache.length
          ? 'Измените запрос или фильтр.'
          : 'Как только посетитель заполнит форму, заявка появится здесь целиком.') + '</span>'
        + '</div>';
      return;
    }

    out.innerHTML = items.map(function (item) {
      var name = esc(item.name || 'Без имени');
      var phone = esc(item.phone || '');
      var digits = String(item.phone || '').replace(/[^0-9+]/g, '');
      var ip = text(item.ip).trim();
      var ua = text(item.ua).trim();
      var page = text(item.page).trim();
      var consent = item.personal_data_consent ? 'Да' : 'Нет';
      var consentAt = prettyDate(item.personal_data_consent_at);
      var msg = text(item.message).trim();
      var list = facts(item);

      var grid = list.length
        ? '<div class="lead-grid">' + list.map(function (f) {
            return '<div class="lead-cell"><span>' + esc(f.label) + '</span><b>'
              + esc(f.value) + '</b></div>';
          }).join('') + '</div>'
        : '';

      function safeLink(url) {
        return typeof url === 'string' && /^(https:\/\/|\/media\/site-images\/|\/lead-media\/)/i.test(url);
      }
      var files = (Array.isArray(item.attachments) ? item.attachments : []).filter(safeLink).map(function (url, i) {
        return '<a class="lead-file-link" href="' + esc(url) + '" target="_blank" rel="noopener">'
          + 'Вложение ' + (i + 1) + ' ↗</a>';
      }).join('');
      if (safeLink(item.photo_url)) {
        files += '<a class="lead-file-link" href="' + esc(item.photo_url)
          + '" target="_blank" rel="noopener">Фото помещения ↗</a>';
      }

      return '<article class="lead-card' + (item.read ? '' : ' unread') + '" data-lead="'
        + esc(item.id) + '">'
        + '<header class="lead-head">'
          + '<div class="lead-ident">'
            + '<div class="lead-name">' + name + '</div>'
            + (phone
                ? '<a class="lead-phone" href="tel:' + esc(digits) + '">' + phone + '</a><button type="button" class="btn lead-copy" data-phone="' + esc(digits) + '">Скопировать номер</button>'
                : '<span class="lead-phone muted">телефон не указан</span>')
          + '</div>'
          + '<div class="lead-side">'
            + (item.read
                ? '<span class="lead-badge read">прочитано</span>'
                : '<span class="lead-badge new">новая</span>')
            + '<time class="lead-date">' + esc(prettyDate(item.at)) + '</time>'
          + '</div>'
        + '</header>'
        + (msg ? '<div class="lead-message"><span>Что написал клиент</span><p>' + esc(msg) + '</p></div>' : '')
        + grid
        + '<div class="lead-tech">'
          + '<div class="lead-cell ip"><span>IP-адрес</span><b>' + (ip ? esc(ip) : 'нет данных') + '</b></div>'
          + '<div class="lead-cell"><span>Страница заявки</span><b>' + (page ? esc(page) : '—') + '</b></div>'
          + '<div class="lead-cell"><span>Согласие на обработку ПД</span><b>' + consent
            + (consentAt ? '<br><span style="font-weight:500;font-size:11.5px">' + esc(consentAt) + '</span>' : '')
            + '</b></div>'
          + '<div class="lead-cell"><span>Номер заявки</span><b>' + esc(item.id) + '</b></div>'
          + (ua ? '<div class="lead-cell wide"><span>Браузер и устройство</span><b>' + esc(ua) + '</b></div>' : '')
        + '</div>'
        + (files ? '<div class="lead-files-admin">' + files + '</div>' : '')
        + '<details><summary class="lead-raw-toggle">Все данные заявки</summary>'
          + '<pre class="lead-raw">' + esc(JSON.stringify(item, null, 2)) + '</pre></details>'
        + '<footer class="lead-foot">'
          + (item.read
              ? '<span class="lead-done">Прочитано</span>'
              : '<button class="btn lead-mark" data-lead-read="' + esc(item.id) + '">Пометить прочитанным</button>')
          + '<button class="btn btn-red lead-del" data-delete-lead="' + esc(item.id) + '">Удалить заявку</button>'
        + '</footer>'
        + '</article>';
    }).join('');
  };

  /* --------------------------------------------------------- загрузка */
  window.loadLeads = function loadLeads() {
    var out = q('#leadsOut');
    if (out && !(window.LEADS_CACHE || []).length) {
      out.innerHTML = '<div class="lead-empty"><strong>Загружаем заявки…</strong>'
        + '<span>Секунду.</span></div>';
    }
    return api('/admin/api/leads').then(function (data) {
      window.LEADS_CACHE = Array.isArray(data.items) ? data.items : [];
      var unread = window.LEADS_CACHE.filter(function (x) { return !x.read; }).length;
      var today = new Date().toISOString().slice(0, 10);
      var todayCount = window.LEADS_CACHE.filter(function (x) {
        return String(x.at || '').slice(0, 10) === today;
      }).length;

      var total = q('#leadTotal'); if (total) total.textContent = window.LEADS_CACHE.length;
      var un = q('#leadUnread'); if (un) un.textContent = unread;
      var td = q('#leadToday'); if (td) td.textContent = todayCount;

      window.renderLeadList();
      if (typeof window.refreshLeadBadge === 'function') window.refreshLeadBadge();
      return window.LEADS_CACHE;
    }).catch(function (err) {
      if (out) out.innerHTML = errorCard(err && err.message ? err.message : '');
      var retry = q('#leadsRetry');
      if (retry) retry.onclick = window.loadLeads;
      throw err;
    });
  };

  /* ------------------------------------------------------- страница */
  window.renderLeads = function renderLeads() {
    q('#main').innerHTML =
      '<div class="page-head"><div>'
        + '<span class="eyebrow-admin">Входящие · заявки с сайта</span>'
        + '<h2>Заявки</h2>'
        + '<p class="hint">Каждая заявка целиком: контакты, параметры проекта, время согласия и IP-адрес для сверки города.</p>'
      + '</div><div class="live-pill"><i></i> Форма на сайте работает</div></div>'
      + '<div class="dashboard">'
        + '<div class="dash"><b id="leadTotal">0</b><span>всего заявок</span></div>'
        + '<div class="dash"><b id="leadUnread">0</b><span>не прочитано</span></div>'
        + '<div class="dash"><b id="leadToday">0</b><span>за сегодня</span></div>'
      + '</div>'
      + '<div class="lead-toolbar">'
        + '<input id="leadSearch" aria-label="Поиск заявок" class="lead-search" placeholder="Поиск: имя, телефон, город, текст заявки…">'
        + '<select id="leadFilter" aria-label="По статусу" class="lead-filter">'
          + '<option value="all">Все заявки</option>'
          + '<option value="new">Только новые</option>'
          + '<option value="read">Прочитанные</option>'
        + '</select>'
        + '<select id="leadSort" aria-label="Сортировка"><option value="recent">Сначала новые</option><option value="oldest">Сначала старые</option><option value="unread">Сначала непрочитанные</option></select>'
        + '<button class="btn" id="refreshLeads">Обновить</button>'
        + '<button class="btn" id="exportLeads">Экспорт CSV</button>'
      + '</div>'
      + '<div id="leadsOut"><div class="lead-empty"><strong>Загружаем заявки…</strong>'
        + '<span>Секунду.</span></div></div>';

    var search = q('#leadSearch');
    if (search) search.oninput = window.renderLeadList;
    var filter = q('#leadFilter');
    q('#leadSort').onchange = window.renderLeadList;
    if (filter) filter.onchange = window.renderLeadList;

    var refresh = q('#refreshLeads');
    if (refresh) refresh.onclick = function () { window.loadLeads().catch(function () {}); };
    var exp = q('#exportLeads');
    if (exp) exp.onclick = function () { window.location.href = '/admin/api/leads/export'; };

    var box = q('#leadsOut');
    if (box) {
      box.addEventListener('click', function (event) {
        var copy = event.target.closest('[data-phone]');
        if (copy) {
          var number = copy.dataset.phone;
          if (!navigator.clipboard) return window.prompt('Скопируйте номер',number);
          navigator.clipboard.writeText(number).then(function(){toast('Номер скопирован');})
            .catch(function(){window.prompt('Скопируйте номер',number);});
          return;
        }
        var mark = event.target.closest('[data-lead-read]');
        if (mark) {
          var id = mark.getAttribute('data-lead-read');
          mark.disabled = true;
          mark.textContent = 'Сохраняем…';
          api('/admin/api/leads/read', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ id: id })
          }).then(function () {
            toast('Заявка отмечена прочитанной');
            window.loadLeads();
          }).catch(function (err) {
            toast('Не удалось отметить: ' + (err.message || ''), true);
            mark.disabled = false;
            mark.textContent = 'Пометить прочитанным';
          });
          return;
        }

        var del = event.target.closest('[data-delete-lead]');
        if (del) {
          var leadId = del.getAttribute('data-delete-lead');
          if (!leadId || !confirm('Удалить эту заявку навсегда?')) return;
          del.disabled = true;
          del.textContent = 'Удаляем…';
          api('/admin/api/leads/delete', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ id: leadId })
          }).then(function () {
            window.LEADS_CACHE = (window.LEADS_CACHE || []).filter(function (x) {
              return String(x.id) !== String(leadId);
            });
            toast('Заявка удалена');
            window.loadLeads();
          }).catch(function (err) {
            toast('Не удалось удалить: ' + (err.message || ''), true);
            del.disabled = false;
            del.textContent = 'Удалить заявку';
          });
          return;
        }

        if (event.target.closest('#leadsRetry')) {
          window.loadLeads().catch(function () {});
        }
      });
    }

    window.loadLeads().catch(function () {});
  };

  /* Догружаем заявки сразу после входа, чтобы счётчик был честным. */
  document.addEventListener('DOMContentLoaded', function () {
    if (typeof window.refreshLeadBadge === 'function') {
      try { window.refreshLeadBadge(); } catch (e) {}
    }
  });
})();

/* Navigation is rebuilt by the editor after each tab change. */
(function () {
  const side = document.getElementById('side');
  const header = document.querySelector('body.admin-shell > header');
  if (!side || !header) return;
  const mobile = matchMedia('(max-width: 980px)');
  const toggle = document.createElement('button');
  toggle.type = 'button';
  toggle.id = 'cmsMenu';
  toggle.textContent = 'Разделы';
  toggle.setAttribute('aria-controls', 'side');
  header.prepend(toggle);
  const icons = {
    overview:'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z',
    leads:'M3 5h18v14H3z M3 6l9 7 9-7',
    audit:'M4 12a8 8 0 1 1 2 6 M4 6v6h6 M12 7v5l3 2',
    people:'M5 21v-2a7 5 0 0 1 14 0v2 M12 3a4 4 0 1 0 .01 0',
    employees:'M3 6h18v14H3z M8 6V3h8v3 M3 12h18 M12 11v3',
    seo:'M10 3a7 7 0 1 0 .01 0 M15 15l6 6',
    code:'M7 6l-5 6 5 6 M17 6l5 6-5 6 M14 3l-4 18',
    design:'M3 20l1-5L16 3l5 5L9 20z M13 6l5 5',
    works:'M3 4h18v16H3z M3 16l5-5 5 5 3-3 5 5 M15 8h1',
    hero:'M2 11l10-8 10 8 M5 10v11h14V10 M10 21v-7h4v7',
    reviews:'M3 4h18v13H9l-6 4z M7 9h10 M7 13h6',
    stats:'M4 20v-6 M12 20V4 M20 20V9',
    other:'M4 5h16M4 12h12M4 19h8'
  };
  function decorate() {
    side.querySelectorAll('.nav-group').forEach(group => {
      group.hidden = !group.nextElementSibling || group.nextElementSibling.classList.contains('nav-group');
    });
    const fold = side.querySelector('#sideCollapse');
    if (fold) fold.setAttribute('aria-label','Свернуть или развернуть меню');
    side.querySelectorAll('a[data-tab]').forEach(link => {
      link.tabIndex = 0;
      link.setAttribute('role','button');
      link.title = link.querySelector('.cap').textContent;
      if (link.classList.contains('active')) link.setAttribute('aria-current','page');
      const path = icons[link.dataset.tab] || icons.other;
      link.querySelector('.nav-ico').innerHTML = '<svg aria-hidden="true" width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="'+path+'"/></svg>';
    });
  }
  function menu(open) {
    document.body.classList.toggle('cms-open',open);
    toggle.setAttribute('aria-expanded',String(open));
    toggle.textContent = open ? 'Закрыть' : 'Разделы';
    if (open) side.querySelector('.active')?.scrollIntoView({block:'nearest'});
  }
  new MutationObserver(decorate).observe(side,{childList:true});
  decorate();
  menu(false);
  toggle.onclick = () => menu(!document.body.classList.contains('cms-open'));
  document.addEventListener('keydown', e => {
    if (e.key==='Escape' && document.body.classList.contains('cms-open')) {menu(false);toggle.focus();}
    const tab=e.target.closest('#side a[data-tab]');
    if (tab && (e.key==='Enter'||e.key===' ')) {e.preventDefault();tab.click();}
  });
  document.addEventListener('click', e => {
    if (!mobile.matches || toggle.contains(e.target)) return;
    if (e.target.closest('#side a[data-tab]') || !side.contains(e.target)) menu(false);
  },true);
  mobile.addEventListener('change',()=>menu(false));
  const sizeHeader=()=>document.documentElement.style.setProperty('--cms-head',header.offsetHeight+'px');
  if(window.ResizeObserver)new ResizeObserver(sizeHeader).observe(header);
  sizeHeader();
})();
