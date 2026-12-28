# -*- coding: utf-8 -*-
"""
mebel.py — «Кухни Островский»: сайт + админка (CMS) на Supabase + AI-помощник.

Как это работает
----------------
1. Весь HTML/CSS/JS публичного сайта хранится в PAGE внутри mebel.py.
2. Шаблоны админки и страницы входа хранятся в ADMIN_HTML и ADMIN_LOGIN_HTML внутри mebel.py.
3. Контент лежит в Supabase (таблица site_content, строка id=1, колонка data jsonb).
4. Сервер подставляет данные CMS в шаблоны и отдаёт готовый HTML. Поэтому правки в админке видны на сайте сразу.
5. Картинки с VK проксируются через /img?u=... (кэш + подмена Referer).
6. Загрузка файлов из админки идёт в Supabase Storage (публичный бакет),
   если Storage недоступен — файл сохраняется как data-URL.

Админка: /admin  (логин/пароль — переменные ADMIN_LOGIN и ADMIN_PASSWORD)

Переменные окружения (RelaxDev → Environment)
---------------------------------------------
PORT, DOMAIN, ADMIN_LOGIN, ADMIN_PASSWORD,
SUPABASE_URL, SUPABASE_ANON_KEY, SUPABASE_SERVICE_KEY, SUPABASE_BUCKET, SUPABASE_TABLE,
YANDEX_API_KEY, FOLDER_ID, GIGACHAT_AUTH_KEY, AI_PROVIDER (yandex|gigachat|auto)
"""

import base64
import gzip
import hashlib
import hmac
import html as _html
import io
import json
import os
import re
import secrets
import ssl
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
import postgres_store
from datetime import date, datetime, timezone
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

# ============================================================
#  КОНФИГ
# ============================================================
PORT = int(os.environ.get("PORT", "8080"))
DOMAIN = "https://www.кухниостровский.рф"  # единый канонический домен сайта
# Мессенджер MAX — единая ссылка для всех упоминаний на сайте.
VK_URL = "https://vk.ru/mebel.ostrovsky"
MAX_URL = "https://max.ru/u/f9LHodD0cOLkOe-0ry1E-iPN0dQsDrEfuWMpHG9UhcGpqwtMAgC0KlOlVmM"
ROOT = os.path.dirname(os.path.abspath(__file__))
SITE_BACKEND = os.getenv("SITE_BACKEND", "supabase").strip().lower()
if SITE_BACKEND not in ("supabase", "postgres"):
    raise RuntimeError("SITE_BACKEND must be supabase or postgres")
USE_POSTGRES = SITE_BACKEND == "postgres"
if USE_POSTGRES:
    # Deliberately refuse to boot into a half-migrated site.
    postgres_store.assert_cutover_ready()
_PG_PREPARED = False
_PG_PREPARE_LOCK = threading.Lock()

def _pg_prepare():
    global _PG_PREPARED
    if not _PG_PREPARED:
        with _PG_PREPARE_LOCK:
            if not _PG_PREPARED:
                postgres_store.prepare()
                _PG_PREPARED = True


SUPABASE_URL = (os.environ.get("SUPABASE_URL") or "https://hliafkrpvmntpctmqwfu.supabase.co").rstrip("/")
SUPABASE_ANON = os.environ.get("SUPABASE_ANON_KEY", "").strip()
SUPABASE_SERVICE = os.environ.get("SUPABASE_SERVICE_KEY", "").strip()
BUCKET = os.environ.get("SUPABASE_BUCKET", "site-images")
DATA_TABLE = os.environ.get("SUPABASE_TABLE", "site_content")
EMPLOYEES_FILE = "employees.json"
ERROR_LOG_FILE = "system_errors.json"
ERROR_LOG_MAX = 250
TWOFA_FILE = "admin_2fa.json"
EMPLOYEE_ROLES = {"leader":"Руководитель","manager":"Менеджер","designer":"Дизайнер"}

ADMIN_LOGIN_ENV = os.environ.get("ADMIN_LOGIN", "").strip()
ADMIN_PASSWORD_ENV = os.environ.get("ADMIN_PASSWORD", "").strip()

YANDEX_API_KEY = os.environ.get("YANDEX_API_KEY", "")
FOLDER_ID = os.environ.get("FOLDER_ID", "")
GIGACHAT_AUTH_KEY = os.environ.get("GIGACHAT_AUTH_KEY", "")
AI_PROVIDER = (os.environ.get("AI_PROVIDER", "auto") or "auto").lower()

SESSION_TTL = 31536000
MAX_UPLOAD = 8 * 1024 * 1024
DATA_ROW_ID = 1
CACHE_TTL = 15
IMG_TTL = 604800
IMG_FAIL_TTL = 600
IMG_TIMEOUT = int(os.environ.get("IMG_TIMEOUT", "8"))
# IMG_PROXY=0 — отдавать картинки напрямую с VK (если на хостинге нет корневых сертификатов)
IMG_PROXY = (os.environ.get("IMG_PROXY", "1") or "1").lower() not in ("0", "false", "no", "off")
HTTP_TIMEOUT = 12

# Необязательная синхронизация опубликованного CMS-снимка в GitHub.
# Для записи нужен GitHub Personal Access Token в переменной окружения GITHUB_TOKEN.
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "").strip()
GITHUB_REPO = os.environ.get("GITHUB_REPO", "awesome371828/mebel.ostrovsky").strip().strip("/")
GITHUB_BRANCH = os.environ.get("GITHUB_BRANCH", "main").strip() or "main"
GITHUB_FILE = os.environ.get("GITHUB_FILE", "mebel.py").strip().lstrip("/") or "mebel.py"
GITHUB_SYNC = (os.environ.get("GITHUB_SYNC", "1") or "1").lower() not in ("0", "false", "no", "off")
GITHUB_API = "https://api.github.com"

# Favicon, вшитый прямо в файл: работает без интернета, без Pillow и без внешних ссылок
FAVICON_ICO_B64 = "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"
FAVICON_PNG180_B64 = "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9qce94Qnjtf3DZaGUVAwlcRELY2asgkwPwUpMzHMBYqKf0NTo6nZV4c45wCaFno8S/ia6Y9g7qq0djoGcexu+eaeXUcc9dbffeu+22599rN+6bYDG/3hikgzO/FADR7z2Mfs2LF65llnnXzq90xHI+c0sQ9AatNf3vm7b33LVZ+96uUvf+nPP+s5j3rUf3vJSy78xte+1F9eEbH0QfHe+6ra2H/LeG3v5v69owN7127b2zTj9bUDjTTldth42jfccONFF1703d/93S97+cummwcMX5m+1d3QNynzAEOmrT4u2F3pZgEE8x1GPu5U42iaogUAI0NAZjysBENRxldmmsnD4XxvZXVlaceRaDZPvffJ73rXO/fs2fP8X37edDrtD/pA01r6RH7pw3/1sbW1tcc/9ifRjHTPjfJrhjuO+LdPf+rNb37L+c867/se/ODJ5v5Xv/rXl5eXX3nxq5yvnPd2W4ZzzleVd86np1dV3vcHw6V+rw/nUuyMnK7VldUrPv43n7/6qt954xt3Hb27ntbMQkyDwaDX682Ur7OFyWy24cqPaKu+D7ensEIglwaQQ20cuSlqlprNaAqk5hPP+VvF3IpM8k9EXE8ne/Z8czqdsK/WDqyd/v0/9LZLLvnHK//x3Kc+de9t+5zvhWvTNE1vafUTn/i7Rz/qka973W+fe+459/2e75lsbnBuoACQ3mBww9evO++88x56xhnnnf+cyfpaPRkff9J9fuO1r7nssste99rXVoPl0EAOozMH1tZu/ubNKa3LpePmaHNtba2t/Me8tr526969z//VX7n/aaeNDuz3VRXygH379u0/sH8rvzpzujwLpWftkC2BIirvWJq0aeo7cKD+Fa94xZ3nOaZAYzvSWzCdsFWHidvSbwj6fNPxiJkf9vCH7dq5g4B6Mj7p3qeefv/73nDTnt3HHHPSKfeWehrKFuf9xvra17/x9Z8999xnPvOZUtfKHdJz9b3BZ//93yeT6Qte8KtHHX1MM51WlW/G4++63/12H33Urbfd9n2nnz5cGoay0zk32lg/6eSTf+gHH2Kt2DneXFs7/vjjf/AhD2ZzHMxuY3PzR3/0v577tHOnow2X+nVMtLa29oDTTn/AA05DU7eq0C200jELCTJjJrjEmsUahK6ri3va2TnfO5SNt2ayKfUkLTLYBqCDSujNeM7WzYgzkVVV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"
FAVICON_PNG32_B64 = "iVBORw0KGgoAAAANSUhEUgAAACAAAAAgCAIAAAD8GO2jAAAEFklEQVR42rVWTW8bVRS99743M45j54NEEImoaioWkUiFaGCVCrFBVAgWIJb8A34SQkhdItaVWCBRigQsEKQUgUpIQ4FSJ82XE0/n4917WIydD9cOjkSv5LFmnn3P3HfPPecxAHqaIfSU46kD+DPWQOi7Z+b/DQBAf7ozkgM0BJvPaHJR5KcLICfiRE79BWARFneOCgCUZXH9049/uftz5CMYwOREOo/TV1965c2lxb3tljhPBDMYoCHMLiw9t/DiwDr6AcxMRNbu3f3i5ueN8SYAYgbBiTvsHB4ctLXIyqzjnAfICGYIZfHg1+9n5l/wUTJqD0IISVLz3psBBGYScd575xyziPPivJoxwAJxHsww620k/zcAM6upmsGMmABmMjMDgQhV9L4N3Z7gHHOAipREfXsK4PQj9PiFIfmHAHD3wkzELMJMzMzMxEQAgZirxapcYjnfHKjp4yxlYVWtdsCJHKadvMhhaqFkIjOomZqaGrHDiADVcM1Oz157/VocxWYmzsWRZ+IiFBfnL9am556Jx1kEQEUBMyMWcW4kADNzzm21tm58dqM5MbG/t7+ysvLhB+/sbv7jo7gsi93WfWYnUYSyqJpgqsZMQwZ28Balafrb72tTk1O7e7sXLl7Y39vZ3dl0LiKCMIPYRbEVGTEDZBaM3TBFGNwcEVdLkjiOkziJorgnNgIiBYzIQEZs1aydJVJDKgBMVQ2mqqraGG/o5KSLYsCIiFicj7TIK8YCZuBhQjtUTQ1QVTMlwuof23/efxhH0Yl94O4QMJuqj6K3Lps/DwAfjamIfPTJ9a9v3Wo0mmpaJYaBpZoSLsuy0Wi+9sbbtbH6k3I3ZA5CgME7750Xkeb4+PTUZKPZNNWqHz1Co0s87+lcc/Ds3BwxtTZb7f39drudpunm5tbjLOsCHH9YnKSd9OUrV5rNiYFEGmA4lR5+dfPL7779JoSwuLhYlsX6+r0kSVRVRHqiRMxcGd+7772/cOnSQFt7AgDQMoOpr9V7JLZRzgYWSmYi7ne3PgCErAMNIBKRVqu1evv28vLyZquVpun8/PM/3blzeWnp0aNtwJrNiTzPNzY2rl69WqslTJX8ETvv4/pRLXL6LQIsVNLo47goy/X1e/VGM8vzg8PD6ZmZtbV156OHrdZffz8Iqj/8uFrRzDnfy8jQUstscAVW5lpmFceZpSyLLMsqrtTrdVUNIRBRkiQA8jwviqJerzvnvPeVVRwxxY81umJ+EgAaQt45+TsRqdqY59lOe7d7Szw7PeOcY2Yz6xrcCSthFj/WGNxkLTILOfVe58ioYJaXRS8HJ0nSx+xjAJiLx6R3ABhEUw0wBYGAYwhmYe5qEZGZVUunrBLEzOwjF9VGOniNFqfdmGmkU8V5gs9Ua/oXI1+PfOCUKloAAAAASUVORK5CYII="
_fav_bytes = {}


def _b64_bytes(s):
    if not s:
        return None
    if s not in _fav_bytes:
        try:
            _fav_bytes[s] = base64.b64decode(s)
        except Exception:
            _fav_bytes[s] = None
    return _fav_bytes[s]


FAVICON_URL = "https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/logo/logo-256.jpg"

# ============================================================
#  АНИМАЦИИ (вставляются в page.html, если их там ещё нет)
# ============================================================
# ============================================================
#  ДЕФОЛТНЫЙ КОНТЕНТ (актуальная версия сайта; БД перекрывает эти значения)
# ============================================================
# <<<GITHUB_CMS_DATA_START>>>
GITHUB_CMS_SNAPSHOT = {}
# <<<GITHUB_CMS_DATA_END>>>
# <<<DEFAULT_DATA_START>>>
DEFAULT_DATA = {'seo': {'favicon_url': 'https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/logo/logo-256.jpg', 'title': 'Кухни Островский — кухни на заказ в Ростове, Батайске и Азове | Мебель под ключ',
         'keywords': 'кухни на заказ Ростов-на-Дону, кухни на заказ Ростов, кухни Ростов, кухни Батайск, кухни на заказ Батайск, кухни Азов, кухни на заказ Азов, кухонный гарнитур Ростов, мебель на заказ Ростов, корпусная мебель Ростов, шкафы на заказ Ростов, гардеробные на заказ Ростов, прихожие на заказ Ростов, кухонный гарнитур Батайск, мебель на заказ Батайск, корпусная мебель Батайск, шкафы на заказ Батайск, гардеробные Батайск, прихожие Батайск, кухонный гарнитур Азов, мебель на заказ Азов, корпусная мебель Азов, шкафы на заказ Азов, гардеробные Азов, прихожие Азов, кухня по индивидуальным размерам Ростов, кухня по проекту Ростов, угловая кухня Ростов, прямая кухня Ростов, П-образная кухня Ростов, кухня с островом Ростов, современная кухня Ростов, классическая кухня Ростов, кухни Ростовская область, мебель на заказ Ростовская область',
         'og_image': 'https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/logo/logo-256.jpg',
         'description': 'Изготовление кухонь и корпусной мебели на заказ под ключ в Ростове-на-Дону, Батайске и Азове. Руководитель мастерской — Роман Островский. Телефон: +7 (950) 846-53-97.',
         'og_title': 'Кухни Островский — кухни на заказ в Ростове, Батайске и Азове',
         'og_description': 'Кухни и корпусная мебель на заказ под ключ в Ростове-на-Дону, Батайске и Азове. Роман Островский · +7 (950) 846-53-97.',
         'domain': 'https://www.кухниостровский.рф',
         'canonical': 'https://www.кухниостровский.рф/',
         'robots_meta': 'index, follow, max-snippet:-1, max-image-preview:large, max-video-preview:-1',
         'geo_region': 'RU-ROS',
         'geo_placename': 'Ростов-на-Дону',
         'geo_lat': '47.2357',
         'geo_lon': '39.7015',
         'yandex_verification': 'f7e96d07aee79bf3',
         'google_verification': 'dNSAELu64Y7aK5sjz_zpmhoz6YKn2PIZ03UKPwrgnCI',
         'metrika_id': '',
         'robots': '',
         'extra_urls': []},
 'code': {'head': '', 'body': ''},
 'quiz': {'kicker': 'РАСЧЁТ ПРОЕКТА', 'title': 'Расскажите о вашей мебели', 'subtitle': 'Ответьте на несколько вопросов — мастерская получит параметры проекта и свяжется с вами.', 'step1_title': 'Город и тип мебели', 'step2_title': 'Пожелания к проекту', 'step3_title': 'Контактные данные', 'city_label': 'Где нужен проект?', 'type_label': 'Что планируете изготовить?', 'style_label': 'Предпочтительный стиль', 'dimensions_label': 'Размеры или особенности помещения', 'details_label': 'Дополнительные пожелания', 'name_label': 'Ваше имя', 'phone_label': 'Номер телефона', 'submit_label': 'Отправить расчёт', 'success_title': 'Данные проекта отправлены', 'success_text': 'Спасибо! Мастерская свяжется с вами по указанному номеру.', 'bg': 'https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/works/w04.jpg'},
 'animations': {'enabled': True, 'parallax': False, 'hover3d': True, 'sparks': False, 'scroll_reveal': True,
                'text_reveal': False, 'loader': False, 'safe_mode': True, 'smooth_scroll': True, 'intensity': 'calm'},
 'sections': {'stats': True, 'about': True, 'consult': True, 'quiz': True, 'works': True, 'reviews': True,
              'services': True, 'process': True, 'guarantees': True, 'cities': True, 'cta': True,
              'contacts': True, 'footer': True, 'cookie': True},
 'design': {'bg': '#f6f4f0',
            'gold': '#1f2024',
            'gold_soft': '#ece9e3',
            'gold_deep': '#18181b',
            'text': '#292a28',
            'muted': '#6e706d',
            'fonts_url': 'https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap',
            'custom_css': '', 'radius': '24px', 'container': '1180px'},
 'brand': {'vk': 'https://vk.ru/mebel.ostrovsky',
            'max': MAX_URL,
           'sub': 'Ростов · Батайск · Азов',
           'name': 'Кухни Островский',
           'phone': '+7 (950) 846-53-97',
           'logo_url': 'https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/logo/logo-256.jpg',
           'phone_raw': '+79508465397'},
 'nav': {'items': [{'label': 'О мастерской', 'href': '#about'},
                   {'label': 'Работы', 'href': '#works'},
                   {'label': 'Отзывы', 'href': '#reviews'},
                   {'label': 'Услуги', 'href': '#services'},
                   {'label': 'Как работаем', 'href': '#process'},
                   {'label': 'Города', 'href': '#cities'},
                   {'label': 'Контакты', 'href': '#contacts'}],
         'cta_label': 'Рассчитать проект',
         'cta_href': '#quiz'},
 'hero': {'bg': 'https://sun9-49.vkuserphoto.ru/s/v1/ig2/54RqB_cEOPzF_Xj9-FdI8pIegVBTKXk1KqQ7UYCmZ6CO7lzkigXLPoiQurkUnKJRXvN60EnbppdZ61nbnwiuVh6I.jpg?quality=95&as=1448x1086&from=bu&u=3cGCCyzcPcdydR6nNijaiupMvTquIwYh9wVg-sQITaM&cs=1448x0', 'rotation_enabled': False, 'rotation_interval': 6500, 'rotation_images': ['https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/works/w01.jpg','https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/works/w04.jpg','https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/works/w06.jpg'],
          'sub': 'Создаём кухни и корпусную мебель под ключ в Ростове-на-Дону, Батайске и Азове — от первого замера до установки.',
          'btn1': 'Получить консультацию',
          'btn2': 'Смотреть работы',
          'eyebrow': 'Мебель, которая создаёт настроение',
          'title_em': 'Батайске, Ростове-на-Дону и Азове',
          'title_before': 'Кухни на заказ в ',
          'btn1_href': '#consult',
          'btn2_href': '#works',
          'watermark': 'Мебель',
          'scroll_cue': 'ПРОКРУТИТЕ ВНИЗ'},
 'stats': {'bg': 'https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/works/w02.jpg',
           'items': [{'prefix': '', 'num': '10', 'suffix': '+', 'decimal': '', 'label': 'лет опыта'},
                     {'prefix': '', 'num': '5', 'suffix': '', 'decimal': '0', 'label': 'средняя оценка клиентов'},
                     {'prefix': '', 'num': '9', 'suffix': '/10', 'decimal': '', 'label': 'клиентов по рекомендации'},
                     {'prefix': '', 'num': '100', 'suffix': '%', 'decimal': '', 'label': 'полный цикл под ключ'}]},
 'about': {'bg': 'https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/bg/about.jpg',
           'name': 'Роман Островский',
           'role': 'Основатель мастерской',
           'photo': 'https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/hd/about/roman.jpg',
           'title': 'Кухни и мебель, продуманные до мелочей',
           'kicker': 'Мастерская',
           'features': ['Кухни, шкафы, гардеробные и прихожие',
                        'Честный расчёт — без навязывания лишнего',
                        'Аккуратность, пунктуальность, сопровождение',
                        'Гарантия качества'],
           'card_text': 'С командой изготавливаем кухни и корпусную мебель по индивидуальным проектам — с учётом ваших идей, размеров '
                        'и задач.',
           'text': 'Помогаем продумать планировку и подобрать материалы. Находим решения даже для сложных помещений и нестандартных задач — '
                   'и сопровождаем проект от первой консультации до сборки и установки.'},
 'consult': {'bg': 'https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/bg/consult.jpg',
             'text': 'Позвоните или напишите в MAX. Обсудим вашу задачу, ответим на вопросы и договоримся о '
                     'бесплатном замере.',
             'title': 'Консультация',
             'kicker': 'Бесплатно',
             'phone': '+7 (950) 846-53-97',
             'phone_raw': '+79508465397'},
 'works': {'bg': 'https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/bg/works.jpg',
           'items': [{'alt': 'Кухня на заказ в Ростове',
                      'url': 'https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/works/w01.jpg'},
                     {'alt': 'Кухня на заказ в Батайске',
                      'url': 'https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/works/w02.jpg'},
                     {'alt': 'Кухня на заказ в Азове',
                      'url': 'https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/works/w03.jpg'},
                     {'alt': 'Мебель на заказ в Ростове',
                      'url': 'https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/works/w04.jpg'},
                     {'alt': 'Шкаф-купе на заказ',
                      'url': 'https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/works/w05.jpg'},
                     {'alt': 'Мебель на заказ в Батайске',
                      'url': 'https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/works/w06.jpg'},
                     {'alt': 'Кухня на заказ',
                      'url': 'https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/works/w07.jpg'},
                     {'alt': 'Мебель на заказ',
                      'url': 'https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/works/w08.jpg'},
                     {'alt': 'Кухня на заказ в Батайске',
                      'url': 'https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/works/w09.jpg'},
                     {'alt': 'Мебель на заказ',
                      'url': 'https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/works/w10.jpg'},
                     {'alt': 'Кухня на заказ',
                      'url': 'https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/works/w11.jpg'},
                     {'alt': 'Кухня на заказ',
                      'url': 'https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/works/w12.jpg'},
                     {'alt': 'Кухня на заказ',
                      'url': 'https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/works/w13.jpg'}],
           'title': 'Кухни и мебель, которые мы сделали',
           'kicker': 'Наши работы',
           'subtitle': 'Нажмите на фото, чтобы рассмотреть в большом размере.',
           'hint': 'ЛИСТАЙТЕ ПРОЕКТЫ',
           'watermark': 'Работы',
           'more_text': 'Больше работ — в сообществе',
           'more_label': 'ВКонтакте',
           'more_href': 'https://vk.ru/mebel.ostrovsky'},
 'reviews': {'bg': 'https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/bg/reviews.jpg',
             'items': [{'sub': 'Кухня на заказ',
                        'name': 'Виктория Брандикова',
                        'text': 'Заказывали у Романа кухню, всё прошло на высшем уровне, начиная от замеров, до установки! Мы очень '
                                'рады, что обратились именно к нему (нашли в объявлении и нам крупно повезло), Роман супер '
                                'профессионал своего дела!!! Кухня у нас маленькая, не стандартная, сверху выступы, вся на трубах, '
                                'расположение мойки и кухонной плиты не удобное и вытяжку мы хотели, но нам некуда было её '
                                'устанавливать (как мы думали), но Роман всё разрешил, практично разместил технику (в том числе и '
                                'вытяжку), переставил мойку, установил подсветку сделал кухню функциональной светлой, практичной и '
                                'современной. Кухня была готова в короткие сроки, установкой очень довольны, всё под ключ с установкой '
                                'техники и подключением, всё быстро, качественно, и чисто! Мы не ожидали такого результата, просто не '
                                'верится, что у нас теперь удобная, вместительная, современная кухня, о такой даже и не мечтали, даже '
                                'несмотря на то, что кухня бюджетная. За мебелью теперь только к Роману!!! Однозначно всем буду '
                                'рекомендовать!!!',
                        'stars': 5,
                        'video': '',
                        'avatar': 'https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/reviews/ava-01.jpg'},
                       {'sub': 'Кухня и гардеробная',
                        'name': 'Виктория Маренко',
                        'text': 'И вновь мы обратились к Роману! Понадобилась кухня. Кухня на самом деле очень удобная! Как и хотелось '
                                'она светлая, но не маркая. Как всегда учтены все пожелания и воплощены в жизнь! Очень трудно нам '
                                'дался выбор цветов, но Роман спокойно вынес все наши метания, выполнил работу достойно, внимательно и '
                                'аккуратно! Однозначно советую обращаться к нему. Гардеробную так же заказывали у Романа, и она '
                                'идеальна! Ответственный подход, качество, внимательность и чистота исполнения - его качества, которые '
                                'для нас важны.',
                        'stars': 5,
                        'video': '',
                        'avatar': 'https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/reviews/ava-02.jpg'},
                       {'sub': 'Шкаф, тумбы, прихожая',
                        'name': 'Любовь Петелько',
                        'text': 'Всем здравствуйте. Я заказала у Романа шкаф купе в спальню. Когда Роман приехал, я не совсем понимала '
                                'что я хочу, пообщавшись с ним, получила много советов и рекомендаций по составу и цвету шкафа. В '
                                'итоге решила в комплект заказать сразу тумбы, гарнитур под телевизор, и прихожую. Установили все '
                                'раньше обещанного срока. Я очень довольна и всем рекомендую. Роман специалист своего дела. Скоро буду '
                                'заказывать зону хранения балкона и самое главное кухню мечты. Спасибо!',
                        'stars': 5,
                        'video': '',
                        'avatar': 'https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/reviews/ava-03.jpg'},
                       {'sub': 'Шкаф и стенка',
                        'name': 'Дмитрий Юшенко',
                        'text': 'Заказывали у Романа шкаф и стенку в спальню. Работа вышла отличной, подсказал несколько удачных '
                                'решений наших хотелок. Все супер! Спасибо!',
                        'stars': 5,
                        'video': '',
                        'avatar': 'https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/reviews/ava-04.jpg'},
                       {'sub': 'Кухня на заказ',
                        'name': 'Екатерина Умнягина',
                        'text': 'Заказывали у Романа кухню, всё очень понравилось! Подбирали всё до мелочей, и Рома всё исполнил, как '
                                'мы хотели, за это мы ему очень благодарны. Всё сделано идеально, спрятали то, что не должно быть '
                                'видно, и получилось очень красиво. Спасибо, Рома, за эту крутую современную кухню!!!',
                        'stars': 5,
                        'video': '',
                        'avatar': 'https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/reviews/ava-05.jpg'},
                       {'sub': 'Два шкафа, гардеробная',
                        'name': 'Анастасия Зайцева',
                        'text': 'Заказывали у Романа два шкафа. Во время замеров у нас не было определённой идеи, как сделать '
                                'вместительный шкаф в нашу небольшую спальню, ещё и с несущей колонной. Роман подкинул прекрасную '
                                'идею, в итоге получился не просто шкаф, а целая угловая гардеробная, я была в восторге! Большой выбор '
                                'цветов и текстур. Работа выполнена в оговорённый срок и качественно. Большое спасибо за эстетичное '
                                'воплощение нашей мечты!',
                        'stars': 5,
                        'video': '',
                        'avatar': 'https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/reviews/ava-06.jpg'},
                       {'sub': 'Видеоотзыв · Кухня на заказ',
                        'name': 'Александр Карташев',
                        'text': '«Прям гордость квартиры! За приемлемую цену получили отличную кухню: выступ стояка закрыли пеналом, а '
                                'в ножку барного стола встроили розетки».',
                        'stars': 5,
                        'video': 'https://vk.ru/video_ext.php?oid=-212015374&id=456239019&hash=6abf300a7c2518d4',
                        'avatar': ''}],
             'title': 'Что говорят наши клиенты',
             'kicker': 'Отзывы',
             'subtitle': 'Истории клиентов и впечатления от готовых проектов.',
             'hint': 'ЛИСТАЙТЕ, ЧТОБЫ УВИДЕТЬ ДРУГИЕ ОТЗЫВЫ',
             'watermark': 'Отзывы',
             'video_poster': 'https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/bg/reviews.jpg',
             'more_text': 'Больше отзывов — в нашем сообществе',
             'more_label': 'ВКонтакте',
             'more_href': 'https://vk.ru/mebel.ostrovsky'},
 'services': {'bg': 'https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/bg/services.jpg',
              'items': [{'icon': 'M3 9.5 12 4l9 5.5M5 10v9h14v-9M8 19v-5h8v5M3 21h18M8 10h.01M12 10h.01M16 10h.01',
                         'text': 'Проектируем кухню точно под ваш размер, стиль и привычки — от классики до минимализма.',
                         'title': 'Кухни на заказ'},
                        {'icon': 'M5 3.5h14a1.5 1.5 0 0 1 1.5 1.5v15H3.5V5A1.5 1.5 0 0 1 5 3.5ZM12 4v16M7.5 8h1M15.5 8h1M7.5 12h1M15.5 12h1',
                         'text': 'Шкафы-купе, гардеробные, тумбы и комоды — встроенные и отдельно стоящие.',
                         'title': 'Шкафы и гардеробные'},
                        {'icon': 'M4 20V8.5L12 3l8 5.5V20M4 20h16M8 20v-6h8v6M7 9h.01M17 9h.01',
                         'text': 'Прихожие, стенки, гарнитуры под ТВ — аккуратно впишем в ваш интерьер.',
                         'title': 'Прихожие и стенки'},
                        {'icon': 'M14.5 6.5a4.5 4.5 0 0 0-5.8 5.8L3 18l3 3 5.7-5.7a4.5 4.5 0 0 0 5.8-5.8l-2.7 2.7-3-3 2.7-2.7Z',
                         'text': 'Профессиональная установка, аккуратная сборка и подключение техники.',
                         'title': 'Сборка и монтаж'},
                        {'icon': 'M4 7h16M4 17h16M7 4v6M11 4v3M15 4v6M19 14v6M4 4v16M20 4v16',
                         'text': 'Выезжаем на замер, делаем планировку и 3D-проект — бесплатно.',
                         'title': 'Замер и проект'},
                        {'icon': 'M20 7v5h-5M20 12a8 8 0 1 1-2.3-5.7M4 17v-5h5',
                         'text': 'Освежим фасады и фурнитуру существующей кухни — дешевле, чем новая.',
                         'title': 'Обновление мебели'}],
              'title': 'Услуги',
              'kicker': 'Что мы делаем',
              'subtitle': 'Продумываем каждую деталь и сопровождаем проект от замера до установки.',
              'watermark': 'Услуги'},
 'process': {'bg': 'https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/bg/process.jpg',
             'items': [{'n': '01', 'text': 'Вы звоните или пишете нам. Обсуждаем задачу, пожелания и сроки.', 'title': 'Обращение'},
                       {'n': '02', 'text': 'Приезжаем на замер, уточняем размеры и вместе продумываем планировку.', 'title': 'Замер'},
                       {'n': '03', 'text': 'Готовим 3D-проект, подбираем материалы, фасады и фурнитуру.', 'title': 'Проект'},
                       {'n': '04', 'text': 'Согласовываем комплектацию, стоимость и сроки, затем заключаем договор.', 'title': 'Договор'},
                       {'n': '05', 'text': 'Изготавливаем мебель на собственном производстве.', 'title': 'Производство'},
                       {'n': '06', 'text': 'Доставляем мебель, собираем и устанавливаем её. Передаём готовый проект с гарантией.', 'title': 'Доставка и монтаж'}],
             'title': 'Путь от идеи до готовой мебели',
             'kicker': 'Как мы работаем'},
 'guarantees': {'bg': 'https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/bg/guarantees.jpg',
                'items': [{'icon': 'M12 3l7 3v6c0 4.4-3 7.6-7 9-4-1.4-7-4.6-7-9V6l7-3zM9 12l2 2 4-4',
                           'text': 'Отвечаем за свою работу и сопровождаем после установки.',
                           'title': 'Гарантия качества'},
                          {'icon': 'M4 20h16M6 20V8l6-4 6 4v12M9 11h6M9 15h6M10 11v8M14 11v8',
                           'text': 'Без навязывания лишнего и скрытых доплат.',
                           'title': 'Честный расчёт'},
                          {'icon': 'M3 21V9l9-5 9 5v12M3 21h18M9 21v-6h6v6M12 9v2',
                           'text': 'Без посредников — контролируем качество на каждом этапе.',
                           'title': 'Собственное производство'},
                          {'icon': 'M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8zM4 21c0-4 3.6-6 8-6s8 2 8 6',
                           'text': 'Вы всегда на связи со специалистом — от замера до монтажа.',
                           'title': 'Личное сопровождение'}],
                'title': 'Гарантии и преимущества',
                'kicker': 'Почему мы'},
 'cities': {'bg': 'https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/bg/cities.jpg',
            'items': [{'name': 'Ростов-на-Дону', 'text': 'Выезд на замер, проектирование, производство и монтаж мебели под ключ.'},
                      {'name': 'Батайск', 'text': 'Кухни и корпусная мебель с бесплатным замером и 3D-проектом.'},
                      {'name': 'Азов', 'text': 'Индивидуальные проекты, доставка, сборка и установка с гарантией.'}],
            'title': 'Три города — один стандарт качества',
            'kicker': 'Где работаем',
            'subtitle': 'Работаем в Ростове-на-Дону, Батайске и Азове. Замер и проект — бесплатно.'},
 'cta': {'bg': 'https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/bg/reviews.jpg',
         'text': 'Обсудим вашу задачу, предварительно рассчитаем стоимость и договоримся о замере.',
         'title': 'Готовы обсудить вашу мебель?',
         'button': 'Позвонить и обсудить проект',
         'phone_raw': '+79508465397'},
 'contacts': {'bg': 'https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/works/w12.jpg',
              'title': 'Создадим мебель, о которой вы мечтали',
              'kicker': 'Контакты',
              'regions': 'Ростов-на-Дону, Батайск, Азов',
              'subtitle': 'Свяжитесь с нами удобным способом — обсудим проект и ответим на ваши вопросы.',
              'call_label': 'Свяжитесь с нами удобным способом',
              'call_number': '+7 (950) 846-53-97',
              'call_hint': 'Консультация и замер — бесплатно.\nПозвоните или напишите в удобный мессенджер.',
              'lines': [{'label': 'Регион работы',
                         'value': 'Ростов-на-Дону, Батайск, Азов',
                         'href': '',
                         'icon': 'M12 21s-7-5.6-7-11a7 7 0 1 1 14 0c0 5.4-7 11-7 11z'
                                 'M12 12.5a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5z'},
                        {'label': 'Сайт в VK',
                         'value': 'mebel.ostrovsky',
                         'href': 'https://vk.ru/mebel.ostrovsky',
                         'icon': 'M14 19c-6 0-9.5-4.5-9.7-12h3c.1 5 2.5 8 4.3 8.8V7h3v5c1.8-.2 3.6-2.6 4.2-5h3c-.6 3.4-2.8 5.8-4.6 6.6 '
                                 '1.8.9 4.6 3.6 5.4 8.4h-3.4c-.6-2.5-2.4-4.4-4.3-4.9V19H14z'},
                        {'label': 'MAX',
                         'value': 'по номеру +7 (950) 846-53-97',
                         'href': 'https://max.ru/u/f9LHodD0cOLkOe-0ry1E-iPN0dQsDrEfuWMpHG9UhcGpqwtMAgC0KlOlVmM',
                         'icon': '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 3.6-6 8-6s8 2 8 6"/>'
                                 '6.4c.4-.3-.1-.5-.6-.2L6.7 13.4l-4.6-1.4c-1-.3-1-1 .2-1.5l18-6.9c.8-.3 1.6.2 1.6 1z'},
                        {'label': 'Сообщения VK',
                         'value': 'личные сообщения сообщества',
                         'href': 'https://vk.ru/mebel.ostrovsky',
                         'icon': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 3"/>'}],
              'buttons': [{'label': 'Позвонить',
                           'href': 'tel:+79508465397',
                           'cls': 'c-call',
                           'external': False,
                           'icon': 'M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 '
                                   '0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 2 .7 2.9a2 2 0 0 1-.4 2.1L8.1 10a16 16 0 0 0 6 6l1.3-1.3a2 2 '
                                   '0 0 1 2.1-.4c.9.3 1.9.6 2.9.7a2 2 0 0 1 1.6 2z'},
                          {'label': 'Написать в MAX',
                           'href': 'https://max.ru/u/f9LHodD0cOLkOe-0ry1E-iPN0dQsDrEfuWMpHG9UhcGpqwtMAgC0KlOlVmM',
                           'cls': 'c-max',
                           'external': True,
                           'icon': 'M12 3a9 9 0 1 0 8.5 6h-3.2a6 6 0 1 1-1.7-2.1L13 9.5h8V2l-2.2 2.2A8.9 8.9 0 0 0 12 3z'}]},
 'footer': {'line': 'Кухни и корпусная мебель на заказ · Ростов-на-Дону · Батайск · Азов',
            'copyright': 'Кухни Островский. Все права защищены.',
            'socials': [{'label': 'Позвонить',
                         'href': 'tel:+79508465397',
                         'icon': 'M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 '
                                 '0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 2 .7 2.9a2 2 0 0 1-.4 2.1L8.1 10a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 '
                                 '1 2.1-.4c.9.3 1.9.6 2.9.7a2 2 0 0 1 1.6 2z'},
                        {'label': 'ВКонтакте',
                         'href': 'https://vk.ru/mebel.ostrovsky',
                         'icon': 'M14 19c-6 0-9.5-4.5-9.7-12h3c.1 5 2.5 8 4.3 8.8V7h3v5c1.8-.2 3.6-2.6 4.2-5h3c-.6 3.4-2.8 5.8-4.6 6.6 '
                                 '1.8.9 4.6 3.6 5.4 8.4h-3.4c-.6-2.5-2.4-4.4-4.3-4.9V19H14z'},
                        {'label': 'MAX', 'href': 'https://max.ru/u/f9LHodD0cOLkOe-0ry1E-iPN0dQsDrEfuWMpHG9UhcGpqwtMAgC0KlOlVmM', 'icon': 'M12 3a9 9 0 1 0 8.5 6h-3.2a6 6 0 1 1-1.7-2.1L13 9.5h8V2l-2.2 2.2A8.9 8.9 0 0 0 12 3z'}]},
 'cookie': {'text': 'Мы используем файлы cookie для корректной работы сайта и улучшения сервиса.',
            'link_label': 'Политика конфиденциальности',
            'link_href': '/privacy',
            'button': 'Принять'},
 'page404': {'title': 'Такой страницы нет',
             'text': 'Возможно, ссылка устарела или адрес введён с ошибкой. Вернитесь на главную — там вас ждут наши работы, отзывы и '
                     'контакты.',
              'button': 'На главную'},
  'local_seo': {'enabled': True, 'cities': [
      {'slug':'rostov-na-donu','name':'Ростов-на-Дону','title':'Кухни на заказ в Ростове-на-Дону — Кухни Островский','description':'Кухни и корпусная мебель на заказ в Ростове-на-Дону по индивидуальным размерам.','keywords':'кухни на заказ Ростов-на-Дону, кухни Ростов, мебель на заказ Ростов'},
      {'slug':'bataysk','name':'Батайск','title':'Кухни на заказ в Батайске — Кухни Островский','description':'Кухни на заказ в Батайске по индивидуальным размерам: проект, материалы, изготовление и монтаж.','keywords':'кухни на заказ Батайск, кухни Батайск, мебель на заказ Батайск'},
      {'slug':'azov','name':'Азов','title':'Кухни на заказ в Азове — Кухни Островский','description':'Кухни на заказ в Азове по индивидуальным размерам: проектирование, изготовление и монтаж.','keywords':'кухни на заказ Азов, кухни Азов, мебель на заказ Азов'}]},
}

PAGE = ("<!DOCTYPE html>\n<html lang=\"ru\" class=\"js\" data-build=\"2026-11-17-r8\">\n<head>\n<meta charset=\"UTF-8\">\n<script>/* шим: если браузер не умеет IntersectionObserver, показываем блоки сразу (без «мёртвых» скрытых секций) */\nwindow.IntersectionObserver=window.IntersectionObserver||function(cb){return{observe:function(el){try{cb([{isIntersecting:true,target:el}],this);}catch(e){}},unobserve:function(){},disconnect:function(){}};};\n</script>\n<!-- Кухни Островский · сборка 2026-10-07-v10: анимации, аватарка и favicon из Supabase, защита сохранения (rev), история версий -->\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">\n<title>{{seo.title}}</title>\n<meta name=\"description\" content=\"{{seo.description}}\">\n{{#if seo.keywords}}<meta name=\"keywords\" content=\"{{seo.keywords}}\">{{/if}}\n<meta name=\"robots\" content=\"{{seo.robots_meta}}\">\n<meta name=\"geo.region\" content=\"{{seo.geo_region}}\">\n<meta name=\"geo.placename\" content=\"{{seo.geo_placename}}\">\n<meta name=\"geo.position\" content=\"{{seo.geo_lat}};{{seo.geo_lon}}\">\n<meta name=\"ICBM\" content=\"{{seo.geo_lat}}, {{seo.geo_lon}}\">\n<meta name=\"theme-color\" content=\"{{design.bg}}\">\n<meta name=\"msapplication-TileColor\" content=\"{{design.bg}}\">\n{{#if seo.canonical}}<link rel=\"canonical\" href=\"{{seo.canonical}}\">\n<link rel=\"alternate\" hreflang=\"ru\" href=\"{{seo.canonical}}\">\n<link rel=\"alternate\" hreflang=\"x-default\" href=\"{{seo.canonical}}\">{{/if}}\n{{#if seo.yandex_verification}}<meta name=\"yandex-verification\" content=\"{{seo.yandex_verification}}\">{{/if}}\n{{#if seo.google_verification}}<meta name=\"google-site-verification\" content=\"{{seo.google_verification}}\">{{/if}}\n<link rel=\"shortcut icon\" type=\"image/jpeg\" href=\"https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/logo/logo-256.jpg\">\n<link rel=\"icon\" type=\"image/jpeg\" sizes=\"256x256\" href=\"https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/logo/logo-256.jpg\">\n\n\n\n\n<link rel=\"apple-touch-icon\" sizes=\"256x256\" href=\"https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/logo/logo-256.jpg\">\n\n<meta name=\"msapplication-TileImage\" content=\"https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/logo/logo-256.jpg\">\n<link rel=\"manifest\" href=\"/manifest.webmanifest\">\n<meta property=\"og:type\" content=\"website\">\n<meta property=\"og:locale\" content=\"ru_RU\">\n<meta property=\"og:site_name\" content=\"{{brand.name}}\">\n<meta property=\"og:title\" content=\"{{seo.og_title}}\">\n<meta property=\"og:description\" content=\"{{seo.og_description}}\">\n<meta property=\"og:image\" content=\"{{seo.og_image}}\">\n{{#if seo.canonical}}<meta property=\"og:url\" content=\"{{seo.canonical}}\">{{/if}}\n<meta property=\"og:image:alt\" content=\"{{seo.og_title}}\">\n<meta name=\"twitter:card\" content=\"summary_large_image\">\n<meta name=\"twitter:title\" content=\"{{seo.og_title}}\">\n<meta name=\"twitter:description\" content=\"{{seo.og_description}}\">\n<meta name=\"twitter:image\" content=\"{{seo.og_image}}\">\n<script type=\"application/ld+json\">\n[\n{\n  \"@context\": \"https://schema.org\",\n  \"@type\": [\"LocalBusiness\", \"HomeAndConstructionBusiness\"],\n  \"@id\": \"{{seo.canonical|json}}#business\",\n  \"name\": \"{{brand.name|json}}\",\n  \"alternateName\": \"{{seo.og_title|json}}\",\n  \"url\": \"{{seo.canonical|json}}\",\n  \"logo\": \"{{brand.logo_url|json}}\",\n  \"image\": \"{{seo.og_image|json}}\",\n  \"description\": \"{{seo.description|json}}\",\n  \"telephone\": \"{{brand.phone_raw|json}}\",\n  \"founder\": {\"@type\": \"Person\", \"name\": \"Роман Островский\"},\n  \"areaServed\": [{{#each cities.items}}{\"@type\": \"City\", \"name\": \"{{this.name|json}}\"}{{#unless @last}},{{/unless}}{{/each}}],\n  \"sameAs\": [\"{{brand.vk|json}}\"{{#if brand.max}}, \"{{brand.max|json}}\"{{/if}}],\n  \"contactPoint\": {\"@type\": \"ContactPoint\", \"telephone\": \"{{brand.phone_raw|json}}\", \"contactType\": \"customer service\", \"availableLanguage\": \"Russian\"}\n},\n{\n  \"@context\": \"https://schema.org\",\n  \"@type\": \"Service\",\n  \"@id\": \"{{seo.canonical|json}}#kitchens-service\",\n  \"name\": \"Изготовление кухонь и корпусной мебели на заказ под ключ\",\n  \"serviceType\": \"Проектирование, изготовление и установка кухонь и корпусной мебели на заказ\",\n  \"provider\": {\"@id\": \"{{seo.canonical|json}}#business\"},\n  \"areaServed\": [\n    {\"@type\": \"City\", \"name\": \"Ростов-на-Дону\"},\n    {\"@type\": \"City\", \"name\": \"Батайск\"},\n    {\"@type\": \"City\", \"name\": \"Азов\"}\n  ],\n  \"description\": \"Изготовление кухонь и корпусной мебели на заказ под ключ в Ростове-на-Дону, Батайске и Азове. Руководитель мастерской — Роман Островский.\"\n},\n{\n  \"@context\": \"https://schema.org\",\n  \"@type\": \"Organization\",\n  \"@id\": \"{{seo.canonical|json}}#org\",\n  \"name\": \"{{brand.name|json}}\",\n  \"url\": \"{{seo.canonical|json}}\",\n  \"logo\": \"{{brand.logo_url|json}}\",\n  \"sameAs\": [\"{{brand.vk|json}}\"],\n  \"contactPoint\": {\"@type\": \"ContactPoint\", \"telephone\": \"{{brand.phone_raw|json}}\", \"contactType\": \"customer service\", \"availableLanguage\": \"Russian\"}\n},\n{\n  \"@context\": \"https://schema.org\",\n  \"@type\": \"ContactPage\",\n  \"@id\": \"{{seo.canonical|json}}#contacts\",\n  \"url\": \"{{seo.canonical|json}}#contacts\",\n  \"name\": \"Контакты — {{brand.name|json}}\",\n  \"inLanguage\": \"ru-RU\",\n  \"mainEntity\": {\"@id\": \"{{seo.canonical|json}}#business\"}\n},\n{\n  \"@context\": \"https://schema.org\",\n  \"@type\": \"BreadcrumbList\",\n  \"itemListElement\": [\n    {\"@type\": \"ListItem\", \"position\": 1, \"name\": \"Главная\", \"item\": \"{{domain|json}}/\"}{{#if local_seo_current}},\n    {\"@type\": \"ListItem\", \"position\": 2, \"name\": \"{{local_seo_current.name|json}}\", \"item\": \"{{seo.canonical|json}}\"}{{/if}}\n  ]\n},\n{\n  \"@context\": \"https://schema.org\",\n  \"@type\": \"WebSite\",\n  \"@id\": \"{{seo.canonical|json}}#website\",\n  \"url\": \"{{seo.canonical|json}}\",\n  \"name\": \"{{brand.name|json}}\",\n  \"inLanguage\": \"ru-RU\",\n  \"potentialAction\": {\n    \"@type\": \"SearchAction\",\n    \"target\": {\"@type\": \"EntryPoint\", \"urlTemplate\": \"{{seo.canonical|json}}?q={search_term_string}\"},\n    \"query-input\": \"required name=search_term_string\"\n  }\n}\n]\n</script>\n{{#if img_origin}}<link rel=\"preconnect\" href=\"{{img_origin}}\" crossorigin>\n<link rel=\"dns-prefetch\" href=\"{{img_origin}}\">{{/if}}\n<link rel=\"preconnect\" href=\"https://fonts.googleapis.com\">\n<link rel=\"preconnect\" href=\"https://fonts.gstatic.com\" crossorigin>\n<link href=\"{{design.fonts_url}}\" rel=\"stylesheet\">\n{{#if hero.bg}}<link rel=\"preload\" as=\"image\" fetchpriority=\"high\" href=\"{{{hero.bg}}}\">{{else}}<link rel=\"preload\" as=\"image\" fetchpriority=\"high\" href=\"https://sun9-49.vkuserphoto.ru/s/v1/ig2/54RqB_cEOPzF_Xj9-FdI8pIegVBTKXk1KqQ7UYCmZ6CO7lzkigXLPoiQurkUnKJRXvN60EnbppdZ61nbnwiuVh6I.jpg?quality=95&amp;as=1448x1086&amp;from=bu&amp;u=3cGCCyzcPcdydR6nNijaiupMvTquIwYh9wVg-sQITaM&amp;cs=1448x0\">{{/if}}\n<style>\n:root{\n  --bg:#101013;\n  --gold:#b8b2a9;\n  --gold-soft:#e8e3da;\n  --gold-deep:#8f8a82;\n  --text:#f6f4f0;\n  --muted:#a8a29a;\n  --line:rgba(160,155,148,.14);\n  --line-strong:rgba(160,155,148,.38);\n  --r-lg:24px;--r-md:16px;--r-sm:12px;\n  --shadow-lg:0 34px 80px rgba(0,0,0,.5);\n  --shadow-md:0 18px 46px rgba(0,0,0,.36);\n  --shadow-gold:0 16px 42px rgba(160,155,148,.26);\n  --serif:'Manrope',system-ui,sans-serif;\n  --sans:'Manrope',system-ui,sans-serif;\n}\n*{margin:0;padding:0;box-sizing:border-box}\nhtml{scroll-behavior:smooth;overflow-x:hidden}\nhtml,body{touch-action:pan-y pinch-zoom;-webkit-overflow-scrolling:touch}body{overscroll-behavior-y:auto}\nsection{scroll-margin-top:92px}\nbody{font-family:var(--sans);color:var(--text);line-height:1.72;-webkit-font-smoothing:antialiased;overflow-x:hidden;position:relative;min-height:100vh}\nbody::before{content:\"\";position:fixed;inset:0;z-index:-2;background:\nradial-gradient(1200px 700px at 85% -10%,rgba(160,155,148,.16),transparent 60%),\nradial-gradient(1000px 640px at -10% 30%,rgba(160,155,148,.09),transparent 55%),\nradial-gradient(1400px 900px at 50% 120%,rgba(163,124,63,.14),transparent 60%),\nlinear-gradient(180deg,#12100b,#0c0a07 45%,#100d09)}\nbody::after{content:\"\";position:fixed;inset:0;z-index:-1;pointer-events:none;background:\nlinear-gradient(115deg,transparent 30%,rgba(160,155,148,.028) 50%,transparent 70%),\nradial-gradient(900px 600px at 50% 0%,rgba(0,0,0,0),rgba(0,0,0,.28))}\n.orb{position:fixed;border-radius:50%;pointer-events:none;z-index:-1;will-change:transform}\n.orb-1{width:560px;height:560px;left:-180px;top:10%;background:radial-gradient(circle,rgba(160,155,148,.13),transparent 65%);animation:orbFloat 18s ease-in-out infinite alternate}\n.orb-2{width:480px;height:480px;right:-160px;top:40%;background:radial-gradient(circle,rgba(163,124,63,.12),transparent 65%);animation:orbFloat 24s ease-in-out infinite alternate-reverse}\n.orb-3{width:640px;height:640px;left:28%;bottom:-240px;background:radial-gradient(circle,rgba(160,155,148,.08),transparent 65%);animation:orbFloat 30s ease-in-out infinite alternate}\n@keyframes orbFloat{from{transform:translateY(-36px)}to{transform:translateY(44px)}}\n.grain{position:fixed;inset:0;z-index:2147480000;pointer-events:none;opacity:.03;background-image:url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='140' height='140'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='2' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)' opacity='0.6'/%3E%3C/svg%3E\")}\n::selection{background:rgba(160,155,148,.32);color:#fff}\nh1,h2,h3{font-family:var(--serif);overflow-wrap:break-word;word-break:break-word;letter-spacing:.3px}\nimg{max-width:100%;display:block}\na{text-decoration:none;color:inherit}\nul{list-style:none}\nbutton{font-family:inherit;cursor:pointer}\n.wrap{width:100%;max-width:1180px;margin:0 auto;padding:0 20px}\n.progress{position:fixed;top:0;left:0;height:3px;z-index:300;background:linear-gradient(90deg,var(--gold-deep),var(--gold-soft),var(--gold));width:0%;box-shadow:0 0 14px rgba(160,155,148,.7);will-change:width}\n#cursorGlow{position:fixed;left:0;top:0;width:340px;height:340px;border-radius:50%;pointer-events:none;z-index:55;background:radial-gradient(circle,rgba(160,155,148,.09),transparent 66%);mix-blend-mode:screen;will-change:transform;display:none}\n@media(hover:hover) and (pointer:fine){#cursorGlow{display:block}}\nheader{position:fixed;top:0;left:0;right:0;z-index:200;background:rgba(14,12,9,.55);backdrop-filter:blur(18px) saturate(150%);-webkit-backdrop-filter:blur(18px) saturate(150%);transition:background .45s,box-shadow .45s}\nheader.solid{background:rgba(14,12,9,.92);box-shadow:0 12px 44px rgba(0,0,0,.45),inset 0 -1px 0 var(--line)}\n.nav{display:flex;align-items:center;justify-content:space-between;height:78px;gap:12px}\n.logo{display:flex;align-items:center;gap:13px;min-width:0;max-width:100%;cursor:pointer;transition:opacity .3s}\n.logo:hover{opacity:.86}\n.brand-ava-w{position:relative;flex-shrink:0;display:inline-flex}\n.brand-ava-w::before{content:\"\";position:absolute;inset:-5px;border-radius:50%;border:1px solid rgba(160,155,148,.5);opacity:.7;animation:ringPulse 3.6s ease-in-out infinite}\n@keyframes ringPulse{0%,100%{transform:scale(.94);opacity:.35}50%{transform:scale(1.08);opacity:.75}}\n.brand-ava{width:46px;height:46px;border-radius:50%;object-fit:cover;border:1.5px solid rgba(160,155,148,.65);box-shadow:0 0 0 5px rgba(160,155,148,.1),0 0 24px rgba(160,155,148,.4);position:relative;z-index:1}\n.logo .brand-txt{display:flex;flex-direction:column;min-width:0;line-height:1.15}\n.logo .brand-txt .name{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-family:var(--serif);font-size:26px;font-weight:600;color:#fff;line-height:1.05;background:linear-gradient(120deg,#fff,var(--gold-soft));-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;letter-spacing:.3px}\n.logo .brand-txt .sub{color:var(--gold-soft);font-size:11px;font-weight:600;letter-spacing:2px;text-transform:uppercase;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:62vw;margin-top:3px;opacity:.85}\n.menu{position:fixed;top:0;height:78px;right:max(20px,calc((100vw - 1220px)/2));display:flex;gap:24px;align-items:center;z-index:201}\n.menu a{position:relative;color:rgba(255,255,255,.8);font-size:13px;font-weight:600;letter-spacing:.5px;transition:.3s;padding:6px 0;white-space:nowrap}\n.menu a::after{content:\"\";position:absolute;left:0;bottom:0;width:100%;height:1.5px;background:linear-gradient(90deg,var(--gold-soft),var(--gold));transform:scaleX(0);transform-origin:left;transition:transform .4s cubic-bezier(.22,.61,.36,1);border-radius:2px}\n.menu a:hover{color:#fff}\n.menu a:hover::after{transform:scaleX(1)}\n.menu a.active{color:var(--gold-soft)}\n.menu a.active::after{transform:scaleX(1)}\n.sheet-handle{display:none}\n.menu-call{display:none}\n.burger{display:none;background:none;border:none;cursor:pointer;width:44px;height:44px;position:relative;z-index:210;flex-shrink:0}\n.burger span{position:absolute;left:7px;right:7px;height:2px;background:#fff;transition:.3s;border-radius:2px}\n.burger span:nth-child(1){top:13px}\n.burger span:nth-child(2){top:21px}\n.burger span:nth-child(3){top:29px}\n.burger.open span:nth-child(1){top:21px;transform:rotate(45deg)}\n.burger.open span:nth-child(2){opacity:0}\n.burger.open span:nth-child(3){top:21px;transform:rotate(-45deg)}\n.scrim{position:fixed;inset:0;background:rgba(0,0,0,.5);opacity:0;visibility:hidden;transition:.35s;z-index:195;backdrop-filter:blur(3px)}\n.scrim.show{opacity:1;visibility:visible}\n[data-watermark]{position:relative}\n[data-watermark]::before{content:attr(data-watermark);position:absolute;top:4%;right:2%;font-family:var(--serif);font-size:clamp(110px,16vw,230px);line-height:1;font-weight:600;color:transparent;-webkit-text-stroke:1px rgba(160,155,148,.07);white-space:nowrap;pointer-events:none;user-select:none;z-index:0}\n[data-watermark] .wrap{position:relative;z-index:1}\n.panel{position:relative;min-height:100vh;display:flex;align-items:center;padding:150px 0;overflow:hidden}\n.panel .bg{position:absolute;inset:-14% 0;z-index:0;background-size:cover;background-position:center;will-change:transform;transform:translateZ(0)}\n.panel .bg::after{content:\"\";position:absolute;inset:0;background:linear-gradient(to right,rgba(10,8,6,.94) 22%,rgba(10,8,6,.6) 58%,rgba(10,8,6,.75))}\n.panel--hero .bg::before{content:\"\";position:absolute;inset:0;background:linear-gradient(90deg,rgba(10,8,6,.12),transparent 45%,rgba(10,8,6,.2));pointer-events:none}\n@keyframes kenburns{from{transform:scale(1)}to{transform:scale(1.1)}}\n.panel--hero .bg::after{z-index:1}\n.panel .content{position:relative;z-index:2;width:100%;will-change:transform;transform:translateZ(0)}\n.panel--center .content{text-align:center}\n.panel--center .bg::after{background:linear-gradient(180deg,rgba(10,8,6,.86),rgba(10,8,6,.62))}\n.panel--dark .bg::after{background:linear-gradient(180deg,rgba(10,8,6,.9),rgba(10,8,6,.7))}\n.panel + .panel{margin-top:16px}\n.eyebrow{display:inline-flex;align-items:center;gap:12px;color:var(--gold-soft);letter-spacing:5px;text-transform:uppercase;font-size:12px;font-weight:600;margin-bottom:20px}\n.eyebrow::before{content:\"\";width:42px;height:1px;background:linear-gradient(90deg,transparent,var(--gold))}\n.eyebrow::after{content:\"\";width:42px;height:1px;background:linear-gradient(90deg,var(--gold),transparent)}\nh1{font-size:clamp(34px,6vw,76px);font-weight:500;line-height:1.08;color:#fff;letter-spacing:.4px;text-shadow:0 5px 30px rgba(0,0,0,.5);overflow-wrap:break-word;word-break:break-word;max-width:100%}\nh1 em{font-style:italic}\n.sub{color:rgba(245,239,227,.9);font-size:clamp(16px,1.8vw,19.5px);font-weight:300;margin:24px 0 34px;max-width:580px;text-shadow:0 2px 16px rgba(0,0,0,.55);letter-spacing:.3px}\n.btn-row{display:flex;gap:16px;flex-wrap:wrap}\n.btn{position:relative;overflow:hidden;display:inline-flex;align-items:center;justify-content:center;gap:10px;min-height:48px;padding:15px 30px;font-size:13px;font-weight:700;letter-spacing:1.3px;text-transform:uppercase;transition:transform .4s cubic-bezier(.22,.61,.36,1),box-shadow .4s,filter .4s,background .4s,color .4s;cursor:pointer;border-radius:13px;border:none}\n.btn-solid{background:linear-gradient(135deg,#e6ca91,var(--gold) 58%,var(--gold-deep));color:#17120b;box-shadow:0 8px 22px -15px rgba(160,155,148,.55);animation:none}\n@keyframes btnGlow{0%,100%{box-shadow:0 16px 42px rgba(160,155,148,.26)}50%{box-shadow:0 24px 62px rgba(160,155,148,.5)}}\n.btn-solid:hover{transform:translateY(-2px);box-shadow:0 12px 28px -17px rgba(160,155,148,.65);filter:brightness(1.035)}\n.btn-line{border:1px solid rgba(255,255,255,.4);color:#fff;background:rgba(255,255,255,.04)}\n.btn-line:hover{background:rgba(255,255,255,.075);color:#fff;transform:translateY(-2px);box-shadow:0 12px 28px -20px rgba(0,0,0,.5)}\n.btn::after{content:\"\";position:absolute;top:0;left:-130%;width:55%;height:100%;background:linear-gradient(120deg,transparent,rgba(255,255,255,.4),transparent);transform:skewX(-20deg);transition:left .7s ease}\n.btn:hover::after{left:145%}\n.shimmer{background:linear-gradient(90deg,var(--gold-soft),#fff 35%,var(--gold-soft) 70%);background-size:220% auto;-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;animation:shimmerMove 3.4s linear infinite}\n@keyframes shimmerMove{0%{background-position:0% center}100%{background-position:-220% center}}\nh1 em.shimmer{-webkit-text-fill-color:transparent}\n.cta h2.shimmer{-webkit-text-fill-color:transparent}\n.scroll-cue{position:absolute;bottom:26px;left:50%;transform:translateX(-50%);z-index:5;color:rgba(255,255,255,.75);font-size:11px;letter-spacing:4px;text-transform:uppercase;text-align:center;animation:fadeInUp 1s ease .8s both}\n.scroll-cue .line{width:1px;height:46px;background:linear-gradient(180deg,var(--gold-soft),transparent);margin:10px auto 0;animation:drip 2.4s infinite}\n@keyframes drip{0%{transform:scaleY(0);transform-origin:top}50%{transform:scaleY(1);transform-origin:top}51%{transform-origin:bottom}100%{transform:scaleY(0);transform-origin:bottom}}\n@keyframes fadeInUp{from{opacity:0;transform:translate(-50%,10px)}to{opacity:1;transform:translate(-50%,0)}}\n.sec-head{max-width:740px;margin:0 auto 52px;text-align:center}\n.sec-head .kicker{color:var(--gold-soft);letter-spacing:5px;text-transform:uppercase;font-size:11px;font-weight:600}\n.sec-head h2{position:relative;font-size:clamp(30px,4.4vw,48px);font-weight:500;margin:16px 0 14px;line-height:1.14;color:#faf3e6;text-shadow:0 4px 22px rgba(0,0,0,.45),0 0 40px rgba(160,155,148,.14);letter-spacing:.3px}\n.sec-head h2::before,.sec-head h2::after{content:\"\";position:absolute;top:50%;width:56px;height:1px;background:linear-gradient(90deg,transparent,var(--gold));transform:translateY(-50%);opacity:.7}\n.sec-head h2::before{right:calc(100% + 26px)}\n.sec-head h2::after{left:calc(100% + 26px)}\n.sec-head p{color:var(--muted);font-size:15.5px;max-width:620px;margin:0 auto;letter-spacing:.2px}\nh2.k{position:relative;font-size:clamp(32px,4.6vw,48px);color:#faf3e6;font-weight:500;margin:16px 0 14px;text-align:center;text-shadow:0 4px 22px rgba(0,0,0,.45),0 0 40px rgba(160,155,148,.14);letter-spacing:.3px}\n.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:24px;text-align:center}\n.stat{padding:32px 16px;border-radius:var(--r-md);background:rgba(255,255,255,.035);border:1px solid rgba(255,255,255,.07);transition:transform .45s,border-color .45s,box-shadow .45s}\n.stat:hover{transform:translateY(-6px);border-color:rgba(160,155,148,.3);box-shadow:0 22px 54px rgba(0,0,0,.42),0 0 34px rgba(160,155,148,.05)}\n.stat .num{font-family:var(--serif);font-size:58px;font-weight:500;line-height:1;background:linear-gradient(160deg,var(--gold-soft),var(--gold) 60%,var(--gold-deep));-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;filter:drop-shadow(0 5px 16px rgba(160,155,148,.35))}\n.stat .lbl{color:var(--muted);font-size:13.5px;margin-top:12px;letter-spacing:.3px}\n.about{display:grid;grid-template-columns:1fr 1.1fr;gap:64px;align-items:center}\n.about-card{background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.07);padding:48px 40px;text-align:center;border-radius:var(--r-lg);box-shadow:var(--shadow-md);position:relative;overflow:hidden}\n.about-card::before{content:\"\";position:absolute;top:0;left:20%;right:20%;height:1px;background:linear-gradient(90deg,transparent,var(--gold-soft),transparent);opacity:.6}\n.avatar{width:130px;height:130px;border-radius:50%;margin:0 auto 22px;overflow:hidden;border:1.5px solid rgba(160,155,148,.65);box-shadow:0 0 0 7px rgba(160,155,148,.12),0 16px 40px rgba(0,0,0,.5);position:relative}\n.avatar img{width:100%;height:100%;object-fit:cover}\n.avatar::after{content:\"\";position:absolute;inset:0;border-radius:50%;box-shadow:inset 0 0 0 3px rgba(160,155,148,.4)}\n.about-card h3{font-size:29px;color:#fff;letter-spacing:.3px}\n.about-card .role{color:var(--gold-soft);font-size:13px;margin-top:5px;letter-spacing:.7px}\n.about-card .sep{width:52px;height:1px;background:linear-gradient(90deg,transparent,var(--gold),transparent);margin:22px auto}\n.about-card p{color:var(--muted);font-size:14.5px;line-height:1.76}\n.about-body .kicker{color:var(--gold-soft);letter-spacing:5px;text-transform:uppercase;font-size:11px;font-weight:600}\n.about-body h2{font-size:clamp(30px,3.6vw,44px);font-weight:500;margin:16px 0 22px;line-height:1.14;color:#faf3e6;text-shadow:0 4px 22px rgba(0,0,0,.45);letter-spacing:.3px}\n.about-body p{color:var(--muted);font-size:15.5px;margin-bottom:26px;letter-spacing:.2px}\n.features{display:grid;grid-template-columns:1fr 1fr;gap:14px}\n.features li{position:relative;padding-left:36px;color:var(--text);font-size:14.5px;overflow-wrap:break-word;transition:transform .3s;letter-spacing:.2px}\n.features li:hover{transform:translateX(5px)}\n.features li::before{content:\"\";position:absolute;left:0;top:4px;width:18px;height:18px;border:1.5px solid rgba(160,155,148,.6);border-radius:50%;background:rgba(160,155,148,.08)}\n.features li::after{content:\"✓\";position:absolute;left:4px;top:4px;font-size:11px;color:var(--gold-soft);font-weight:800}\n.consult .phone{display:inline-block;font-family:var(--sans);font-weight:800;font-size:clamp(30px,4.4vw,52px);letter-spacing:1px;margin-top:12px;white-space:nowrap;background:linear-gradient(120deg,var(--gold-soft),var(--gold));-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;filter:drop-shadow(0 7px 22px rgba(160,155,148,.35))}\n.consult p{color:var(--muted);font-size:15.5px;margin:30px auto 0;max-width:630px;line-height:1.82;overflow-wrap:break-word;letter-spacing:.2px}\n.carousel{position:relative;max-width:1120px;margin:0 auto}\n.car-track{display:flex;gap:20px;overflow-x:auto;scroll-snap-type:x mandatory;-webkit-overflow-scrolling:touch;overscroll-behavior-x:contain;touch-action:pan-x pan-y;padding:12px 8px 24px;scrollbar-width:none}\n.car-track::-webkit-scrollbar{display:none}\n.car-nav{position:absolute;top:38%;transform:translateY(-50%);width:48px;height:48px;border-radius:50%;background:rgba(14,12,9,.68);border:1px solid rgba(160,155,148,.35);color:var(--gold-soft);font-size:21px;cursor:pointer;display:flex;align-items:center;justify-content:center;transition:transform .4s,border-color .4s,background .4s;z-index:5;box-shadow:var(--shadow-md)}\n.car-nav:hover{background:linear-gradient(135deg,var(--gold-soft),var(--gold));color:#17120b;transform:translateY(-50%) scale(1.08)}\n.car-prev{left:-16px}.car-next{right:-16px}\n.car-dots{display:flex;justify-content:center;gap:10px;margin-top:12px;flex-wrap:wrap}\n.car-dot{width:8px;height:8px;min-width:8px;border-radius:99px;background:rgba(255,255,255,.2);cursor:pointer;transition:width .35s,background .35s,transform .35s;border:none;padding:0}\n.car-dot:hover{background:rgba(160,155,148,.55)}\n.car-dot.active{width:26px;background:linear-gradient(135deg,var(--gold-soft),var(--gold));box-shadow:0 0 12px rgba(160,155,148,.6)}\n.swipe-hint{display:flex;align-items:center;justify-content:center;gap:8px;color:var(--muted);font-size:12px;letter-spacing:1.5px;text-transform:uppercase;margin-top:10px;animation:hintPulse 1.8s ease-in-out infinite}\n.swipe-hint::after{content:\"→\";display:inline-block;animation:hintArrow 1.4s ease-in-out infinite}\n@keyframes hintArrow{0%,100%{transform:translateX(0);opacity:.5}50%{transform:translateX(7px);opacity:1}}\n@keyframes hintPulse{0%,100%{opacity:.55}50%{opacity:1}}\n.car-slide{flex:0 0 auto;width:min(78vw,440px);scroll-snap-align:center;border-radius:var(--r-lg);overflow:hidden;border:1px solid rgba(255,255,255,.08);background:rgba(14,12,9,.55);cursor:zoom-in;transition:transform .5s cubic-bezier(.22,.61,.36,1),box-shadow .5s,border-color .5s;box-shadow:var(--shadow-md);position:relative}\n.car-slide::before{content:\"\";position:absolute;inset:0;z-index:1;background:linear-gradient(100deg,rgba(255,255,255,.02),rgba(255,255,255,.07),rgba(255,255,255,.02));background-size:200% 100%;animation:shim 1.4s infinite}\n@keyframes shim{0%{background-position:120% 0}100%{background-position:-120% 0}}\n.car-slide:hover{transform:translateY(-8px);border-color:rgba(160,155,148,.3);box-shadow:var(--shadow-lg)}\n.car-slide img{width:100%;height:300px;object-fit:cover;display:block;position:relative;z-index:2}\n.car-slide:hover img{transform:scale(1.07)}\n.rev-track{align-items:flex-start}\n.rev-card{scroll-snap-align:center;background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.07);border-radius:var(--r-lg);padding:24px 26px;width:min(82vw,520px);flex:0 0 auto;display:flex;flex-direction:column;box-shadow:var(--shadow-md);position:relative;overflow:hidden;transition:transform .5s,box-shadow .5s,border-color .5s}\n.rev-card:hover{transform:translateY(-8px);border-color:rgba(160,155,148,.28);box-shadow:var(--shadow-lg)}\n.rev-card::before{content:\"\";position:absolute;top:0;left:0;right:0;height:1px;background:linear-gradient(90deg,transparent,var(--gold-soft),transparent);opacity:.75}\n.rev-head{display:flex;align-items:center;gap:14px;margin-bottom:14px;flex-wrap:wrap}\n.rev-ava{width:50px;height:50px;border-radius:50%;object-fit:cover;border:1.5px solid rgba(160,155,148,.6);box-shadow:0 0 0 4px rgba(160,155,148,.1),0 0 14px rgba(160,155,148,.32);flex-shrink:0}\n.rev-name{color:#fff;font-weight:700;font-size:14.5px}\n.rev-sub{color:var(--muted);font-size:11px;margin-top:2px}\n.rev-stars{color:var(--gold-soft);letter-spacing:3px;font-size:14px;margin-left:auto;white-space:nowrap;text-shadow:0 0 14px rgba(160,155,148,.45)}\n.rev-text{color:#ece2cd;font-size:13.5px;line-height:1.66;font-weight:300;text-align:left;overflow-wrap:break-word;word-break:break-word;letter-spacing:.1px}\n.rev-video{margin-top:14px;border-radius:var(--r-md);overflow:hidden;border:1px solid rgba(255,255,255,.08);box-shadow:var(--shadow-md)}\n.video-box{position:relative;width:100%;height:260px;background-size:cover;background-position:center;cursor:pointer;display:flex;align-items:center;justify-content:center;background-color:#0b0907}\n.video-box::after{content:\"\";position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,8,6,.12),rgba(10,8,6,.34));transition:.3s}\n.video-box:hover::after{background:linear-gradient(180deg,rgba(10,8,6,.02),rgba(10,8,6,.2))}\n.vb-play{position:relative;z-index:2;width:64px;height:64px;border-radius:50%;border:1px solid rgba(160,155,148,.7);background:rgba(14,12,9,.55);color:var(--gold-soft);display:flex;align-items:center;justify-content:center;cursor:pointer;transition:transform .35s,background .35s;box-shadow:0 0 0 8px rgba(160,155,148,.14),0 0 30px rgba(160,155,148,.4);animation:playPulse 2.4s ease-in-out infinite}\n@keyframes playPulse{0%,100%{box-shadow:0 0 0 8px rgba(160,155,148,.14),0 0 30px rgba(160,155,148,.4)}50%{box-shadow:0 0 0 14px rgba(160,155,148,.08),0 0 44px rgba(160,155,148,.6)}}\n.video-box:hover .vb-play{transform:scale(1.1);background:linear-gradient(135deg,var(--gold-soft),var(--gold));color:#17120b}\n.vb-play svg{width:22px;height:22px;fill:currentColor;margin-left:3px}\n.video-box iframe{position:absolute;inset:0;width:100%;height:100%;border:0}\n.svc-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:22px}\n.svc{position:relative;background:rgba(255,255,255,.035);border:1px solid rgba(255,255,255,.07);padding:38px 30px;transition:transform .5s cubic-bezier(.22,.61,.36,1),box-shadow .5s,border-color .5s;border-radius:var(--r-lg);overflow-wrap:break-word;overflow:hidden}\n.svc::before{content:\"\";position:absolute;top:0;left:22%;right:22%;height:1px;background:linear-gradient(90deg,transparent,var(--gold-soft),transparent);opacity:0;transition:.5s}\n.svc:hover{transform:translateY(-8px);background:rgba(255,255,255,.05);box-shadow:var(--shadow-lg);border-color:rgba(160,155,148,.26)}\n.svc:hover::before{opacity:.7}\n.svc svg{width:34px;height:34px;stroke:var(--gold-soft);fill:none;stroke-width:1.4;margin-bottom:20px;transition:transform .55s cubic-bezier(.22,.61,.36,1)}\n.svc:hover svg{transform:scale(1.12) rotate(-4deg)}\n.svc h3{font-size:23px;color:#fff;margin-bottom:9px;letter-spacing:.3px}\n.svc p{color:var(--muted);font-size:14px;line-height:1.7;letter-spacing:.1px}\n.steps{display:grid;grid-template-columns:repeat(3,1fr);gap:22px}\n.step{position:relative;padding:34px 26px;background:rgba(255,255,255,.03);border:1px solid rgba(255,255,255,.07);border-radius:var(--r-lg);transition:transform .45s cubic-bezier(.22,.61,.36,1),box-shadow .45s,border-color .45s;overflow-wrap:break-word;overflow:hidden}\n.step:hover{transform:translateY(-7px);border-color:rgba(160,155,148,.28);box-shadow:var(--shadow-md)}\n.step .n{font-family:var(--serif);font-size:54px;line-height:1;background:linear-gradient(160deg,var(--gold-soft),var(--gold-deep));-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;transition:transform .45s}\n.step:hover .n{transform:scale(1.1)}\n.step h3{font-size:22px;color:#fff;margin:14px 0 8px;letter-spacing:.3px}\n.step p{color:var(--muted);font-size:14px;line-height:1.7;letter-spacing:.1px}\n.guar-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:22px}\n.guar{position:relative;background:rgba(255,255,255,.035);border:1px solid rgba(255,255,255,.07);padding:38px 26px;text-align:center;transition:transform .45s,box-shadow .45s,border-color .45s;border-radius:var(--r-lg);overflow-wrap:break-word;overflow:hidden}\n.guar::before{content:\"\";position:absolute;top:0;left:25%;right:25%;height:1px;background:linear-gradient(90deg,transparent,var(--gold-soft),transparent);opacity:0;transition:.45s}\n.guar:hover{transform:translateY(-8px);box-shadow:var(--shadow-lg);border-color:rgba(160,155,148,.26)}\n.guar:hover::before{opacity:.7}\n.guar .ico{width:54px;height:54px;margin:0 auto 18px;border:1px solid rgba(160,155,148,.35);border-radius:50%;display:flex;align-items:center;justify-content:center;color:var(--gold-soft);background:radial-gradient(circle at 30% 30%,rgba(160,155,148,.16),rgba(160,155,148,.03));box-shadow:0 0 22px rgba(160,155,148,.16);transition:transform .45s}\n.guar:hover .ico{transform:scale(1.12) rotate(6deg)}\n.guar .ico svg{width:23px;height:23px;stroke:currentColor;fill:none;stroke-width:1.5}\n.guar h3{font-size:18px;color:#fff;margin-bottom:8px;letter-spacing:.2px}\n.guar p{color:var(--muted);font-size:13px;line-height:1.7;letter-spacing:.1px}\n.city-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:22px}\n.city{position:relative;padding:38px 28px;border-radius:var(--r-lg);background:rgba(255,255,255,.035);border:1px solid rgba(255,255,255,.07);text-align:center;transition:transform .45s,box-shadow .45s,border-color .45s;overflow:hidden}\n.city::before{content:\"\";position:absolute;top:0;left:25%;right:25%;height:1px;background:linear-gradient(90deg,transparent,var(--gold-soft),transparent);opacity:0;transition:.45s}\n.city:hover{transform:translateY(-7px);box-shadow:var(--shadow-lg);border-color:rgba(160,155,148,.26)}\n.city:hover::before{opacity:.7}\n.city .city-name{font-family:var(--serif);font-size:28px;color:#fff;font-weight:500;letter-spacing:.4px}\n.city .city-line{width:42px;height:1px;background:linear-gradient(90deg,transparent,var(--gold),transparent);margin:14px auto}\n.city p{color:var(--muted);font-size:14px;line-height:1.68;letter-spacing:.1px}\n.contact-grid{display:grid;grid-template-columns:1fr 1fr;gap:56px;align-items:start}\n.contact-info h2{font-size:clamp(30px,4.1vw,46px);color:#faf3e6;margin:16px 0 14px;line-height:1.12;text-shadow:0 4px 22px rgba(0,0,0,.45);letter-spacing:.3px}\n.contact-info .kicker{color:var(--gold-soft);letter-spacing:5px;text-transform:uppercase;font-size:11px;font-weight:600}\n.contact-info>p{color:var(--muted);font-size:15.5px;margin-bottom:32px;letter-spacing:.2px}\n.c-line{display:flex;align-items:flex-start;gap:20px;margin-bottom:24px;transition:transform .4s}\n.c-line:hover{transform:translateX(6px)}\n.c-ico{width:44px;height:44px;border:1px solid rgba(160,155,148,.35);border-radius:50%;display:flex;align-items:center;justify-content:center;color:var(--gold-soft);background:radial-gradient(circle at 30% 30%,rgba(160,155,148,.15),rgba(160,155,148,.02));flex-shrink:0;box-shadow:0 0 18px rgba(160,155,148,.14);transition:transform .45s}\n.c-line:hover .c-ico{transform:scale(1.1)}\n.c-ico svg{width:18px;height:18px;stroke:currentColor;fill:none;stroke-width:1.5}\n.c-line .lab{font-size:10.5px;letter-spacing:2.5px;text-transform:uppercase;color:var(--muted);margin-bottom:4px}\n.c-line .val{font-size:18px;font-weight:600;color:var(--text);overflow-wrap:break-word;word-break:break-word;letter-spacing:.2px}\n.c-line a.val:hover{color:var(--gold-soft)}\n.call-block{background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.07);padding:46px 36px;text-align:center;border-radius:var(--r-lg);box-shadow:var(--shadow-md);position:relative;overflow:hidden}\n.call-block::before{content:\"\";position:absolute;top:0;left:20%;right:20%;height:1px;background:linear-gradient(90deg,transparent,var(--gold-soft),transparent);opacity:.6}\n.call-block .cb-lab{font-size:12px;letter-spacing:4px;text-transform:uppercase;color:var(--gold-soft)}\n.call-block .cb-num{display:block;font-family:var(--sans);font-weight:800;font-size:clamp(27px,3.6vw,44px);color:#fff;margin:14px 0 18px;white-space:nowrap;transition:color .3s,text-shadow .3s;text-shadow:0 5px 22px rgba(0,0,0,.42);letter-spacing:.4px}\n.call-block .cb-num:hover{color:var(--gold-soft);text-shadow:0 0 30px rgba(160,155,148,.5)}\n.call-block .cb-hint{color:var(--muted);font-size:14px;line-height:1.82;overflow-wrap:break-word;letter-spacing:.1px}\n.contact-actions{display:flex;flex-direction:column;gap:12px;margin-top:24px}\n.c-action{display:flex;align-items:center;justify-content:center;gap:11px;width:100%;min-height:52px;padding:15px 18px;border-radius:var(--r-sm);font-weight:700;font-size:14.5px;letter-spacing:.4px;transition:transform .4s,background .4s,filter .4s,box-shadow .4s;color:#fff}\n.c-action svg{width:19px;height:19px;fill:none;stroke:currentColor;stroke-width:1.8}\n.c-action.c-call{background:linear-gradient(135deg,var(--gold-soft),var(--gold));color:#17120b;box-shadow:var(--shadow-gold)}\n.c-action.c-call:hover{filter:brightness(1.08);transform:translateY(-4px);box-shadow:0 22px 50px rgba(160,155,148,.42)}\n.c-action.c-tg{background:rgba(24,24,27,.12);border:1px solid rgba(24,24,27,.38);color:#8fd0ff}\n.c-action.c-tg:hover{background:rgba(24,24,27,.24);transform:translateY(-4px)}\n.c-action.c-max{background:rgba(24,24,27,.12);border:1px solid rgba(24,24,27,.38);color:#ece9e3}\n.c-action.c-max:hover{background:rgba(24,24,27,.24);transform:translateY(-4px)}\n.cta{text-align:center;padding:110px 0;position:relative}\n.cta h2{font-size:clamp(32px,4.6vw,52px);color:#faf3e6;font-weight:500;margin-bottom:16px;text-shadow:0 5px 26px rgba(0,0,0,.45);letter-spacing:.3px}\n.cta p{color:var(--muted);font-size:16.5px;max-width:630px;margin:0 auto 34px;overflow-wrap:break-word;letter-spacing:.2px}\nfooter{position:relative;background:linear-gradient(180deg,rgba(14,12,9,.4),rgba(10,8,6,.97));color:var(--muted);padding:52px 20px 60px;text-align:center;font-size:13px;border-top:1px solid rgba(255,255,255,.06)}\nfooter::before{content:\"\";position:absolute;top:-1px;left:50%;transform:translateX(-50%);width:min(420px,72%);height:1px;background:linear-gradient(90deg,transparent,var(--gold),transparent)}\nfooter .flogo{font-family:var(--serif);font-size:28px;color:#fff;margin-bottom:8px;line-height:1.3;letter-spacing:.3px}\n.developer-credit{display:flex;justify-content:center;align-items:center;gap:5px;margin:22px auto 0;padding-top:15px;max-width:440px;border-top:1px solid rgba(160,155,148,.10);font-size:11px;letter-spacing:.025em;color:rgba(201,189,171,.68)}\n.developer-credit a{display:inline-flex;align-items:center;gap:4px;color:var(--gold-soft);text-decoration:none;transition:color .18s ease,opacity .18s ease}\n.developer-credit a span{font-size:12px;opacity:.65;transition:transform .18s ease,opacity .18s ease}\n.developer-credit a:hover{color:#fff}.developer-credit a:hover span{transform:translate(2px,-2px);opacity:1}\n.hosting-credit{margin:10px auto 0;font-size:10px;letter-spacing:.025em;color:rgba(201,189,171,.52);line-height:1.6}\n.hosting-credit a{color:#36b95b;text-decoration:none;transition:color .18s ease}\n.hosting-credit a:hover{color:#62dc80}\n/* Лёгкие микроанимации: без тяжёлых фильтров и постоянных перерисовок */\n.btn,.soc,.choice,.menu a,.work-card,.review-card,.svc,.step,.guar{transition:transform .18s ease,border-color .18s ease,background-color .18s ease,color .18s ease,box-shadow .18s ease}\n@media(max-width:700px){.developer-credit{margin-top:17px}.brand-ava-w::before,.rev-ava-w::after,.rev-stars,[data-watermark]::before{animation:none!important}.menu a:hover,.btn:hover,.choice:hover{transform:none}}\n@media(prefers-reduced-motion:reduce){.developer-credit a,.developer-credit a span,.btn,.soc,.choice,.menu a,.work-card,.review-card,.svc,.step,.guar{transition:none!important}.developer-credit a:hover span{transform:none}}\n\nfooter .flogo span{color:var(--gold-soft);font-size:13px;font-family:var(--sans);font-weight:500;letter-spacing:1px}\n.social-row{display:flex;justify-content:center;gap:14px;margin:22px 0 18px;flex-wrap:wrap}\n.soc{display:inline-flex;align-items:center;justify-content:center;width:46px;height:46px;min-width:46px;min-height:46px;border-radius:50%;border:1px solid rgba(160,155,148,.32);color:var(--gold-soft);background:rgba(160,155,148,.06);transition:transform .35s,background .35s,box-shadow .35s}\n.soc svg{width:19px;height:19px;stroke:currentColor;fill:none;stroke-width:1.6}\n.soc:hover{background:linear-gradient(135deg,var(--gold-soft),var(--gold));color:#17120b;transform:translateY(-4px);box-shadow:var(--shadow-gold)}\n.cookie-bar{position:fixed;bottom:16px;left:50%;transform:translate(-50%,140%);z-index:400;background:rgba(14,12,9,.93);backdrop-filter:blur(18px);-webkit-backdrop-filter:blur(18px);border:1px solid rgba(255,255,255,.08);border-radius:var(--r-md);padding:16px 20px;display:flex;align-items:center;justify-content:space-between;gap:20px;flex-wrap:wrap;box-shadow:var(--shadow-lg);width:min(680px,calc(100vw - 32px));transition:transform .6s cubic-bezier(.22,.61,.36,1)}\n.cookie-bar.show{transform:translate(-50%,0)}\n.cookie-bar p{color:var(--muted);font-size:13px;max-width:720px;line-height:1.5}\n.cookie-bar .btn{flex-shrink:0;padding:12px 26px}\n.lightbox{position:fixed;inset:0;z-index:3000;background:rgba(8,6,4,.96);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);display:none;align-items:center;justify-content:center;flex-direction:column;gap:14px}\n.lightbox.open{display:flex;animation:lbFade .3s ease}\n@keyframes lbFade{from{opacity:0}to{opacity:1}}\n.lb-stage{position:relative;width:100%;max-width:1180px;height:calc(100vh - 130px);display:flex;align-items:center;justify-content:center;overflow:hidden;touch-action:none}\n.lb-stage img{max-width:94%;max-height:100%;border-radius:var(--r-lg);border:1px solid rgba(160,155,148,.55);box-shadow:0 26px 90px rgba(0,0,0,.8);cursor:grab;transition:transform .18s ease-out;will-change:transform;user-select:none;-webkit-user-drag:none}\n.lb-stage img:active{cursor:grabbing}\n.lb-bar{display:flex;align-items:center;justify-content:center;gap:20px}\n.lb-count{color:var(--muted);font-size:13px;min-width:70px;text-align:center}\n.lb-close{position:absolute;top:18px;right:24px;background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.12);color:#fff;font-size:28px;cursor:pointer;z-index:5;line-height:1;width:48px;height:48px;min-width:48px;min-height:48px;border-radius:50%;display:flex;align-items:center;justify-content:center;transition:transform .3s,background .3s}\n.lb-close:hover{transform:rotate(90deg);background:rgba(160,155,148,.18)}\n.lb-nav{width:50px;height:50px;min-width:50px;min-height:50px;border-radius:50%;background:rgba(14,12,9,.6);border:1px solid rgba(160,155,148,.5);color:var(--gold-soft);font-size:24px;cursor:pointer;display:flex;align-items:center;justify-content:center;transition:background .3s,transform .3s}\n.lb-nav:hover{background:linear-gradient(135deg,var(--gold-soft),var(--gold));color:#17120b;transform:scale(1.06)}\n.js .reveal{opacity:0;transform:translateY(26px);filter:blur(10px);transition:opacity .8s ease,transform .8s cubic-bezier(.22,.61,.36,1),filter .8s ease}\n.js .reveal.in{opacity:1;transform:none;filter:none}\n.stats .reveal:nth-child(1){transition-delay:.05s}.stats .reveal:nth-child(2){transition-delay:.15s}.stats .reveal:nth-child(3){transition-delay:.25s}.stats .reveal:nth-child(4){transition-delay:.35s}\n.steps .reveal:nth-child(2){transition-delay:.08s}.steps .reveal:nth-child(3){transition-delay:.16s}.steps .reveal:nth-child(4){transition-delay:.24s}.steps .reveal:nth-child(5){transition-delay:.32s}.steps .reveal:nth-child(6){transition-delay:.4s}\n.svc-grid .reveal:nth-child(2){transition-delay:.08s}.svc-grid .reveal:nth-child(3){transition-delay:.16s}.svc-grid .reveal:nth-child(4){transition-delay:.24s}.svc-grid .reveal:nth-child(5){transition-delay:.32s}.svc-grid .reveal:nth-child(6){transition-delay:.4s}\n.guar-grid .reveal:nth-child(2){transition-delay:.08s}.guar-grid .reveal:nth-child(3){transition-delay:.16s}.guar-grid .reveal:nth-child(4){transition-delay:.24s}\n.city-grid .reveal:nth-child(2){transition-delay:.12s}.city-grid .reveal:nth-child(3){transition-delay:.24s}\n@supports (content-visibility:auto){.panel{content-visibility:auto;contain-intrinsic-size:auto 820px}}\n@media(max-width:1180px){.menu{right:max(16px,calc((100vw - 1080px)/2));gap:20px}}\n@media(max-width:1024px){.stats{grid-template-columns:repeat(2,1fr);gap:30px}.svc-grid{grid-template-columns:repeat(2,1fr)}.guar-grid{grid-template-columns:repeat(2,1fr)}.city-grid{grid-template-columns:repeat(3,1fr)}.panel{padding:132px 0}}\n@media(max-width:860px){.menu{position:fixed;top:auto;left:0;right:0;bottom:0;width:100%;max-height:82vh;background:linear-gradient(180deg,#16130e,#0b0907);flex-direction:column;justify-content:flex-start;gap:4px;padding:12px 24px calc(22px + env(safe-area-inset-bottom));transform:translateY(105%);transition:transform .45s cubic-bezier(.22,.61,.36,1);z-index:205;opacity:1;visibility:visible;box-shadow:0 -22px 54px rgba(0,0,0,.55);border-radius:26px 26px 0 0;overflow-y:auto;height:auto;border-top:1px solid rgba(160,155,148,.2)}.menu.open{transform:none}.sheet-handle{display:flex;justify-content:center;padding:4px 0 8px}.sheet-handle span{width:42px;height:4px;border-radius:99px;background:rgba(160,155,148,.35)}.menu a{font-size:19px;font-family:var(--serif);color:#fff;border-bottom:1px solid rgba(160,155,148,.12);padding:13px 6px;display:flex;align-items:center;min-height:48px}.menu a::after{display:none}.menu a:hover{color:var(--gold-soft)}.menu a.active{color:var(--gold-soft)}.menu-call{display:block;margin-top:10px;padding-top:10px;border-top:1px solid rgba(160,155,148,.14)}.menu-call a{display:flex;align-items:center;justify-content:center;gap:10px;width:100%;min-height:52px;background:linear-gradient(135deg,var(--gold-soft),var(--gold));color:#17120b;font-family:var(--sans);font-size:14.5px;font-weight:700;letter-spacing:.5px;text-transform:uppercase;border:none;border-radius:var(--r-sm);padding:15px 18px;box-shadow:var(--shadow-gold)}.burger{display:block}.scrim{display:block}.about{grid-template-columns:1fr;gap:36px}.features{grid-template-columns:1fr}.steps{grid-template-columns:1fr;gap:20px}.contact-grid{grid-template-columns:1fr;gap:36px}.city-grid{grid-template-columns:1fr}.panel{padding:116px 0}.car-nav{display:none}.rev-card{width:86vw}.video-box{height:230px}}\n@media(max-width:768px){.stats{grid-template-columns:1fr 1fr}.guar-grid{grid-template-columns:1fr 1fr}.svc-grid{grid-template-columns:1fr}.steps{grid-template-columns:1fr}.panel{padding:104px 0 60px}}\n@media(max-width:520px){.logo .brand-ava{width:40px;height:40px}.logo .brand-txt .name{font-size:20px}.logo .brand-txt .sub{font-size:9.5px;max-width:54vw;letter-spacing:1.2px}.nav{height:64px}.panel{min-height:auto;padding:96px 0 56px}h1{font-size:31px}.sub{font-size:15px;margin:18px 0 26px}.btn-row{width:100%}.btn{width:100%;text-align:center;padding:14px 20px;font-size:12px}.stat .num{font-size:44px}.sec-head{margin-bottom:38px}.sec-head h2::before,.sec-head h2::after{display:none}.scroll-cue{display:none}.car-slide{width:84vw}.car-slide img{height:205px}.rev-card{width:92vw;padding:17px}.rev-head{gap:10px}.rev-ava{width:44px;height:44px}.rev-name{font-size:13.5px}.rev-sub{font-size:10px}.rev-stars{font-size:12.5px;display:block;margin:6px 0 0}.rev-text{font-size:12.5px;line-height:1.56}.video-box{height:190px}.consult .phone{font-size:25px}.call-block .cb-num{font-size:22px}.menu{padding:10px 20px calc(18px + env(safe-area-inset-bottom))}.lb-nav{width:44px;height:44px;min-width:44px;min-height:44px;font-size:22px}.lb-close{width:44px;height:44px;min-width:44px;min-height:44px}.cookie-bar{bottom:10px;padding:14px 16px}.city{padding:28px 22px}.contact-info>p{margin-bottom:24px}}\n@media(max-width:380px){.car-slide{width:88vw}.car-slide img{height:190px}.rev-card{width:94vw;padding:14px}.rev-text{font-size:12px}.video-box{height:170px}.btn{font-size:11px}}\n\n.local-seo-panel{min-height:auto;padding:80px 0}.local-seo-copy{max-width:820px;margin:18px auto;color:#bdb2a0}\n</style>\n<style id=\"designVars\">\n:root{--bg:{{design.bg}};--gold:{{design.gold}};--gold-soft:{{design.gold_soft}};--gold-deep:{{design.gold_deep}};--text:{{design.text}};--muted:{{design.muted}};--r-lg:{{design.radius}};--r-md:{{design.radius}};--r-sm:{{design.radius}}}\n.wrap{max-width:{{design.container}}}\nbody::before{background:radial-gradient(1200px 700px at 85% -10%,rgba(160,155,148,.16),transparent 60%),radial-gradient(1000px 640px at -10% 30%,rgba(160,155,148,.09),transparent 55%),radial-gradient(1400px 900px at 50% 120%,rgba(163,124,63,.14),transparent 60%),linear-gradient(180deg,#12100b,{{design.bg}} 45%,#100d09)}\nheader{background:{{design.bg}}8c}\nheader.solid{background:{{design.bg}}eb}\n</style>\n<style id=\"cmsExtras\">\n.empty{color:var(--muted);font-size:15px;text-align:center;max-width:560px;margin:0 auto;padding:28px;border:1px dashed rgba(160,155,148,.25);border-radius:var(--r-lg)}\n.section-note{color:var(--muted);margin-top:24px;text-align:center;font-size:13.5px}\n.section-note a{color:var(--gold-soft);font-weight:600}\n</style>\n<style id=\"beautyCSS\">\n/* ====== Анимации и оформление (CMS) ====== */\n@keyframes rvUp{from{opacity:0;transform:translateY(36px);filter:blur(12px)}to{opacity:1;transform:none;filter:none}}\n@keyframes rvR{from{opacity:0;transform:translateX(42px)}to{opacity:1;transform:none}}\n@keyframes rvZ{from{opacity:0;transform:scale(.9)}to{opacity:1;transform:scale(1)}}\n@keyframes floatY{0%,100%{transform:translateY(0)}50%{transform:translateY(-9px)}}\n@keyframes sweepX{0%{background-position:160% 0}100%{background-position:-160% 0}}\n@keyframes shineMove{0%{transform:translateX(-160%) skewX(-18deg)}100%{transform:translateX(320%) skewX(-18deg)}}\n@keyframes rippleGo{to{transform:scale(3.4);opacity:0}}\n@keyframes pulseGold{0%,100%{box-shadow:0 16px 42px rgba(160,155,148,.26)}50%{box-shadow:0 22px 58px rgba(160,155,148,.5),0 0 34px rgba(160,155,148,.32)}}\n@keyframes numGlow{0%,100%{filter:drop-shadow(0 5px 16px rgba(160,155,148,.35))}50%{filter:drop-shadow(0 10px 30px rgba(160,155,148,.62))}}\n@keyframes driftGlow{0%,100%{opacity:.35}50%{opacity:.9}}\n@keyframes wordUp{0%{opacity:0;transform:translate3d(0,24px,0) scale(.97)}55%{opacity:1}100%{opacity:1;transform:none}}\n@keyframes lineGrow{from{transform:scaleX(0);opacity:0}to{transform:scaleX(1);opacity:.75}}\n\n/* появление по скроллу */\n.js .rv{opacity:0;transform:translateY(36px);filter:none;transition:opacity .72s cubic-bezier(.22,.61,.36,1),transform .95s cubic-bezier(.22,.61,.36,1),filter .72s cubic-bezier(.22,.61,.36,1)}\n.js .rv.rv-right{transform:translateX(42px)}\n.js .rv.rv-zoom{transform:scale(.92)}\n.js .rv.in{opacity:1;transform:none;filter:none}\n\n/* карточки: подъём, свечение, бегущий блик (исправляет перебитый hover у .reveal) */\n.svc,.step,.guar,.city,.rev-card,.about-card,.call-block,.stat{position:relative;transition:transform .55s cubic-bezier(.22,.61,.36,1),box-shadow .55s,border-color .55s,background .55s}\n.js .svc.reveal.in:hover,.js .step.reveal.in:hover,.js .guar.reveal.in:hover,.js .city.reveal.in:hover,\n.js .rev-card.reveal.in:hover,.js .stat.reveal.in:hover,.js .about-card.reveal.in:hover,.js .call-block.reveal.in:hover,\n.svc:hover,.step:hover,.guar:hover,.city:hover,.rev-card:hover,.about-card:hover,.call-block:hover,.stat:hover{transform:translateY(-5px);border-color:rgba(160,155,148,.26);box-shadow:0 20px 50px rgba(0,0,0,.42),0 0 28px rgba(160,155,148,.09)}\n.svc::after,.step::after,.guar::after,.city::after,.rev-card::after,.stat::after,.about-card::after,.call-block::after{content:\"\";position:absolute;inset:0;border-radius:inherit;pointer-events:none;opacity:0;background:linear-gradient(115deg,transparent 34%,rgba(160,155,148,.12) 50%,transparent 66%);background-size:260% 100%;background-position:160% 0;transition:opacity .45s}\n.svc:hover::after,.step:hover::after,.guar:hover::after,.city:hover::after,.rev-card:hover::after,.stat:hover::after,.about-card:hover::after,.call-block:hover::after{opacity:1;animation:sweepX 1.7s ease-in-out}\n.svc svg,.guar .ico,.c-ico,.step .n{animation:floatY 5.2s ease-in-out infinite}\n.svc:nth-child(2n) svg,.guar:nth-child(2n) .ico,.c-line:nth-child(2n) .c-ico,.step:nth-child(2n) .n{animation-delay:-1.4s}\n.svc:nth-child(3n) svg,.guar:nth-child(3n) .ico,.c-line:nth-child(3n) .c-ico,.step:nth-child(3n) .n{animation-delay:-2.7s}\n.c-line:hover .c-ico{animation-play-state:paused}\n\n/* заголовки секций: золотые линии «прорастают» */\n.sec-head h2::before,.sec-head h2::after{transform:translateY(-50%) scaleX(0);opacity:0;transition:transform .95s cubic-bezier(.22,.61,.36,1),opacity .7s}\n.sec-head.in h2::before,.sec-head.in h2::after{transform:translateY(-50%) scaleX(1);opacity:.75}\n.sec-head h2{text-shadow:0 6px 26px rgba(0,0,0,.5),0 0 46px rgba(160,155,148,.18)}\n\n/* кнопки: блик, отклик, свечение */\n.btn{transition:transform .42s cubic-bezier(.22,.61,.36,1),box-shadow .42s,filter .42s,background .42s,color .42s}\n.btn:hover{transform:translateY(-2px)}\n.btn:active{transform:translateY(-1px) scale(.985)}\n.btn-solid{overflow:hidden}\n.btn-solid::before{content:\"\";position:absolute;top:0;left:-40%;width:45%;height:100%;background:linear-gradient(90deg,transparent,rgba(255,255,255,.6),transparent);animation:shineMove 3.9s ease-in-out infinite;pointer-events:none;z-index:1}\n.btn-solid:hover::before{animation-duration:1.3s}\n.btn-line{overflow:hidden}\n.btn-line::before{content:\"\";position:absolute;inset:0;background:linear-gradient(120deg,rgba(160,155,148,.18),transparent 55%);opacity:0;transition:opacity .45s}\n.btn-line:hover::before{opacity:1}\n.c-action,.soc,.car-dot,.lb-nav,.menu a,.svc,.step,.guar,.city,.rev-card,.stat,.c-line,.btn{position:relative;overflow:hidden}\n.ripple-el{position:absolute;border-radius:50%;pointer-events:none;z-index:4;background:radial-gradient(circle,rgba(255,255,255,.55),rgba(255,255,255,0) 70%);transform:scale(0);animation:rippleGo .8s cubic-bezier(.2,.6,.3,1) forwards}\n.btn-solid>.ripple-el,.c-action.c-call>.ripple-el,.soc>.ripple-el,.car-dot.active>.ripple-el{background:radial-gradient(circle,rgba(23,18,11,.38),rgba(23,18,11,0) 70%)}\n.c-action:hover{transform:translateY(-4px) scale(1.015)}\n.soc:hover{transform:translateY(-5px) rotate(6deg) scale(1.06)}\n.car-dot:hover{transform:scale(1.3)}\n.car-nav{transition:background .35s,transform .35s,box-shadow .35s}\n.car-nav:hover{transform:translateY(-50%) scale(1.12)}\n.lb-nav:hover{transform:scale(1.12)}\n.lb-close:hover{transform:rotate(90deg) scale(1.06)}\n.lb-close{overflow:hidden}\n.c-line:hover{transform:translateX(8px)}\n\n/* подчёркивание «прорастает» у ссылок */\n.c-line a.val,.section-note a,footer a,.cookie-bar a{background-image:linear-gradient(90deg,var(--gold-soft),var(--gold));background-repeat:no-repeat;background-size:0 1px;background-position:0 100%;transition:background-size .45s,color .3s}\n.c-line a.val:hover,.section-note a:hover,footer a:hover,.cookie-bar a:hover{background-size:100% 1px;color:var(--gold-soft)}\n\n/* главный экран, цифры, подсказки */\n#heroTitle{text-shadow:0 8px 42px rgba(0,0,0,.62),0 0 80px rgba(160,155,148,.16)}\n#heroTitle.split .w{display:inline-block;opacity:0;animation:wordUp .72s cubic-bezier(.22,1,.36,1) forwards}\n#heroTitle.split-done .w{opacity:1!important;animation:none!important}\n.stat .num{animation:numGlow 3.6s ease-in-out infinite}\n.stat:hover .num{transform:scale(1.06)}\n.swipe-hint,.scroll-cue{animation:hintPulse 2s ease-in-out infinite}\n.about-card .avatar{animation:floatY 6s ease-in-out infinite}\n.empty{animation:driftGlow 3s ease-in-out infinite}\n.city .city-name{background:linear-gradient(120deg,#fff 18%,var(--gold-soft) 55%,#fff 92%);background-size:220% auto;-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;animation:sweepX 7s linear infinite}\n.call-block .cb-num{background:linear-gradient(120deg,#fff 8%,var(--gold-soft) 55%,#fff 95%);background-size:230% auto;-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;animation:sweepX 7.5s linear infinite}\n.cookie-bar .btn{animation:pulseGold 3.4s ease-in-out infinite}\n.cookie-bar.show{animation:rvUp .6s cubic-bezier(.22,.61,.36,1)}\n.lightbox.open .lb-stage img{animation:rvZ .5s cubic-bezier(.22,.61,.36,1)}\n.menu.open li{animation:rvR .5s cubic-bezier(.22,.61,.36,1) both}\n.menu.open li:nth-child(1){animation-delay:.02s}.menu.open li:nth-child(2){animation-delay:.06s}.menu.open li:nth-child(3){animation-delay:.1s}\n.menu.open li:nth-child(4){animation-delay:.14s}.menu.open li:nth-child(5){animation-delay:.18s}.menu.open li:nth-child(6){animation-delay:.22s}\n.menu.open li:nth-child(7){animation-delay:.26s}.menu.open li:nth-child(8){animation-delay:.3s}.menu.open li:nth-child(9){animation-delay:.34s}\n.ost-safe-anim .spark,.ost-safe-anim #cursorGlow{display:none!important}.ost-safe-anim .panel .bg{transform:none!important}.ost-safe-anim *{scroll-behavior:auto!important}.ost-safe-anim .svc,.ost-safe-anim .step,.ost-safe-anim .guar,.ost-safe-anim .city,.ost-safe-anim .rev-card,.ost-safe-anim .about-card,.ost-safe-anim .call-block,.ost-safe-anim .stat{transition:opacity .42s ease,transform .42s ease,box-shadow .42s ease,border-color .42s ease}\n/* ====== усиленные анимации ====== */\n@keyframes h2sweep{0%{background-position:180% 0}100%{background-position:-180% 0}}\n@keyframes starShine{0%{background-position:190% 0}100%{background-position:-190% 0}}\n@keyframes logoPop{0%{opacity:0;transform:scale(.72) translateY(-10px)}60%{opacity:1;transform:scale(1.07)}100%{opacity:1;transform:none}}\n@keyframes headerDown{from{transform:translateY(-104%)}to{transform:none}}\n@keyframes sparkFly{0%{transform:translate(0,0) scale(1);opacity:1}100%{transform:translate(var(--dx),var(--dy)) scale(.15);opacity:0}}\n@keyframes slideIn{from{opacity:0;transform:translateY(34px) scale(.96)}to{opacity:1;transform:none}}\n@keyframes navGlow{0%,100%{box-shadow:0 0 0 0 rgba(160,155,148,0)}50%{box-shadow:0 0 18px 2px rgba(160,155,148,.35)}}\nheader{animation:headerDown .75s cubic-bezier(.22,.61,.36,1) both}\n.brand-ava-w{animation:logoPop .95s cubic-bezier(.34,1.56,.64,1) .1s both}\n.brand-ava-w::before{animation:ringPulse 3.6s ease-in-out infinite,ringSpin 14s linear infinite}\n.eyebrow,.sec-head .kicker,.about-body .kicker,.contact-info .kicker,.consult .kicker,.carousel .kicker{background:linear-gradient(90deg,rgba(160,155,148,.85),#fff 50%,rgba(160,155,148,.85));background-size:220% auto;-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;animation:h2sweep 5.5s linear infinite}\n.sec-head h2,.about-body h2,.contact-info h2,h2.k{background-image:linear-gradient(100deg,#faf3e6 0%,#faf3e6 36%,#e8e3da 50%,#faf3e6 64%,#faf3e6 100%);background-size:230% auto;-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;animation:h2sweep 8s linear infinite}\n.cta h2.shimmer,h1 em.shimmer{background-image:linear-gradient(90deg,#e8e3da,#fff 35%,#e8e3da 70%,#e8e3da 100%);background-size:220% auto;-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;animation:h2sweep 4.5s linear infinite}\n.rev-stars{background:linear-gradient(90deg,var(--gold-soft),#fff 50%,var(--gold-soft));background-size:200% auto;-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;animation:starShine 3.4s linear infinite}\n[data-watermark]::before{animation:driftGlow 7s ease-in-out infinite}\n.menu a:hover{transform:translateY(-2px);text-shadow:0 0 16px rgba(160,155,148,.55)}\n.menu a.active{animation:navGlow 3.4s ease-in-out infinite;border-radius:8px}\n.car-slide.pop,.rev-card.pop{animation:slideIn .85s cubic-bezier(.22,.61,.36,1) both}\n.spark{position:fixed;width:7px;height:7px;border-radius:50%;pointer-events:none;z-index:9998;background:radial-gradient(circle,#fff,rgba(160,155,148,.95) 40%,transparent 72%);box-shadow:0 0 12px rgba(160,155,148,.95);animation:sparkFly .75s cubic-bezier(.2,.6,.3,1) forwards}\n.cta .btn-solid,.cookie-bar .btn{animation:pulseGold 3.2s ease-in-out infinite}\n.footer,.flogo{animation:none}\nfooter .flogo{background:linear-gradient(100deg,#fff 20%,var(--gold-soft) 55%,#fff 90%);background-size:220% auto;-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;animation:h2sweep 7s linear infinite}\n.svc h3,.step h3,.guar h3{transition:text-shadow .4s}\n.svc:hover h3,.step:hover h3,.guar:hover h3{text-shadow:0 0 22px rgba(160,155,148,.5)}\n/* ====== плавность и полировка ====== */\n.js .rv{transition:opacity 1.15s cubic-bezier(.16,1,.3,1),transform 1.15s cubic-bezier(.16,1,.3,1),filter 1.15s cubic-bezier(.16,1,.3,1)}\n.js .reveal{transition:opacity 1.15s cubic-bezier(.16,1,.3,1),transform 1.15s cubic-bezier(.16,1,.3,1),filter 1.15s cubic-bezier(.16,1,.3,1)}\n.rev-ava-w{position:relative;display:inline-flex;width:50px;height:50px;flex-shrink:0}\n.rev-ava-w::after{content:\"\";position:absolute;inset:-4px;border-radius:50%;border:1px solid rgba(160,155,148,.35);opacity:.55;animation:ringPulse 4s ease-in-out infinite}\n.rev-ava-txt{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;border-radius:50%;border:1.5px solid rgba(160,155,148,.6);background:linear-gradient(135deg,rgba(160,155,148,.3),rgba(14,12,9,.92));color:var(--gold-soft);font-family:var(--serif);font-size:23px;font-weight:600;box-shadow:0 0 0 4px rgba(160,155,148,.1),0 0 16px rgba(160,155,148,.3)}\n.rev-ava{position:absolute;inset:0;z-index:1}\n.rev-photo{margin-top:14px;border-radius:var(--r-md);overflow:hidden;border:1px solid rgba(255,255,255,.08);box-shadow:var(--shadow-md)}\n.rev-photo img{width:100%;height:180px;object-fit:cover;transition:transform .8s cubic-bezier(.16,1,.3,1)}\n.rev-photo:hover img{transform:scale(1.07)}\n.img-fade{opacity:0}\n.img-ready{opacity:1;transition:opacity 1s cubic-bezier(.16,1,.3,1)}\n\n.car-slide{transition:transform .7s cubic-bezier(.16,1,.3,1),box-shadow .7s,border-color .7s}\n.svc,.step,.guar,.city,.rev-card,.about-card,.call-block,.stat{transition:transform .7s cubic-bezier(.16,1,.3,1),box-shadow .7s,border-color .7s,background .7s}\n.btn{transition:transform .55s cubic-bezier(.16,1,.3,1),box-shadow .55s,filter .55s,background .55s,color .55s}\n.c-action,.soc,.car-dot,.car-nav,.lb-nav,.lb-close,.menu a{transition:transform .5s cubic-bezier(.16,1,.3,1),background .5s,color .5s,box-shadow .5s,border-color .5s}\n.stat::before{content:\"\";position:absolute;inset:0;border-radius:inherit;pointer-events:none;opacity:0;background:radial-gradient(circle at 50% -10%,rgba(160,155,148,.16),transparent 62%);transition:opacity .7s}\n.stat:hover::before{opacity:1}\n.city::after{content:\"\";position:absolute;inset:0;border-radius:inherit;pointer-events:none;opacity:0;background:radial-gradient(circle at 50% 120%,rgba(160,155,148,.18),transparent 62%);transition:opacity .7s}\n.city:hover::after{opacity:1}\n.panel--dark .bg::before{content:\"\";position:absolute;inset:0;pointer-events:none;background:radial-gradient(900px 420px at 50% -12%,rgba(160,155,148,.13),transparent 70%)}\n.about-card .avatar,.call-block{transition:transform .8s cubic-bezier(.16,1,.3,1),box-shadow .8s,border-color .8s}\n.about-card:hover .avatar{transform:translateY(-6px) scale(1.03)}\n.sec-head h2,.about-body h2,.contact-info h2,h2.k{transition:letter-spacing .8s cubic-bezier(.16,1,.3,1)}\n.sec-head.in h2{letter-spacing:.6px}\n.car-track{scroll-behavior:smooth}\n.car-slide img,.rev-photo img,.avatar img{transition:transform .9s cubic-bezier(.16,1,.3,1),opacity 1s cubic-bezier(.16,1,.3,1)}\n.svc svg,.guar .ico,.c-ico{transition:transform .7s cubic-bezier(.16,1,.3,1),filter .7s,box-shadow .7s}\n/* ====== финальные штрихи плавности ====== */\na{transition:color .45s cubic-bezier(.16,1,.3,1),opacity .45s cubic-bezier(.16,1,.3,1)}\nimg{transition:opacity 1s cubic-bezier(.16,1,.3,1),transform .95s cubic-bezier(.16,1,.3,1)}\n.car-nav{animation:navGlow 3.8s ease-in-out infinite}\n.gold-divider i{transition:transform 1.1s cubic-bezier(.16,1,.3,1),opacity 1.1s}\n.soc,.c-action,.car-dot,.lb-nav,.lb-close{will-change:transform}\n.panel .content{transition:transform .6s cubic-bezier(.16,1,.3,1)}\n.swipe-hint,.scroll-cue{transition:opacity .6s ease}\n.rev-head{transition:gap .5s cubic-bezier(.16,1,.3,1)}\n.rev-card:hover .rev-head{gap:18px}\n.step:hover .n,.stat:hover .num{transition:transform .8s cubic-bezier(.16,1,.3,1)}\n.svc:hover h3,.step:hover h3,.guar:hover h3,.city:hover .city-name{color:#fff}\n/* ====== стрелки карусели по бокам ====== */\n.carousel{position:relative}\n.car-nav{position:absolute;top:50%;left:-18px;transform:translateY(-50%);overflow:hidden;width:54px;height:54px;border-radius:50%;background:rgba(18,15,11,.72);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);border:1px solid rgba(160,155,148,.3);color:var(--gold-soft);font-size:20px;line-height:1;display:flex;align-items:center;justify-content:center;box-shadow:0 16px 36px rgba(0,0,0,.5);z-index:6;transition:background .45s cubic-bezier(.16,1,.3,1),color .45s,border-color .45s,transform .45s cubic-bezier(.16,1,.3,1),opacity .45s}\n.car-next{left:auto;right:-18px}\n.car-nav:hover{background:var(--gold);border-color:var(--gold);color:#17120b;transform:translateY(-50%) scale(1.07)}\n.car-nav:active{transform:translateY(-50%) scale(.94)}\n.car-nav.is-off{opacity:.28;pointer-events:none}\n.car-track{scroll-padding:0 8px}\n@media(max-width:1200px){.car-nav{left:-8px}.car-next{left:auto;right:-8px}}\n@media(max-width:860px){.car-nav{display:flex;left:0;width:44px;height:44px;font-size:17px}.car-next{left:auto;right:0}.car-track{padding-left:6px;padding-right:6px}}\n@media(max-width:520px){.car-nav{width:38px;height:38px;font-size:15px;background:rgba(18,15,11,.82)}.rev-track,.car-track{padding-left:2px;padding-right:2px}}\n\n/* ====== сдержанные, «не-иишные» кнопки ====== */\n.btn{border-radius:11px;letter-spacing:1px;font-size:12.5px;font-weight:700;padding:15px 28px;min-height:48px;transition:transform .5s cubic-bezier(.16,1,.3,1),box-shadow .5s,background .5s,border-color .5s,color .5s}\n.btn-solid{background:linear-gradient(180deg,#e7d2a7 0%,#b8b2a9 62%,#c09a53 100%);color:#1b1509;box-shadow:0 10px 26px rgba(0,0,0,.34),inset 0 1px 0 rgba(255,255,255,.34);animation:btnGlow 3.6s ease-in-out infinite}\n.btn-solid:hover{transform:translateY(-2px);box-shadow:0 16px 34px rgba(0,0,0,.42),inset 0 1px 0 rgba(255,255,255,.42);filter:none}\n.btn-solid:active{transform:translateY(0);box-shadow:0 6px 16px rgba(0,0,0,.34),inset 0 1px 0 rgba(255,255,255,.3)}\n.btn-solid::before{display:none}\n.btn-line{border:1px solid rgba(160,155,148,.32);background:rgba(255,255,255,.025);color:#fff}\n.btn-line:hover{background:rgba(160,155,148,.1);border-color:rgba(160,155,148,.55);transform:translateY(-2px);box-shadow:0 12px 30px rgba(0,0,0,.34)}\n.btn::after{background:linear-gradient(120deg,transparent,rgba(255,255,255,.22),transparent)}\n.c-action{border-radius:11px;letter-spacing:.3px;font-weight:700}\n.c-action.c-call{background:linear-gradient(180deg,#e7d2a7,#b8b2a9 62%,#c09a53);color:#1b1509;box-shadow:0 10px 26px rgba(0,0,0,.3),inset 0 1px 0 rgba(255,255,255,.3)}\n.c-action.c-call:hover{filter:none;transform:translateY(-2px);box-shadow:0 16px 34px rgba(0,0,0,.4)}\n.c-action.c-tg{background:rgba(24,24,27,.09);border:1px solid rgba(24,24,27,.3)}\n.c-action.c-tg:hover{background:rgba(24,24,27,.17);transform:translateY(-2px)}\n.c-action.c-max{background:rgba(24,24,27,.09);border:1px solid rgba(24,24,27,.3)}\n.c-action.c-max:hover{background:rgba(24,24,27,.17);transform:translateY(-2px)}\n.cta .btn-solid,.cookie-bar .btn{animation:pulseGold 3.2s ease-in-out infinite}\n.menu a.active{animation:navGlow 3.4s ease-in-out infinite;color:var(--gold-soft)}\n.stat .num{animation:numGlow 3.6s ease-in-out infinite;filter:drop-shadow(0 6px 18px rgba(160,155,148,.28))}\n.stat:hover .num{filter:drop-shadow(0 8px 24px rgba(160,155,148,.45))}\n.empty{animation:driftGlow 3s ease-in-out infinite}.swipe-hint{animation:hintPulse 1.8s ease-in-out infinite}.scroll-cue{animation:fadeInUp 1s ease .8s both}.car-nav{animation:navGlow 3.8s ease-in-out infinite}\n.brand-ava-w::before{animation:ringPulse 5s ease-in-out infinite}\n.rev-ava-w::after{animation:ringPulse 5.5s ease-in-out infinite}\n.soc{background:rgba(255,255,255,.03)}\n.soc:hover{background:var(--gold);color:#17120b;transform:translateY(-3px);box-shadow:0 12px 28px rgba(0,0,0,.35)}\n.car-dot{background:rgba(255,255,255,.18)}\n.car-dot.active{background:var(--gold);box-shadow:none}\n\n/* ====== меньше «картона»: глубина вместо рамок ====== */\n.svc,.step,.guar,.city,.rev-card,.about-card,.call-block,.stat{border-color:rgba(255,255,255,.055);background:linear-gradient(180deg,rgba(255,255,255,.05),rgba(255,255,255,.018));box-shadow:inset 0 1px 0 rgba(255,255,255,.05),0 22px 48px -26px rgba(0,0,0,.75)}\n.svc:hover,.step:hover,.guar:hover,.city:hover,.rev-card:hover,.about-card:hover,.call-block:hover,.stat:hover{background:linear-gradient(180deg,rgba(255,255,255,.065),rgba(255,255,255,.025));box-shadow:inset 0 1px 0 rgba(255,255,255,.07),0 30px 62px -24px rgba(0,0,0,.8),0 0 42px rgba(160,155,148,.1)}\n.svc::before,.guar::before,.city::before,.step::before{background:linear-gradient(90deg,transparent,rgba(160,155,148,.55),transparent)}\n.sec-head p,.about-body p,.city p,.svc p,.step p,.guar p{color:#bdb2a0}\nh2.k,.sec-head h2,.about-body h2,.contact-info h2{text-shadow:0 4px 20px rgba(0,0,0,.5)}\n.panel .bg::after{background:linear-gradient(to right,rgba(10,8,6,.93) 18%,rgba(10,8,6,.62) 58%,rgba(10,8,6,.8))}\n\n/* ====== полная адаптация ====== */\n*{min-width:0}\nhtml,body{max-width:100%;overflow-x:hidden}\nimg,svg,video,iframe{max-width:100%}\n.wrap{padding:0 clamp(14px,3.4vw,20px)}\n@media(min-width:1600px){.wrap{max-width:1260px}.menu{right:max(24px,calc((100vw - 1300px)/2))}}\n@media(max-width:1200px){.car-slide img{height:280px}}\n@media(max-width:1024px){\n .about{gap:44px}.contact-grid{gap:40px}.panel{padding:126px 0}\n .stats{gap:20px}.svc-grid,.steps{gap:18px}.guar-grid,.city-grid{gap:18px}\n}\n@media(max-width:900px){\n .svc-grid{grid-template-columns:1fr 1fr}.guar-grid{grid-template-columns:1fr 1fr}\n .city-grid{grid-template-columns:1fr 1fr}.car-slide{width:min(74vw,420px)}\n}\n@media(max-width:860px){\n .about-card{padding:38px 26px}.call-block{padding:38px 24px}\n .rev-card{width:88vw}.car-slide{width:80vw}\n .panel{padding:112px 0}\n .sec-head{margin-bottom:40px}\n .menu.open li a{padding:12px 6px}\n}\n@media(max-width:640px){\n .stats{grid-template-columns:1fr 1fr;gap:14px}.stat{padding:24px 12px}\n .svc-grid,.steps,.guar-grid,.city-grid{grid-template-columns:1fr}\n .features{grid-template-columns:1fr}\n .panel{padding:96px 0 64px}\n h1{font-size:clamp(28px,8.4vw,40px)}\n .sub{font-size:15px;margin:16px 0 24px}\n .btn{padding:14px 20px;font-size:12px}\n .btn-row{gap:10px}\n .car-slide{width:84vw}.car-slide img{height:230px}\n .rev-card{width:90vw;padding:18px}.rev-text{font-size:13px}\n .video-box{height:210px}\n .consult .phone{font-size:clamp(24px,7.4vw,32px)}\n .call-block .cb-num{font-size:clamp(20px,6.4vw,26px)}\n .city{padding:30px 22px}.stat .num{font-size:42px}\n  .cookie-bar{flex-direction:column;align-items:stretch;gap:12px;bottom:calc(10px + env(safe-area-inset-bottom))}\n .cookie-bar .btn{width:100%}\n .lb-stage{height:calc(100vh - 132px)}.lb-stage img{max-width:96%;border-radius:16px}\n .lb-bar{gap:14px}\n}\n@media(max-width:420px){\n .wrap{padding:0 14px}\n .logo .brand-txt .name{font-size:19px}.logo .brand-txt .sub{font-size:9px;letter-spacing:1.1px}\n .brand-ava{width:40px;height:40px}\n .stats{grid-template-columns:1fr 1fr;gap:12px}\n .car-slide{width:88vw}.car-slide img{height:200px}\n .rev-card{width:92vw;padding:15px}.rev-head{gap:10px}\n .rev-ava-w{width:44px;height:44px}.rev-ava-txt{font-size:20px}\n .video-box{height:180px}\n .city .city-name{font-size:24px}\n .step{padding:26px 20px}.svc{padding:28px 22px}.guar{padding:28px 20px}\n .menu{padding:10px 18px calc(16px + env(safe-area-inset-bottom))}\n .menu a{font-size:17px;padding:11px 6px}\n .footer{padding:40px 16px 48px}\n}\n@media(max-width:340px){\n .car-slide{width:90vw}.car-slide img{height:180px}\n h1{font-size:26px}.btn{font-size:11px;letter-spacing:.6px}\n .stat .num{font-size:36px}\n}\n@media(orientation:landscape) and (max-height:560px){\n .panel{min-height:auto;padding:96px 0 56px}\n .menu{max-height:88vh}\n .lb-stage{height:calc(100vh - 96px)}\n}\n@media(hover:none){\n .svc,.step,.guar,.city,.rev-card,.stat,.about-card,.call-block{transform:none!important}\n .btn,.c-action,.soc,.car-dot,.car-nav,.lb-nav,.lb-close{min-height:44px}\n .car-nav{display:flex}\n .menu a{min-height:48px}\n}\n@media print{\n .menu,header,.cookie-bar,.car-nav,#goldParticles,#cursorGlow,.grain,.orb{display:none!important}\n body{background:#fff;color:#000}\n}\n/* Мягкий режим при «уменьшенном движении» в системе: анимации не выключаются полностью,\n   а становятся спокойными (только прозрачность + короткие переходы). */\n/* ====== изящные кнопки (без «кирпича») ====== */\n.btn{font-family:var(--sans);font-size:11.5px;font-weight:600;letter-spacing:.14em;text-transform:uppercase;\n padding:13px 30px;min-height:46px;border-radius:9px;border:1px solid transparent;\n transition:transform .5s cubic-bezier(.16,1,.3,1),background .45s,border-color .45s,color .45s,box-shadow .45s}\n.btn-solid{background:linear-gradient(180deg,#ecd9b2 0%,#d8b473 55%,#c69f5a 100%);color:#151006;\n border-color:rgba(255,255,255,.16);box-shadow:inset 0 1px 0 rgba(255,255,255,.45),0 6px 18px -8px rgba(0,0,0,.7)}\n.btn-solid:hover{background:linear-gradient(180deg,#f3e2c0 0%,#e0bd7f 55%,#cfa763 100%);transform:translateY(-1px);\n box-shadow:inset 0 1px 0 rgba(255,255,255,.5),0 10px 24px -10px rgba(0,0,0,.75)}\n.btn-solid:active{transform:translateY(0);box-shadow:inset 0 1px 0 rgba(255,255,255,.4),0 4px 12px -6px rgba(0,0,0,.7)}\n.btn-line{border-color:rgba(160,155,148,.28);background:transparent;color:#f3e9d8}\n.btn-line:hover{border-color:rgba(160,155,148,.6);background:rgba(160,155,148,.07);color:#fff;transform:translateY(-1px);box-shadow:none}\n.btn::after{display:none}\n.btn .ripple-el{opacity:.5}\n.c-action{border-radius:9px;font-size:13.5px;font-weight:600;letter-spacing:.02em;border:1px solid transparent}\n.c-action.c-call{background:linear-gradient(180deg,#ecd9b2,#d8b473 55%,#c69f5a);color:#151006;border-color:rgba(255,255,255,.16);box-shadow:inset 0 1px 0 rgba(255,255,255,.42),0 6px 18px -10px rgba(0,0,0,.7)}\n.c-action.c-call:hover{transform:translateY(-1px);filter:none;box-shadow:inset 0 1px 0 rgba(255,255,255,.5),0 10px 24px -10px rgba(0,0,0,.75)}\n.c-action.c-tg{background:rgba(24,24,27,.07);border-color:rgba(24,24,27,.26)}\n.c-action.c-tg:hover{background:rgba(24,24,27,.14);transform:translateY(-1px)}\n.c-action.c-max{background:rgba(24,24,27,.07);border-color:rgba(24,24,27,.26)}\n.c-action.c-max:hover{background:rgba(24,24,27,.14);transform:translateY(-1px)}\n.cookie-bar .btn{padding:12px 26px;min-height:42px}\n\n.section-rail{position:fixed;right:18px;top:50%;transform:translateY(-50%);z-index:150;display:flex;flex-direction:column;gap:10px;padding:10px 8px;border:1px solid rgba(160,155,148,.12);background:rgba(12,10,7,.45);border-radius:999px}.section-rail a{width:7px;height:7px;border-radius:50%;background:#756852;border:1px solid rgba(160,155,148,.35);transition:transform .25s,background .25s}.section-rail a:hover{transform:scale(1.5);background:#ecd09c}.section-rail a.active{background:#ecd09c;box-shadow:0 0 10px rgba(160,155,148,.35)}@media(max-width:900px){.section-rail{display:none}}\n@media(prefers-reduced-motion:reduce){.section-rail a{transition:none!important}.panel--hero .bg::before{animation:none!important}}\n.site-breadcrumbs{padding:0 0 12px;background:#0c0a07}.site-breadcrumbs .wrap{display:flex;gap:8px;color:#827767;font-size:11px}.site-breadcrumbs a:hover{color:#ecd09c}.site-breadcrumbs span:nth-child(2){color:#c69f5a}\n\n/* ====== золотые разделители (везде) ====== */\n.gold-divider{position:relative;display:flex;align-items:center;justify-content:center;gap:16px;padding:26px 0}\n.gold-divider i{position:relative;overflow:hidden;display:inline-block;width:clamp(70px,13vw,150px);height:1px;\n background:linear-gradient(90deg,transparent,rgba(160,155,148,.7));opacity:1}\n.gold-divider i:last-child{background:linear-gradient(90deg,rgba(160,155,148,.7),transparent)}\n.gold-divider i::after{content:\"\";position:absolute;top:0;left:-35%;width:35%;height:100%;\n background:linear-gradient(90deg,transparent,rgba(255,246,230,.95),transparent);animation:divShine 5.5s ease-in-out infinite}\n.gold-divider i:last-child::after{left:auto;right:-35%;animation-direction:reverse}\n.gold-divider b{width:8px;height:8px;transform:rotate(45deg);background:linear-gradient(135deg,#f2e0ba,#c69f5a);\n box-shadow:0 0 14px rgba(160,155,148,.45);animation:divPulse 4s ease-in-out infinite}\n@keyframes divShine{0%{transform:translateX(0);opacity:0}18%{opacity:.9}82%{opacity:.9}100%{transform:translateX(420%);opacity:0}}\n@keyframes divPulse{0%,100%{opacity:.7;transform:rotate(45deg) scale(1)}50%{opacity:1;transform:rotate(45deg) scale(1.22)}}\n.js .gold-divider.rv{opacity:0;transform:translateY(10px);transition:opacity .9s cubic-bezier(.16,1,.3,1),transform .9s cubic-bezier(.16,1,.3,1)}\n.js .gold-divider.rv.in{opacity:1;transform:none}\n\n/* ====== производительность: только transform/opacity, без blur и тяжёлых теней ====== */\n.js .reveal,.js .rv{filter:none!important;will-change:transform,opacity}\n.js .reveal.in,.js .rv.in{will-change:auto}\n.svc,.step,.guar,.city,.rev-card,.about-card,.call-block,.stat,\n.car-slide,.rev-photo img,.svc svg,.guar .ico,.c-ico,.stat .num,.btn,.c-action,.soc,.car-dot,.car-nav,.lb-nav,.lb-close,\n.c-line,.features li,.gold-divider,.sec-head h2,.menu a,.soc svg,.car-slide img{transition-property:transform,opacity,border-color,background-color,color}\n.svc,.step,.guar,.city,.rev-card,.about-card,.call-block,.stat{box-shadow:inset 0 1px 0 rgba(255,255,255,.05),0 18px 40px -26px rgba(0,0,0,.8)}\n.svc:hover,.step:hover,.guar:hover,.city:hover,.rev-card:hover,.about-card:hover,.call-block:hover,.stat:hover{\n transform:translateY(-8px);box-shadow:inset 0 1px 0 rgba(255,255,255,.06),0 22px 44px -24px rgba(0,0,0,.85)}\n.car-slide{box-shadow:0 14px 30px -20px rgba(0,0,0,.85)}\n.car-slide:hover{box-shadow:0 22px 44px -22px rgba(0,0,0,.9)}\n\n\n/* Режимы анимаций из админки */\nhtml.ost-anim-calm .orb{animation-duration:30s!important}html.ost-anim-calm .panel--hero .bg::before{animation-duration:30s!important}html.ost-anim-calm .spark{opacity:.72}\nhtml.ost-anim-luxury .orb{animation-duration:12s!important}html.ost-anim-luxury .panel--hero .bg::before{animation-duration:15s!important}html.ost-anim-luxury .spark{filter:drop-shadow(0 0 10px rgba(160,155,148,.9))}\n\n/* ====== анимации всегда включены; выключить можно только ?anim=0 ====== */\nhtml.no-anim *,html.no-anim *::before,html.no-anim *::after{animation:none!important;transition-duration:.2s!important}\nhtml.no-anim .js .rv,html.no-anim .js .reveal{opacity:1!important;transform:none!important}\nhtml.no-anim .spark{display:none}\n\n/* ====== большая форма заявки: отдельный блок под консультацией ====== */\n.lead-panel{min-height:auto;padding-top:clamp(80px,9vw,125px);padding-bottom:clamp(80px,9vw,125px)}\n.lead-panel .lead-bg{opacity:.18;filter:saturate(.75) contrast(1.05)}\n.lead-content{width:100%}\n.lead-shell{position:relative;display:grid;grid-template-columns:minmax(240px,.82fr) minmax(0,1.18fr);gap:clamp(30px,5vw,78px);align-items:center;width:min(980px,100%);margin:0 auto;padding:clamp(28px,4vw,48px);border:1px solid rgba(160,155,148,.2);border-radius:28px;background:linear-gradient(145deg,rgba(21,17,12,.92),rgba(10,9,7,.86));box-shadow:0 32px 90px -50px #000,inset 0 1px 0 rgba(255,255,255,.06);overflow:hidden}\n.lead-shell::before{content:\"\";position:absolute;inset:-40%;background:radial-gradient(circle at 28% 35%,rgba(160,155,148,.1),transparent 26%),radial-gradient(circle at 85% 70%,rgba(163,124,63,.1),transparent 28%);animation:orbFloat 18s ease-in-out infinite alternate;pointer-events:none}\n.lead-copy,.site-lead-form{position:relative;z-index:1}\n.lead-copy .kicker{display:block;margin-bottom:13px}\n.lead-copy h2{margin:0 0 12px}\n.lead-copy p{margin:0;color:var(--muted);font-size:15px;line-height:1.75;max-width:430px}\n.lead-accent{display:flex;align-items:center;gap:8px;margin-top:28px}\n.lead-accent i{height:1px;width:48px;background:linear-gradient(90deg,transparent,var(--gold));opacity:.75}\n.lead-accent i:last-child{background:linear-gradient(90deg,var(--gold),transparent)}\n.lead-accent b{width:6px;height:6px;transform:rotate(45deg);background:var(--gold-soft);box-shadow:0 0 16px rgba(160,155,148,.45);animation:divPulse 3s ease-in-out infinite}\n.site-lead-form{padding:22px;border:1px solid rgba(160,155,148,.13);border-radius:20px;background:rgba(0,0,0,.22);backdrop-filter:blur(9px)}\n.lead-fields{display:grid;grid-template-columns:1fr 1fr;gap:13px}\n.site-lead-form label{display:block}\n.site-lead-form label span{display:block;margin:0 0 7px;color:var(--gold-soft);font:700 10px/1 system-ui;letter-spacing:1.4px;text-transform:uppercase}\n.site-lead-form input,.site-lead-form textarea{width:100%;border:1px solid rgba(255,255,255,.1);border-radius:12px;background:rgba(255,255,255,.035);color:#fff;padding:13px 14px;font:14px var(--sans);outline:none;transition:border-color .35s,box-shadow .35s,background .35s,transform .35s}\n.site-lead-form input:focus,.site-lead-form textarea:focus{border-color:rgba(160,155,148,.6);box-shadow:0 0 0 4px rgba(160,155,148,.08);background:rgba(255,255,255,.055);transform:translateY(-1px)}\n.site-lead-form textarea{min-height:104px;resize:vertical}\n.lead-wide{grid-column:1/-1}\n.lead-submit{position:relative;overflow:hidden;width:100%;margin-top:15px;display:flex;justify-content:center;align-items:center;gap:9px}\n.lead-submit.loading{pointer-events:none;opacity:.85}\n.lead-spinner{display:none;width:14px;height:14px;border:2px solid rgba(23,16,9,.28);border-top-color:#171009;border-radius:50%;animation:spinLead .7s linear infinite}\n.lead-submit.loading .lead-spinner{display:block}\n.lead-note{margin:10px 0 0;text-align:center;color:#71685c;font:11px/1.45 var(--sans)}\n.lead-result{min-height:20px;margin-top:8px;text-align:center;font:600 12px/1.45 var(--sans);color:var(--gold-soft)}\n.lead-result.error{color:#e5a0a0}\n.lead-hp{position:absolute;left:-10000px;top:auto;width:1px;height:1px;overflow:hidden}\n@keyframes spinLead{to{transform:rotate(360deg)}}\n@media(max-width:800px){.lead-shell{grid-template-columns:1fr;gap:26px}.lead-copy p{max-width:none}}\n@media(max-width:560px){.lead-shell{padding:20px;border-radius:22px}.site-lead-form{padding:16px}.lead-fields{grid-template-columns:1fr}.lead-wide{grid-column:auto}.lead-panel{padding-top:65px;padding-bottom:65px}}\n/* ====== Редизайн формы: лёгкая редакционная композиция ====== */\n.lead-panel{padding-top:clamp(74px,8vw,112px)!important;padding-bottom:clamp(74px,8vw,112px)!important}\n.lead-shell{width:min(1120px,100%);grid-template-columns:minmax(280px,.72fr) minmax(0,1.28fr);gap:clamp(36px,7vw,110px);padding:clamp(20px,2.5vw,34px) 0;border:0;border-radius:0;background:transparent;box-shadow:none;overflow:visible}\n.lead-shell::before{display:none}.lead-copy{padding:10px 0 0 2px}.lead-copy h2{font-size:clamp(42px,5vw,68px);line-height:.98;letter-spacing:-.03em;font-weight:500;max-width:520px}.lead-copy p{font-size:16px;max-width:360px;line-height:1.8}.lead-copy .kicker{letter-spacing:.28em}\n.site-lead-form{padding:0;border:0;border-radius:0;background:transparent;backdrop-filter:none}.lead-step{display:flex;align-items:center;gap:14px;margin:0 0 13px}.lead-step-next{margin-top:28px}.lead-step-no{font:600 10px/1 var(--sans);letter-spacing:.14em;color:var(--gold-soft);opacity:.8}.lead-step b{display:block;font:600 14px/1.2 var(--sans);color:#f5ecdd}.lead-step small{display:block;margin-top:4px;color:#7f766a;font:12px/1.4 var(--sans)}\n.choice-grid{display:flex;flex-wrap:wrap;gap:8px}.choice{appearance:none;border:1px solid rgba(160,155,148,.17);background:rgba(255,255,255,.018);color:#cfc4b2;min-height:44px;padding:11px 15px;border-radius:999px;font:500 12px/1 var(--sans);letter-spacing:.02em;cursor:pointer;transition:color .28s,border-color .28s,background .28s,transform .28s}.choice:hover{border-color:rgba(160,155,148,.38);color:#fff;transform:translateY(-1px)}.choice.is-selected{background:rgba(214,177,105,.12);border-color:rgba(160,155,148,.62);color:#f6e8cc;box-shadow:0 8px 22px -18px rgba(160,155,148,.55)}\n.lead-person-row{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:28px}.site-lead-form label span{font-size:9px;letter-spacing:.16em;color:#9c917f}.site-lead-form input,.site-lead-form textarea{border-radius:0;border-width:0 0 1px 0;border-color:rgba(160,155,148,.18)!important;background:transparent!important;padding:13px 2px;box-shadow:none!important;transform:none!important}.site-lead-form input:focus,.site-lead-form textarea:focus{border-color:rgba(160,155,148,.58)!important;background:transparent!important;box-shadow:none!important}.site-lead-form textarea{min-height:76px;resize:vertical}.lead-message{margin-top:20px}.lead-photo{margin-top:20px;padding:14px 0;border-top:1px solid rgba(160,155,148,.11);border-bottom:1px solid rgba(160,155,148,.11)}.lead-photo input{border:0!important;padding:8px 0 2px;font-size:12px}.lead-photo em{font-style:normal;color:#6f675d;font-weight:400;letter-spacing:0}.lead-photo small{display:block;color:#6f675d;font:11px/1.4 var(--sans);margin-top:4px}.lead-submit{margin-top:24px;border-radius:2px;min-height:50px}.lead-note{text-align:left;margin-top:11px}.lead-result{text-align:left}\n@media(max-width:800px){.lead-shell{grid-template-columns:1fr;gap:34px;padding:0}.lead-copy{padding:0}.lead-copy h2{max-width:620px}.lead-copy p{max-width:560px}.lead-person-row{grid-template-columns:1fr}}\n@media(max-width:560px){.choice-grid{gap:7px}.choice{min-height:42px;padding:10px 13px}.lead-copy h2{font-size:clamp(39px,13vw,56px)}.lead-step-next{margin-top:23px}.lead-person-row{gap:6px}.lead-panel{padding-top:62px!important;padding-bottom:62px!important}}\n@media (hover:none),(pointer:coarse){\n  .panel .bg{background-attachment:scroll!important}\n  .svc:hover,.step:hover,.guar:hover,.city:hover,.rev-card:hover,.about-card:hover,.call-block:hover,.stat:hover{transform:none!important}\n  .choice:hover{transform:none}\n  .choice.is-selected{animation:choiceSettle .45s cubic-bezier(.16,1,.3,1)}\n  .lead-step,.lead-person-row,.lead-message,.lead-photo,.lead-submit{animation:mobileRise .65s cubic-bezier(.16,1,.3,1) both}\n  .lead-step-next{animation-delay:.06s}.lead-person-row{animation-delay:.1s}.lead-message{animation-delay:.14s}.lead-photo{animation-delay:.18s}.lead-submit{animation-delay:.22s}\n}\n@keyframes mobileRise{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}\n@keyframes choiceSettle{0%{transform:translateY(0) scale(.98)}65%{transform:translateY(-1px) scale(1.02)}100%{transform:translateY(-1px) scale(1)}}\n@media (prefers-reduced-motion:reduce){html,html *{scroll-behavior:auto!important}.js .reveal{opacity:1!important;transform:none!important;filter:none!important}.panel .bg,.orb,.grain{animation:none!important}.choice,.btn{transition:none!important}}\n@media(max-width:800px){.grain{opacity:.14}.panel{contain:paint}.panel--hero,.stats,.about,.services,.process,.guarantees,.cities,.consult,.lead-panel,.works,.reviews{content-visibility:auto;contain-intrinsic-size:720px}}\n/* ====== компактный разделитель и мягкие стыки секций ====== */\n.panel + .panel{margin-top:0}\n.gold-divider{position:relative;z-index:3;display:flex;align-items:center;justify-content:center;gap:9px;\n height:1px;padding:0;margin:0;overflow:visible;pointer-events:none}\n.gold-divider i{width:clamp(34px,5.6vw,78px);height:1px;opacity:.85}\n.gold-divider b{width:5px;height:5px;box-shadow:0 0 10px rgba(160,155,148,.5)}\n@media(max-width:640px){.gold-divider i{width:clamp(26px,9vw,54px)}}\n.panel::before,.panel::after{content:\"\";position:absolute;left:0;right:0;pointer-events:none;z-index:1;height:clamp(46px,7vw,96px)}\n.panel::before{top:0;background:linear-gradient(180deg,rgba(12,10,7,.92),rgba(12,10,7,0))}\n.panel::after{bottom:0;background:linear-gradient(0deg,rgba(12,10,7,.92),rgba(12,10,7,0))}\n.panel--hero::before{height:clamp(70px,11vw,150px);background:linear-gradient(180deg,rgba(10,8,6,.88),rgba(10,8,6,0))}\n.panel .bg::after{background:linear-gradient(to right,rgba(10,8,6,.9) 18%,rgba(10,8,6,.56) 58%,rgba(10,8,6,.74))}\n/* ====== кнопки: спокойный премиум (без «иишности», кирпича и картона) ====== */\n.btn{font-family:var(--sans);font-size:11px;font-weight:500;letter-spacing:.09em;text-transform:uppercase;\n padding:13px 26px;min-height:44px;border-radius:6px;border:1px solid transparent;background:none;\n transition:background .45s cubic-bezier(.16,1,.3,1),border-color .45s,color .45s,transform .45s cubic-bezier(.16,1,.3,1),box-shadow .45s}\n.btn-solid{background:linear-gradient(180deg,#d8b677 0%,#c9a260 100%);color:#14100a;border-color:rgba(255,255,255,.14);\n box-shadow:inset 0 1px 0 rgba(255,255,255,.3),0 8px 20px -14px rgba(0,0,0,.8)}\n.btn-solid:hover{background:linear-gradient(180deg,#e0bf82 0%,#d0aa68 100%);transform:translateY(-1px);\n box-shadow:inset 0 1px 0 rgba(255,255,255,.36),0 12px 26px -16px rgba(0,0,0,.85)}\n.btn-solid:active{transform:translateY(0);background:linear-gradient(180deg,#cfa96a,#c19b58)}\n.btn-line{background:rgba(255,255,255,.015);border-color:rgba(160,155,148,.22);color:#e9dfca}\n.btn-line:hover{border-color:rgba(160,155,148,.46);background:rgba(160,155,148,.055);color:#fff;transform:translateY(-1px);box-shadow:none}\n.btn-line:active{transform:translateY(0)}\n.btn::after{display:none}\n.btn .ripple-el{opacity:.35}\n.c-action{font-size:13px;font-weight:500;letter-spacing:.02em;border-radius:6px;border:1px solid transparent}\n.c-action.c-call{background:linear-gradient(180deg,#d8b677,#c9a260);color:#14100a;border-color:rgba(255,255,255,.14);\n box-shadow:inset 0 1px 0 rgba(255,255,255,.28),0 8px 20px -14px rgba(0,0,0,.8)}\n.c-action.c-call:hover{background:linear-gradient(180deg,#e0bf82,#d0aa68);transform:translateY(-1px);filter:none;box-shadow:inset 0 1px 0 rgba(255,255,255,.34),0 12px 26px -16px rgba(0,0,0,.85)}\n.c-action.c-tg{background:rgba(24,24,27,.06);border-color:rgba(24,24,27,.22);color:#9ccdf5}\n.c-action.c-tg:hover{background:rgba(24,24,27,.12);border-color:rgba(24,24,27,.34);transform:translateY(-1px)}\n.c-action.c-max{background:rgba(24,24,27,.06);border-color:rgba(24,24,27,.22);color:#d3b0f7}\n.c-action.c-max:hover{background:rgba(24,24,27,.12);border-color:rgba(24,24,27,.34);transform:translateY(-1px)}\n.cookie-bar .btn{padding:11px 22px;min-height:40px}\n.btn-row{gap:14px}\n@media(max-width:520px){.btn{font-size:10.5px;letter-spacing:.06em;padding:13px 18px}}\n\n/* Форма заявки — открытая редакционная композиция, без «карточного кирпича». */\n.lead-panel{background:transparent!important}.lead-panel .lead-bg{opacity:.045!important;filter:none!important}\n.lead-shell{position:relative;border:0!important;background:transparent!important;box-shadow:none!important;border-radius:0!important;padding:clamp(20px,3vw,42px) 0!important}\n.lead-shell::after{content:\"\";position:absolute;left:calc(28% + 8px);top:10%;bottom:10%;width:1px;background:linear-gradient(180deg,transparent,rgba(160,155,148,.16) 18%,rgba(160,155,148,.08) 82%,transparent);pointer-events:none}\n.site-lead-form{position:relative}.site-lead-form input,.site-lead-form textarea{background:rgba(255,255,255,.018)!important;border-color:rgba(160,155,148,.12)!important}.site-lead-form input:focus,.site-lead-form textarea:focus{background:rgba(255,255,255,.035)!important;border-color:rgba(160,155,148,.38)!important;box-shadow:0 0 0 3px rgba(160,155,148,.035)!important}\n.choice{will-change:transform}.choice.is-selected{transform:translateY(-1px)}\n@media(max-width:800px){.lead-shell::after{display:none}.lead-shell{padding:0!important}.lead-copy{padding-bottom:8px}}\n</style>\n<style id=\"ostLuxuryEnhancements\">\n.panel .bg{background-size:cover;background-position:center center;background-repeat:no-repeat;transform:none!important}\n.panel .bg::before{transform:none!important}\n.lead-panel .lead-bg{opacity:.34!important;filter:saturate(.9) contrast(1.04);background-position:center!important}\n.lead-panel .lead-bg::after{background:linear-gradient(90deg,rgba(8,7,5,.94) 0%,rgba(8,7,5,.68) 48%,rgba(8,7,5,.72) 100%)!important}\n\n.consult-inline-link{color:var(--gold-soft)!important;text-decoration:none!important;border-bottom:1px solid rgba(160,155,148,.58);padding-bottom:1px;transition:color .22s,border-color .22s,text-shadow .22s}.consult-inline-link:hover,.consult-inline-link:focus-visible{color:#fff!important;border-color:#fff;text-shadow:0 0 18px rgba(160,155,148,.35);outline:none}\n.about-ip-link{margin:8px 0 0;font-size:12px}.lead-legal-links{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;margin:16px 0 10px;font-size:10px;line-height:1.5}.lead-legal-links a,.footer-legal a{color:var(--gold-soft);text-decoration:none;border-bottom:1px solid rgba(160,155,148,.25);transition:color .2s,border-color .2s}.lead-legal-links a:hover,.footer-legal a:hover{color:#fff;border-color:var(--gold-soft)}.lead-consent{display:flex!important;align-items:flex-start;gap:9px;margin:8px 0 12px!important;color:#6e6a64;font:11px/1.5 var(--sans);text-transform:none!important;letter-spacing:0!important}.lead-consent input{width:15px!important;height:15px;flex:0 0 15px;margin:2px 0 0;accent-color:var(--gold);padding:0!important}.lead-consent span{display:inline!important;font-size:11px!important;letter-spacing:0!important;text-transform:none!important;color:#6e6a64!important}.footer-legal{display:flex;justify-content:center;align-items:center;gap:10px;flex-wrap:wrap;margin:16px auto 0;font-size:11px}.legal-page{min-height:100vh;background:radial-gradient(ellipse at 80% 0,rgba(160,155,148,.12),transparent 42%),#101013;color:#18181b;padding:34px 18px 70px;font:15px/1.75 Manrope,system-ui,sans-serif}.legal-wrap{max-width:900px;margin:0 auto}.legal-top{display:flex;justify-content:space-between;gap:18px;align-items:center;margin-bottom:38px}.legal-top a,.legal-page a{color:#e8e3da}.legal-card{padding:clamp(22px,5vw,52px);border:1px solid rgba(160,155,148,.22);border-radius:22px;background:linear-gradient(145deg,rgba(31,25,17,.9),rgba(13,12,10,.96));box-shadow:0 24px 80px rgba(0,0,0,.22)}.legal-card h1,.legal-card h2{font-family:'Cormorant Garamond',Georgia,serif;line-height:1.12}.legal-card h1{font-size:clamp(34px,5vw,54px);margin:0 0 20px}.legal-card h2{font-size:25px;margin:30px 0 8px}.legal-card p,.legal-card li{color:#c9bdab}.legal-sections{display:grid;gap:14px;margin-top:26px}.legal-section{display:grid;grid-template-columns:48px minmax(0,1fr);gap:18px;padding:22px 24px;border:1px solid rgba(160,155,148,.15);border-radius:18px;background:linear-gradient(135deg,rgba(160,155,148,.055),rgba(255,255,255,.012));box-shadow:inset 0 1px 0 rgba(255,255,255,.025)}.legal-section p{margin:0;line-height:1.9}.legal-index{display:grid;place-items:center;width:42px;height:42px;border-radius:14px;border:1px solid rgba(160,155,148,.25);background:rgba(160,155,148,.08);color:#e8e3da;font-size:12px;font-weight:800}.legal-profile a{display:inline-block;margin-top:8px}.legal-profile span{display:block;color:#c9bdab;margin-top:4px}@media(max-width:600px){.legal-section{grid-template-columns:1fr;padding:17px;gap:10px}.legal-index{width:34px;height:34px}}.legal-profile{display:flex;align-items:center;gap:20px;margin:0 0 28px}.legal-profile img{width:96px;height:96px;object-fit:cover;border-radius:50%;border:2px solid #b8b2a9;box-shadow:0 0 0 7px rgba(160,155,148,.1)}.legal-profile strong{display:block;font-size:18px}.legal-note{font-size:12px;color:#6e6a64!important;border-top:1px solid rgba(160,155,148,.14);padding-top:18px;margin-top:28px}@media(max-width:600px){.lead-legal-links{flex-direction:column;align-items:flex-start}.legal-top{align-items:flex-start;flex-direction:column}.legal-profile{align-items:flex-start}.legal-profile img{width:76px;height:76px}}\n\n.lead-simple-form{max-width:560px;margin-left:auto;padding:30px;border:1px solid rgba(160,155,148,.18);border-radius:22px;background:linear-gradient(145deg,rgba(18,15,11,.86),rgba(8,8,7,.74));box-shadow:0 28px 80px -46px #000,inset 0 1px 0 rgba(255,255,255,.055);backdrop-filter:blur(7px);-webkit-backdrop-filter:blur(7px)}\n.consult-messengers{display:flex;justify-content:center;gap:10px;flex-wrap:wrap;margin-top:20px}.consult-messengers a{display:inline-flex;align-items:center;gap:6px;padding:10px 15px;border:1px solid rgba(160,155,148,.25);border-radius:999px;color:#ecd09c;text-decoration:none;font-size:12px;transition:transform .25s,border-color .25s,background .25s}.consult-messengers a:hover{transform:translateY(-2px);border-color:rgba(160,155,148,.55);background:rgba(160,155,148,.07)}@media(prefers-reduced-motion:reduce){.consult-messengers a{transition:none}}\n.lead-simple-kicker{display:grid;grid-template-columns:36px 1fr;column-gap:10px;align-items:center;margin-bottom:22px}.lead-simple-kicker span{grid-row:span 2;color:var(--gold);font-size:11px;letter-spacing:.18em}.lead-simple-kicker b{font-size:18px;font-weight:600}.lead-simple-kicker small{color:#887d6e;font-size:11px}.lead-simple-grid{display:grid;grid-template-columns:1fr 1fr;gap:12px}.lead-simple-form label{display:block;margin-bottom:14px}.lead-simple-form label>span{display:block;margin:0 0 7px;color:#b7aa97;font-size:10px;letter-spacing:.14em;text-transform:uppercase}.lead-simple-form input,.lead-simple-form textarea,.lead-simple-form select{width:100%;border:1px solid rgba(160,155,148,.14);background:rgba(255,255,255,.035);color:#f7f0e4;border-radius:11px;padding:13px 14px;outline:none;transition:border-color .25s,box-shadow .25s,background .25s;font:500 13px/1.4 var(--sans)}.lead-simple-form textarea{min-height:104px;resize:vertical}.lead-simple-form select{appearance:none;min-height:45px;color:#f7f0e4;background-color:#17140f}.lead-simple-form select option{background:#17140f;color:#f7f0e4}.lead-contact-choice{margin-top:4px}.lead-simple-form input:focus,.lead-simple-form textarea:focus,.lead-simple-form select:focus{border-color:rgba(160,155,148,.48);background:rgba(255,255,255,.055);box-shadow:0 0 0 3px rgba(160,155,148,.055)}.lead-simple-choice{margin:5px 0 17px}.lead-simple-choice>span{display:block;color:#8e8374;font-size:10px;letter-spacing:.08em;margin-bottom:9px}.lead-simple-choice .choice-grid{gap:6px}.lead-simple-choice .choice{min-height:35px;padding:8px 11px;font-size:11px}.lead-simple-city{color:#71685c;font-size:10px;line-height:1.5;margin:-2px 0 16px}.lead-simple-form .lead-submit{margin-top:4px;min-height:49px}.lead-simple-form .lead-note{font-size:9px}.lead-result.error{color:#e99b9b}.lead-result{line-height:1.5}\n@media(hover:hover) and (pointer:fine){.ost-depth{transform-style:preserve-3d;transition:transform .45s cubic-bezier(.16,1,.3,1),box-shadow .45s,border-color .45s}.ost-depth:hover{transform:perspective(900px) rotateX(1.5deg) rotateY(-1.5deg) translateY(-4px);box-shadow:0 22px 55px -34px #000;border-color:rgba(160,155,148,.28)!important}}\n@media(max-width:600px){.lead-simple-form{padding:21px;border-radius:18px}.lead-simple-grid{grid-template-columns:1fr}.lead-simple-kicker{margin-bottom:17px}.lead-simple-kicker b{font-size:16px}}\n@media(prefers-reduced-motion:reduce){.ost-depth{transition:none!important;transform:none!important}}\n</style>\n<style id=\"ostNavPolish\">\n#menu a{position:relative;transition:color .22s ease,background .22s ease,border-color .22s ease;}\n#menu a.active{color:var(--gold-soft)!important;background:linear-gradient(90deg,rgba(160,155,148,.075),transparent);}\n#menu a.active:after{content:\"\";position:absolute;left:16px;right:16px;bottom:5px;height:1px;background:linear-gradient(90deg,transparent,var(--gold-soft),transparent);opacity:.85;}\n#menu a:focus-visible,.btn:focus-visible{outline:2px solid rgba(160,155,148,.8);outline-offset:3px}\n.btn{border-radius:999px;letter-spacing:.8px;font-weight:650;box-shadow:none;}\n.btn::after{opacity:.3}\n.btn:active{transform:translateY(0) scale(.99)}\n@media(max-width:820px){#menu a.active:after{left:20px;right:20px;bottom:2px}#menu a.active{border-radius:14px}}\n@media(prefers-reduced-motion:reduce){#menu a,.btn{transition:none!important}}\n</style>\n<style id=\"customCss\">{{{design.custom_css}}}</style>\n{{#if seo.metrika_id}}<script>(function(m,e,t,r,i,k,a){m[i]=m[i]||function(){(m[i].a=m[i].a||[]).push(arguments)};m[i].l=1*new Date();for(var j=0;j<document.scripts.length;j++){if(document.scripts[j].src===r){return}}k=e.createElement(t),a=e.getElementsByTagName(t)[0],k.async=1,k.src=r,a.parentNode.insertBefore(k,a)})(window,document,'script','https://mc.yandex.ru/metrika/tag.js','ym');ym({{seo.metrika_id}},'init',{clickmap:true,trackLinks:true,accurateTrackBounce:true,webvisor:true});</script><noscript><div><img src=\"https://mc.yandex.ru/watch/{{seo.metrika_id}}\" style=\"position:absolute;left:-9999px\" alt=\"\"></div></noscript>{{/if}}\n{{{code.head}}}\n<style id=\"ostSoftVisualPolish\">\n:root{scroll-behavior:smooth}\n.site-lead-form .lead-consent{display:grid!important;grid-template-columns:18px minmax(0,1fr);align-items:start;gap:10px;padding:7px 0!important;border:0!important;background:transparent!important;border-radius:0!important;box-shadow:none!important}\n.site-lead-form .lead-consent input[type=\"checkbox\"]{appearance:none;-webkit-appearance:none;display:grid;place-content:center;width:17px!important;height:17px!important;min-width:17px;flex:none;margin:1px 0 0!important;padding:0!important;border:1px solid rgba(160,155,148,.48)!important;border-radius:5px!important;background:rgba(255,255,255,.025)!important;box-shadow:none!important;cursor:pointer;transition:background .2s,border-color .2s,transform .2s}\n.site-lead-form .lead-consent input[type=\"checkbox\"]::before{content:\"\";width:8px;height:5px;border:solid #17120a;border-width:0 0 2px 2px;transform:rotate(-45deg) scale(0);transition:transform .16s ease}\n.site-lead-form .lead-consent input[type=\"checkbox\"]:checked{background:var(--gold,#b8b2a9)!important;border-color:var(--gold,#b8b2a9)!important}\n.site-lead-form .lead-consent input[type=\"checkbox\"]:checked::before{transform:rotate(-45deg) scale(1)}\n.site-lead-form .lead-consent input[type=\"checkbox\"]:focus-visible{outline:2px solid rgba(160,155,148,.65);outline-offset:3px}\n.site-lead-form .lead-consent span{font-size:11px!important;line-height:1.65!important;color:rgba(230,220,203,.76)!important;letter-spacing:0!important;text-transform:none!important}\n.site-lead-form .lead-legal-links{align-items:center;gap:10px 20px;margin:15px 0 9px!important}\n.site-lead-form .lead-legal-links a{font-size:10px;line-height:1.65}\n/* Менее «кирпичная» подача: меньше жёстких рамок, больше воздуха и мягкие переходы. */\n.site-lead-form,.lead-simple-form,.legal-card,.about-card,.work-card,.review-card{transition:border-color .3s ease,background-color .3s ease,box-shadow .3s ease}\n.site-lead-form input,.site-lead-form textarea,.site-lead-form select{border-radius:9px!important}\n.site-lead-form .lead-submit,.btn,.choice,.consult-messengers a,.footer-legal a{transition:transform .24s ease,background-color .24s ease,border-color .24s ease,color .24s ease,box-shadow .24s ease}\n.site-lead-form .lead-submit:hover,.btn:hover{transform:translateY(-1px)}\n.site-lead-form .lead-submit:active,.btn:active{transform:translateY(0) scale(.99)}\n@media(max-width:600px){.site-lead-form .lead-legal-links{display:grid;grid-template-columns:1fr;gap:8px}.site-lead-form .lead-consent{gap:9px}}\n@media(prefers-reduced-motion:reduce){:root{scroll-behavior:auto}.site-lead-form .lead-consent input[type=\"checkbox\"]::before{transition:none}.site-lead-form,.lead-simple-form,.legal-card,.about-card,.work-card,.review-card,.btn,.choice,.consult-messengers a{transition:none!important}}\n</style>\n\n<style id=\"ostrovskyEditorialPremium2026\">\n@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');\n:root{--ep-bg:#f6f4f0;--ep-paper:#fbfaf8;--ep-linen:#e8e5df;--ep-white:#18181b;--ep-muted:#6e6a64;--ep-gold:#18181b;--ep-warm:#b8b2a9;--ep-line:rgba(54,52,50,.14);--ep-ease:cubic-bezier(.16,1,.3,1);--ep-radius:22px;--ep-shadow:0 18px 48px rgba(54,52,50,.075)}\n*{box-sizing:border-box}html{scroll-behavior:smooth;background:var(--ep-bg)}body{margin:0;background:var(--ep-bg)!important;color:#18181b!important;font-family:'Manrope','DM Sans',sans-serif;-webkit-font-smoothing:antialiased}h1,h2,h3,.num,.n{font-family:'Manrope','DM Sans',sans-serif;letter-spacing:-.04em}\n.wrap{max-width:1280px!important}.panel{position:relative;isolation:isolate;overflow:hidden;min-height:0!important;background:var(--ep-bg)!important;color:#18181b!important;padding-top:clamp(52px,5.2vw,82px)!important;padding-bottom:clamp(52px,5.2vw,82px)!important}.panel>.bg{position:absolute;inset:0;z-index:-2;display:block;opacity:.075!important;background-position:center;background-size:cover;background-repeat:no-repeat;pointer-events:none;filter:saturate(.55)}.panel>.bg:after{content:\"\";position:absolute;inset:0;background:linear-gradient(180deg,rgba(246,244,239,.8),rgba(246,244,239,.96))}.panel>.wrap{position:relative;z-index:1}.panel .content{position:relative;z-index:1}\n.panel--hero{padding:0!important;min-height:min(780px,92svh)!important;min-height:min(780px,92vh)!important;background:#343B36!important;color:#fff!important}.panel--hero>.bg{display:none!important}.panel--hero .hero-photo{position:absolute!important;inset:0!important;z-index:0!important;overflow:hidden!important}.panel--hero .hero-photo:after{content:\"\";position:absolute;inset:0;background:linear-gradient(90deg,rgba(19,27,23,.72) 0%,rgba(19,27,23,.40) 54%,rgba(19,27,23,.12) 100%),linear-gradient(0deg,rgba(19,27,23,.30),transparent 42%)}.panel--hero .wrap{position:relative;z-index:2;min-height:min(780px,92svh);display:flex;align-items:center;padding-top:104px;padding-bottom:92px}.panel--hero .content{width:100%;padding:0!important;position:relative;z-index:3}.panel--hero .eyebrow,.panel--hero h1,.panel--hero h1 em,.panel--hero .sub{color:#fff!important;-webkit-text-fill-color:#fff!important;text-shadow:0 2px 22px rgba(0,0,0,.24)}.panel--hero .eyebrow{letter-spacing:.18em!important}.panel--hero h1{max-width:850px;font-size:clamp(42px,5.7vw,76px);line-height:1.02;letter-spacing:-.06em;text-wrap:balance}.panel--hero h1 em{font-style:normal;color:#E9DDD0!important;-webkit-text-fill-color:#E9DDD0!important}.panel--hero .sub{max-width:590px;color:rgba(255,255,255,.88)!important;font-size:clamp(16px,1.35vw,19px);line-height:1.75}.panel--hero .scroll-cue{position:absolute!important;left:auto!important;right:clamp(22px,5vw,76px)!important;bottom:34px!important;z-index:5!important;width:auto!important;height:auto!important;min-width:0!important;min-height:0!important;padding:0!important;display:flex!important;align-items:center!important;gap:12px!important;border:0!important;border-radius:0!important;background:none!important;color:#fff!important;font:600 10px/1.2 'DM Sans',sans-serif!important;letter-spacing:.16em!important;text-transform:uppercase;transform:none!important;pointer-events:none!important}.panel--hero .scroll-cue-arrow{font-size:20px!important;color:#E9DDD0!important}\n.panel--dark{background:var(--ep-bg)!important;color:#18181b!important}.panel--dark>.bg{opacity:.055!important}.panel--dark>.bg:after{background:rgba(246,244,239,.88)!important}#about,#process,.local-seo-panel{background:#e8e5df!important;color:#18181b!important}#about>.bg,#process>.bg,.local-seo-panel>.bg{opacity:.035!important}\n.gold-divider{height:1px!important;margin:0 auto!important;max-width:1240px!important;background:rgba(54,52,50,.1)!important;display:flex!important;align-items:center!important;justify-content:center!important}.gold-divider i,.gold-divider b{display:none!important}\n.sec-head{max-width:760px;margin:0 auto 30px!important;text-align:center}.sec-head h2,.about-body h2,.panel h2{color:#18181b!important;font-size:clamp(32px,4.2vw,56px)!important;line-height:1.08!important;letter-spacing:-.055em!important}.sec-head p,.about-body p,.panel .section-note,.panel .sub{color:#6e6a64!important}.kicker,.sec-head .kicker,.about-body .kicker,.contact-info .kicker,.consult .kicker{color:#18181b!important;-webkit-text-fill-color:#18181b!important;letter-spacing:.15em!important;font-size:11px!important;font-weight:700!important;text-transform:uppercase}\n.stat,.svc,.guar,.step,.about-card,.rev-card,.car-slide,.empty,.city,.call-block,#lead .lead-shell{border:1px solid var(--ep-line)!important;border-radius:var(--ep-radius)!important;background:var(--ep-paper)!important;box-shadow:var(--ep-shadow)!important;backdrop-filter:none!important;-webkit-backdrop-filter:none!important;color:#18181b!important;overflow:hidden}.stat,.svc,.guar,.step,.about-card,.rev-card,.car-slide,.city,.call-block{transition:transform .45s var(--ep-ease),border-color .45s var(--ep-ease),box-shadow .45s var(--ep-ease)}.stat:hover,.svc:hover,.guar:hover,.step:hover,.about-card:hover,.rev-card:hover,.car-slide:hover,.city:hover,.call-block:hover{transform:translateY(-4px);border-color:rgba(104,135,125,.42)!important;box-shadow:0 22px 52px rgba(54,52,50,.12)!important}\n.stat .num,.step .n{color:#18181b!important;-webkit-text-fill-color:#18181b!important;background:none!important}.stat .lbl,.svc p,.guar p,.step p,.rev-sub,.rev-text,.about-card p,.features li,.section-note{color:#6e6a64!important}.svc h3,.guar h3,.step h3,.rev-name,.about-card h3,#about .about-body h2,#process h2{color:#18181b!important}.about-card{padding:24px!important}.about-card .role,.rev-stars{color:#18181b!important}.features li::marker{color:#18181b}\n.car-slide{padding:0!important;position:relative}.car-slide img{display:block;width:100%;height:clamp(220px,25vw,360px);object-fit:cover;transition:transform .8s var(--ep-ease)}.car-slide:hover img{transform:scale(1.025)}.rev-card{width:min(82vw,520px);padding:28px!important}.rev-text{font-size:14px;line-height:1.8}.rev-video,.video-box,.rev-photo{overflow:hidden;border-radius:16px}.video-box{background-size:cover;background-position:center}\n.car-nav{width:46px;height:46px;border-radius:50%!important;background:#fbfaf8!important;border:1px solid var(--ep-line)!important;color:#18181b!important;box-shadow:0 8px 22px rgba(54,52,50,.08)!important}.car-nav:hover{background:#E6EFEE!important;transform:translateY(-50%) scale(1.03)}.car-dot{background:rgba(54,52,50,.22)}.car-dot.active{background:#18181b!important;box-shadow:0 0 0 4px rgba(120,149,141,.13)}\n.btn,.panel .btn{border-radius:999px!important;min-height:48px!important;padding:14px 25px!important;font-size:11px!important;font-weight:700!important;letter-spacing:.09em!important;transition:transform .35s var(--ep-ease),background .35s var(--ep-ease),border-color .35s var(--ep-ease),box-shadow .35s var(--ep-ease)}.btn:hover,.panel .btn:hover{transform:translateY(-2px)}.btn-solid,.panel .btn-solid{background:#18181b!important;color:#fff!important;border:1px solid #18181b!important;box-shadow:0 8px 20px rgba(76,110,98,.18)!important}.btn-solid:hover,.panel .btn-solid:hover{background:#487E88!important;border-color:#487E88!important}.btn-line,.panel .btn-line{background:rgba(255,255,255,.12)!important;color:#fff!important;border:1px solid rgba(255,255,255,.62)!important;backdrop-filter:blur(8px)}.panel:not(.panel--hero) .btn-line{background:transparent!important;color:#18181b!important;border-color:rgba(57,68,61,.28)!important}\n#top .hero-layout{display:grid!important;grid-template-columns:minmax(0,1.2fr) minmax(260px,.8fr)!important;align-items:end!important;gap:clamp(24px,4vw,64px)!important;width:100%!important}#top .hero-main{min-width:0!important;max-width:850px!important}#top .hero-proof{display:block!important;align-self:end!important;min-width:0!important;margin:0 0 12px!important;padding:24px!important;border:1px solid rgba(255,255,255,.3)!important;border-radius:20px!important;background:rgba(25,34,29,.48)!important;box-shadow:0 16px 48px rgba(0,0,0,.13)!important;backdrop-filter:blur(14px)!important;color:#fff!important}#top .hero-proof-label{margin:0 0 18px!important;color:#E9DDD0!important;font-size:10px!important;letter-spacing:.13em!important;text-transform:uppercase}#top .hero-proof-grid{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:16px!important}#top .hero-proof-item{display:flex!important;flex-direction:column!important;gap:5px!important}#top .hero-proof-item strong{display:block!important;color:#E2EDE6!important;font:600 clamp(22px,2.4vw,32px)/1.05 'Manrope',sans-serif!important;white-space:nowrap!important}#top .hero-proof-item span{color:rgba(255,255,255,.8)!important;font-size:11px!important;line-height:1.45!important}#top .hero-proof-link{display:inline-flex!important;gap:9px!important;margin-top:18px!important;padding-top:14px!important;border-top:1px solid rgba(255,255,255,.2)!important;color:#E2EDE6!important;font-size:11px!important;text-decoration:none!important}\n#lead,#quiz{background:#e8e5df!important;color:#18181b!important}#lead .lead-shell{background:#fbfaf8!important;display:grid;grid-template-columns:minmax(0,.85fr) minmax(0,1.15fr);gap:clamp(24px,4vw,64px);padding:clamp(22px,4vw,52px)}#lead .lead-copy h2,#lead .lead-copy p{color:#18181b!important}#lead .site-lead-form label>span,#lead .lead-simple-kicker b,#lead .lead-simple-choice>span{color:#18181b!important}\n#lead input,#lead textarea,#lead select,#quiz .quiz-field input:not([type=radio]),#quiz .quiz-field textarea,#quiz .quiz-field select{color:#18181b!important;background:#fff!important;border:1px solid rgba(54,52,50,.2)!important;border-radius:12px!important;box-shadow:none!important}#lead input:focus,#lead textarea:focus,#lead select:focus,#quiz .quiz-field input:focus,#quiz .quiz-field textarea:focus,#quiz .quiz-field select:focus{outline:none!important;border-color:#18181b!important;box-shadow:0 0 0 3px rgba(120,149,141,.13)!important}#lead input::placeholder,#lead textarea::placeholder,#quiz .quiz-field input::placeholder,#quiz .quiz-field textarea::placeholder{color:#92958D!important;opacity:1}#lead .choice{border:1px solid rgba(54,52,50,.18)!important;border-radius:999px!important;background:#fff!important;color:#18181b!important}#lead .choice.is-selected,#lead .choice[aria-pressed=true]{background:#E6EFEE!important;border-color:#18181b!important;color:#18181b!important}#lead .lead-legal-links a,#lead .lead-consent span,#lead .lead-note{color:#6e6a64!important}\n#quiz .project-quiz{width:min(100%,850px)!important;margin:34px auto 0!important;padding:clamp(20px,3vw,34px)!important;border:1px solid var(--ep-line)!important;border-radius:22px!important;background:#fbfaf8!important;box-shadow:var(--ep-shadow)!important;backdrop-filter:none!important}#quiz .quiz-progress{height:4px!important;border-radius:99px!important;background:#E8E5DD!important;margin:0 0 26px!important}#quiz .quiz-progress span{background:#18181b!important}#quiz .quiz-step-label{color:#18181b!important}#quiz .quiz-step-label b{background:#E6EFEE!important;border:1px solid rgba(120,149,141,.3)!important;color:#487E88!important}#quiz .quiz-field>span,#quiz .quiz-field legend{color:#18181b!important}#quiz .quiz-field input:not([type=radio]),#quiz .quiz-field textarea,#quiz .quiz-field select{min-height:52px!important;padding:14px 16px!important;font:500 14px/1.45 'DM Sans',sans-serif!important}#quiz .quiz-select-trigger{background:#fff!important;color:#18181b!important;border:1px solid rgba(54,52,50,.2)!important;border-radius:12px!important}#quiz .quiz-select-trigger .select-arrow{border-color:#18181b!important}#quiz .quiz-select-options{background:#fff!important;border:1px solid var(--ep-line)!important;box-shadow:0 16px 42px rgba(54,52,50,.15)!important}#quiz .quiz-select-option{color:#18181b!important}#quiz .quiz-select-option:hover,#quiz .quiz-select-option[aria-selected=true]{background:#E6EFEE!important;color:#18181b!important}#quiz .quiz-options label span{background:#fff!important;border:1px solid rgba(54,52,50,.17)!important;color:#18181b!important;border-radius:12px!important}#quiz .quiz-options input:checked+span{background:#E6EFEE!important;border-color:#18181b!important;color:#18181b!important}#quiz .quiz-consent{color:#6e6a64!important}#quiz .quiz-consent a{color:#487E88!important}#quiz .quiz-controls button{background:#fff!important;color:#18181b!important;border:1px solid var(--ep-line)!important}#quiz #quizNext,#quiz #quizSubmit{background:#18181b!important;color:#fff!important;border-color:#18181b!important}#quiz .quiz-status{color:#487E88!important}#quiz .quiz-success h3{color:#18181b!important}#quiz .quiz-success p{color:#6e6a64!important}\n#header{transition:background .35s var(--ep-ease),box-shadow .35s var(--ep-ease)}#header,#header.solid{background:rgba(250,249,245,.94)!important;backdrop-filter:blur(16px)!important;-webkit-backdrop-filter:blur(16px)!important;border-bottom:1px solid rgba(54,52,50,.1)!important;box-shadow:0 5px 24px rgba(54,52,50,.035)!important}#header a,#menu a{color:#18181b!important}#menu{border-radius:0 0 18px 18px}#menu a.active{color:#18181b!important}#header .header-call{color:#18181b!important}#header .header-messengers>a{background:#fff!important;border-color:var(--ep-line)!important;color:#18181b!important}\nfooter,.footer{background:#EAE7DF!important;color:#62675F!important;border-top:1px solid rgba(54,52,50,.1)!important}footer .flogo{color:#18181b!important}footer a{color:#18181b!important}.site-breadcrumbs{background:transparent!important;border:0!important;color:#6e6a64!important}.site-breadcrumbs a,.site-breadcrumbs span{color:#6e6a64!important}\n#contacts .c-ico{display:flex!important;align-items:center!important;justify-content:center!important;flex:0 0 44px!important;width:44px!important;height:44px!important;min-width:44px!important;min-height:44px!important;border-radius:50%!important;background:#E6EFEE!important;color:#487E88!important}#contacts .c-ico svg,#contacts .c-action svg{display:block!important;width:18px!important;height:18px!important;max-width:18px!important;max-height:18px!important;flex:0 0 18px!important}#contacts .c-action{color:#18181b!important}#contacts .c-action.c-tg,#contacts .c-action.c-max{background:#fff!important;border:1px solid var(--ep-line)!important;color:#18181b!important}#contacts .c-line .val{color:#18181b!important}#contacts .c-line a.val:hover{color:#18181b!important}.call-block .cb-num{display:block!important;max-width:100%!important;font-size:clamp(22px,3vw,38px)!important;white-space:normal!important;overflow-wrap:anywhere!important;color:#18181b!important}\n#header .header-call svg{display:block!important;width:18px!important;height:18px!important;max-width:18px!important;max-height:18px!important;flex:0 0 18px!important}#header .header-messengers>a svg{display:block!important;width:18px!important;height:18px!important;max-width:18px!important;max-height:18px!important;flex:0 0 18px!important}.quiz-messengers>a svg{display:block!important;width:18px!important;height:18px!important;max-width:18px!important;max-height:18px!important;flex:0 0 18px!important}footer .footer-contact-icons>a svg{display:block!important;width:18px!important;height:18px!important;max-width:18px!important;max-height:18px!important;flex:0 0 18px!important}#contacts .c-ico svg{display:block!important;width:18px!important;height:18px!important;max-width:18px!important;max-height:18px!important;flex:0 0 18px!important}#contacts .c-action svg{display:block!important;width:18px!important;height:18px!important;max-width:18px!important;max-height:18px!important;flex:0 0 18px!important}html body a svg{display:block!important;width:18px!important;height:18px!important;max-width:20px!important;max-height:20px!important;flex:0 0 18px!important}#header .header-messengers>a{display:inline-flex!important;align-items:center!important;justify-content:center!important;width:38px!important;height:38px!important;min-width:38px!important;min-height:38px!important;border-radius:50%!important;overflow:hidden!important}#header .header-messengers .max-mark,.quiz-messengers .max-mark,footer .footer-contact-icons .max-mark{width:18px!important;height:18px!important;max-width:18px!important;max-height:18px!important;object-fit:contain!important}#contacts .c-action svg{max-width:18px!important;max-height:18px!important}\n.quiz-messengers{display:flex!important;align-items:center!important;justify-content:center!important;gap:9px!important;flex-wrap:wrap!important}.quiz-messengers>a,footer .footer-contact-icons>a{display:inline-flex!important;align-items:center!important;justify-content:center!important;gap:8px!important;min-height:42px!important;padding:10px 15px!important;border:1px solid var(--ep-line)!important;border-radius:999px!important;background:#fff!important;color:#18181b!important;font-size:12px!important;text-decoration:none!important}\nhtml body svg{max-width:34px!important;max-height:34px!important}html body .svc svg{width:34px!important;height:34px!important;max-width:34px!important;max-height:34px!important}html body .footer-contact-icons svg,html body .quiz-messengers svg{width:18px!important;height:18px!important;max-width:18px!important;max-height:18px!important}html body .guar .ico svg{width:23px!important;height:23px!important;max-width:23px!important;max-height:23px!important}html body .c-ico svg{width:18px!important;height:18px!important}\nhtml.js .reveal,html.js .rv,html.js .reveal:not(.in),html.js .rv:not(.in){opacity:1!important;visibility:visible!important;transform:none!important;filter:none!important}.panel{content-visibility:visible!important;contain-intrinsic-size:none!important}\n#top .hero-photo{position:absolute!important;inset:0!important;z-index:0!important;overflow:hidden!important;pointer-events:none!important}#top .hero-photo img{display:block!important;width:100%!important;height:100%!important;max-width:none!important;max-height:none!important;object-fit:cover!important;object-position:center!important}#header .burger{margin-left:auto!important}footer .footer-contact-icons{display:flex!important;align-items:center!important;justify-content:center!important;gap:10px!important;flex-wrap:wrap!important;margin:22px auto 18px!important}@media(max-width:1000px){#top .hero-layout{grid-template-columns:1fr!important;gap:22px!important}#top .hero-proof{max-width:620px!important;margin:0 0 6px!important}#top .hero-proof-grid{grid-template-columns:repeat(4,minmax(0,1fr))!important}.panel{padding-top:76px!important;padding-bottom:76px!important}}\n@media(max-width:860px){#menu{background:#f6f4f0!important;backdrop-filter:blur(18px)!important;border:1px solid rgba(54,52,50,.12)!important;border-top:0!important}#menu a{color:#18181b!important}#header .header-call{min-height:40px!important}#header .header-messengers>a{width:36px!important;height:36px!important;min-width:36px!important;min-height:36px!important;flex-basis:36px!important}}\n@media(max-width:600px){.panel--hero{min-height:min(760px,100svh)!important}.panel--hero .wrap{min-height:min(760px,100svh);padding-top:96px;padding-bottom:82px}.panel--hero h1{font-size:clamp(40px,11vw,58px)!important}.panel--hero .scroll-cue{right:18px!important;bottom:22px!important}.panel{padding-top:62px!important;padding-bottom:62px!important}.sec-head{margin-bottom:26px!important}.sec-head h2,.about-body h2,.panel h2{font-size:clamp(30px,8vw,42px)!important}#top .hero-layout{display:flex!important;flex-direction:column!important;align-items:stretch!important;gap:18px!important}#top .hero-proof{padding:18px!important}#top .hero-proof-grid{grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:13px!important}#top .hero-proof-item strong{font-size:25px!important}#lead .lead-shell{grid-template-columns:1fr!important;padding:20px!important}#quiz .project-quiz{padding:18px!important;border-radius:18px!important}#quiz .quiz-options{grid-template-columns:1fr!important}#quiz .quiz-controls button{padding:11px 16px!important;min-height:46px!important}.rev-card{width:90vw;padding:22px!important}.car-nav{display:none}.stat,.svc,.guar,.step,.about-card,.rev-card,.car-slide,.city,.call-block{border-radius:18px!important}#header .header-call{gap:6px!important;font-size:11px!important}#header .header-messengers{display:none!important}}\n@media(max-width:380px){.wrap{padding-left:14px!important;padding-right:14px!important}.panel--hero h1{font-size:38px!important}.btn{padding:12px 16px!important;font-size:10px!important}}\n@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto!important}.stat,.svc,.guar,.step,.about-card,.rev-card,.car-slide,.btn{transition:none!important}}\n/* Responsive system: shared container, shorter sections, deliberate alignment */\n.wrap{width:min(100% - 64px,1160px)!important;max-width:1160px!important;margin-inline:auto!important;padding-left:0!important;padding-right:0!important}\n.panel{min-height:0!important;padding:clamp(48px,5.2vw,76px) 0!important}\n.panel+.panel{margin-top:0!important}\n.panel--hero{min-height:min(760px,92svh)!important;padding:0!important}\n.panel--hero .wrap{min-height:min(760px,92svh)!important;padding-top:100px!important;padding-bottom:72px!important}\n#top .hero-layout{grid-template-columns:minmax(0,1.35fr) minmax(300px,.72fr)!important;align-items:center!important;gap:clamp(28px,4vw,60px)!important}\n#top .hero-main{max-width:760px!important}\n.panel--hero h1{max-width:780px!important;font-size:clamp(44px,5.15vw,76px)!important;line-height:1.04!important}\n.panel--hero .sub{max-width:560px!important;margin:22px 0 28px!important}\n#top .hero-proof{width:100%!important;max-width:390px!important;justify-self:end!important;margin:0!important;padding:22px!important}\n#top .hero-proof-grid{gap:14px 18px!important}\n#top .hero-proof-item strong{font-size:clamp(23px,2.2vw,31px)!important}\n#top .btn-row{gap:10px!important}\n#top .btn-row .btn{min-height:44px!important;padding:12px 19px!important;font-size:10px!important;letter-spacing:.07em!important}\n.sec-head{margin-bottom:30px!important}\n.stats{gap:16px!important}.stat{padding:24px 16px!important}\n.svc-grid,.steps,.guar-grid,.city-grid{gap:16px!important}\n.svc,.step,.guar,.city{padding:26px 22px!important}\n.about{gap:38px!important}.about-card{padding:30px 26px!important}\n.contact-grid{gap:32px!important}.call-block{padding:30px 24px!important}\n#lead .lead-shell{gap:30px!important}\n.car-slide img{height:clamp(220px,25vw,340px)!important}\n.rev-card{padding:24px!important}\n#header .nav{height:68px!important}\n@media(max-width:1100px){\n .wrap{width:min(100% - 48px,1000px)!important}\n #top .hero-layout{grid-template-columns:minmax(0,1.15fr) minmax(270px,.8fr)!important;gap:26px!important}\n .panel--hero h1{font-size:clamp(42px,5.5vw,64px)!important}\n #menu{position:fixed!important;top:auto!important;left:0!important;right:0!important;bottom:0!important;width:100%!important;height:auto!important;max-height:82vh!important;display:flex!important;flex-direction:column!important;align-items:stretch!important;justify-content:flex-start!important;gap:4px!important;padding:12px 24px calc(22px + env(safe-area-inset-bottom))!important;background:#f6f4f0!important;border:1px solid rgba(54,52,50,.12)!important;border-radius:24px 24px 0 0!important;box-shadow:0 -18px 50px rgba(54,52,50,.16)!important;transform:translateY(105%)!important;transition:transform .4s var(--ep-ease)!important;overflow-y:auto!important;opacity:1!important;visibility:visible!important;z-index:205!important}\n #menu.open{transform:translateY(0)!important}\n #menu a{display:flex!important;min-height:46px!important;padding:11px 8px!important;border-bottom:1px solid rgba(54,52,50,.09)!important;color:#18181b!important;font:600 15px/1.3 'DM Sans',sans-serif!important}\n #menu a:after{display:none!important}\n #menu .sheet-handle{display:flex!important;justify-content:center!important;padding:4px 0 10px!important}\n #menu .sheet-handle span{width:42px!important;height:4px!important;border-radius:9px!important;background:#C8CEC8!important}\n #header .burger{display:block!important}\n #header .header-call,#header .header-messengers{display:none!important}\n #header .nav{height:68px!important}\n}\n@media(max-width:760px){\n .wrap{width:calc(100% - 40px)!important}\n .panel{padding:44px 0!important}\n .panel--hero{min-height:auto!important;min-height:100svh!important}\n .panel--hero .wrap{min-height:min(760px,100svh)!important;padding-top:94px!important;padding-bottom:66px!important;align-items:center!important}\n #top .hero-layout{display:flex!important;flex-direction:column!important;align-items:stretch!important;gap:22px!important}\n #top .hero-main{max-width:100%!important}\n .panel--hero h1{max-width:650px!important;font-size:clamp(38px,8.5vw,58px)!important;line-height:1.04!important}\n .panel--hero .eyebrow{font-size:9px!important;letter-spacing:.13em!important;margin-bottom:14px!important}\n .panel--hero .sub{font-size:15px!important;line-height:1.6!important;margin:16px 0 20px!important;max-width:540px!important}\n #top .hero-proof{max-width:100%!important;justify-self:stretch!important;padding:17px 18px!important;border-radius:17px!important}\n #top .hero-proof-label{font-size:9px!important;margin-bottom:12px!important}\n #top .hero-proof-grid{grid-template-columns:repeat(4,minmax(0,1fr))!important;gap:10px!important}\n #top .hero-proof-item strong{font-size:clamp(19px,4.6vw,25px)!important}\n #top .hero-proof-item span{font-size:9px!important}\n #top .hero-proof-link{margin-top:12px!important;padding-top:10px!important}\n #top .btn-row{display:grid!important;grid-template-columns:1fr 1fr!important;gap:9px!important}\n #top .btn-row .btn{width:100%!important;min-height:44px!important;padding:11px 12px!important;font-size:9px!important;white-space:normal!important;text-align:center!important}\n #top .btn-row .btn:first-child{grid-column:1/-1!important}\n .panel--hero .scroll-cue{display:none!important}\n .sec-head{margin-bottom:24px!important}\n .sec-head h2,.about-body h2,.panel h2{font-size:clamp(29px,7vw,40px)!important}\n .stats{grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:12px!important}\n .stat{padding:19px 12px!important}.stat .num{font-size:36px!important}\n .svc-grid,.steps,.guar-grid,.city-grid{grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:12px!important}\n .svc,.step,.guar,.city{padding:20px 16px!important}\n .svc h3,.step h3{font-size:18px!important}\n .svc p,.step p,.guar p,.city p{font-size:12.5px!important;line-height:1.6!important}\n .about{grid-template-columns:1fr!important;gap:22px!important}\n .features{grid-template-columns:1fr 1fr!important;gap:10px!important}\n .contact-grid{grid-template-columns:1fr!important;gap:22px!important}\n #lead .lead-shell{grid-template-columns:1fr!important;padding:18px!important;gap:20px!important}\n .car-slide{width:min(82vw,360px)!important}.car-slide img{height:220px!important}\n .rev-card{width:min(88vw,440px)!important;padding:19px!important}\n .call-block{padding:24px 18px!important}\n .section-rail{display:none!important}\n #header .nav{height:64px!important}\n #header .brand-ava{width:38px!important;height:38px!important}\n #header .logo .brand-txt .name{font-size:20px!important}\n #header .logo .brand-txt .sub{font-size:8px!important;letter-spacing:.09em!important;max-width:58vw!important}\n}\n@media(max-width:480px){\n .wrap{width:calc(100% - 32px)!important}\n .panel{padding:38px 0!important}\n .panel--hero .wrap{padding-top:88px!important;padding-bottom:48px!important}\n .panel--hero h1{font-size:clamp(34px,9vw,44px)!important}\n #top .hero-proof-grid{grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:12px!important}\n #top .hero-proof-item strong{font-size:24px!important}\n #top .hero-proof-item span{font-size:10px!important}\n #top .btn-row{grid-template-columns:1fr!important}\n #top .btn-row .btn:first-child{grid-column:auto!important}\n #top .btn-row .btn{min-height:46px!important;font-size:10px!important}\n .svc-grid,.steps,.guar-grid,.city-grid{grid-template-columns:1fr!important}\n .features{grid-template-columns:1fr!important}\n .stats{gap:10px!important}\n .stat{padding:17px 10px!important}\n .stat .num{font-size:32px!important}\n .sec-head h2,.about-body h2,.panel h2{font-size:30px!important}\n .sec-head p{font-size:13px!important}\n .about-card{padding:24px 18px!important}\n .rev-card{width:calc(100vw - 32px)!important}\n .car-slide{width:calc(100vw - 44px)!important}\n #header .logo{gap:9px!important}\n #header .logo .brand-txt .name{font-size:18px!important}\n #header .logo .brand-txt .sub{font-size:7px!important;letter-spacing:.07em!important}\n}\n@media(max-width:360px){\n .wrap{width:calc(100% - 28px)!important}\n .panel--hero h1{font-size:35px!important}\n #top .hero-proof{padding:14px!important}\n #top .hero-proof-item strong{font-size:21px!important}\n #header .logo .brand-txt .name{font-size:16px!important}\n #header .logo .brand-txt .sub{font-size:6.5px!important}\n}\n\n/* Integrated editorial layout refinements */\n.wrap{width:min(calc(100% - 64px),1280px)!important;margin-inline:auto!important}\n.panel:not(.panel--hero)>.wrap>.content{width:100%;max-width:100%}\n.panel:not(.panel--hero) .sec-head h2{max-width:760px;margin-inline:auto}\n.panel:not(.panel--hero) .sec-head p{max-width:620px;margin:14px auto 0;line-height:1.7}\n#about .about{display:grid;grid-template-columns:minmax(250px,.72fr) minmax(0,1.28fr);align-items:center;gap:clamp(32px,6vw,88px)}\n#about .about-card{max-width:390px;width:100%;margin-inline:auto}\n#about .about-body{max-width:680px}\n#about .features{gap:10px 24px}\n#works .carousel{max-width:1120px;margin-inline:auto}\n#works .car-track{align-items:stretch}\n#services .svc-grid,.svc-grid{align-items:stretch}\n.svc,.step,.guar,.city{min-width:0}\n.svc h3,.step h3,.guar h3{line-height:1.22;text-wrap:balance}\n.svc p,.step p,.guar p,.city p{line-height:1.65}\n#process .steps{align-items:stretch}\n#contacts .contact-grid{align-items:start}\n#contacts .call-block{min-width:0}\n#lead .lead-shell{align-items:center}\n#quiz .project-quiz{max-width:820px}\n#header .nav{display:flex;align-items:center;gap:clamp(14px,2vw,28px)}\n#header .logo{flex:0 1 auto;min-width:0}\n#header .header-call{white-space:nowrap}\n#header .header-messengers{flex:0 0 auto}\nhtml{scroll-padding-top:82px}\n@media(max-width:1100px){\n .wrap{width:calc(100% - 48px)!important}\n #about .about{gap:30px}\n .panel{padding-top:64px!important;padding-bottom:64px!important}\n}\n@media(max-width:760px){\n .wrap{width:calc(100% - 40px)!important}\n .panel{padding-top:46px!important;padding-bottom:46px!important}\n #about .about{grid-template-columns:minmax(0,1fr);gap:22px}\n #about .about-card{max-width:460px}\n #about .about-body{max-width:none}\n #works .car-slide img{height:clamp(205px,58vw,290px)!important}\n #header .nav{gap:10px}\n #header .logo{max-width:calc(100% - 58px)}\n #header .brand-txt{min-width:0}\n #header .brand-txt .name,#header .brand-txt .sub{overflow:hidden;text-overflow:ellipsis}\n}\n@media(max-width:480px){\n .wrap{width:calc(100% - 32px)!important}\n .panel{padding-top:38px!important;padding-bottom:38px!important}\n .sec-head{margin-bottom:20px!important}\n #about .about-card{padding:20px 17px!important}\n #quiz .project-quiz{padding:18px!important;margin-top:22px!important}\n #works .car-slide img{height:220px!important}\n}\n@media(max-width:360px){\n .wrap{width:calc(100% - 28px)!important}\n .panel{padding-top:34px!important;padding-bottom:34px!important}\n .panel--hero h1{font-size:32px!important}\n}\n@media(prefers-reduced-motion:reduce){\n html{scroll-behavior:auto!important}\n *,*::before,*::after{animation-duration:.01ms!important;animation-iteration-count:1!important;transition-duration:.01ms!important;scroll-behavior:auto!important}\n}\n\n\n/* Unified site system — single palette, rhythm, grids and photo treatment */\n:root{\n --ep-bg:#18181b!important;\n --ep-paper:#1f2024!important;\n --ep-linen:#343b34!important;\n --ep-ink:#f6f4f0!important;\n --ep-white:#f6f4f0!important;\n --ep-muted:#a8a29a!important;\n --ep-gold:#9a948b!important;\n --ep-warm:#b8b2a9!important;\n --ep-line:rgba(232,235,224,.15)!important;\n --bg:#18181b!important;\n --text:#f6f4f0!important;\n --muted:#a8a29a!important;\n --gold:#9a948b!important;\n --gold-soft:#cfcac2!important;\n --gold-deep:#6e6a64!important;\n --line:rgba(232,235,224,.15)!important;\n}\nhtml,body{background:#18181b!important;color:#f6f4f0!important}\nbody{background-image:linear-gradient(180deg,#272d27 0%,#18181b 48%,#272d27 100%)!important}\n#header,#header.solid{\n height:76px!important;\n background:rgba(37,42,37,.96)!important;\n border-bottom:1px solid rgba(232,235,224,.14)!important;\n box-shadow:0 8px 28px rgba(0,0,0,.18)!important;\n backdrop-filter:blur(18px)!important;\n}\n#header .nav{\n width:min(calc(100% - 64px),1280px)!important;\n max-width:1280px!important;\n height:76px!important;\n display:flex!important;\n align-items:center!important;\n justify-content:space-between!important;\n gap:clamp(14px,2vw,28px)!important;\n position:relative!important;\n}\n#header .logo{\n flex:0 1 270px!important;\n min-width:190px!important;\n max-width:270px!important;\n margin:0!important;\n}\n#header .logo .name{\n color:#f6f4f0!important;\n -webkit-text-fill-color:#f6f4f0!important;\n background:none!important;\n}\n#header .logo .sub{color:#aeb9ae!important}\n#header .header-call{\n position:static!important;\n transform:none!important;\n margin-left:auto!important;\n display:inline-flex!important;\n flex:0 0 auto!important;\n align-items:center!important;\n gap:9px!important;\n white-space:nowrap!important;\n color:#e7eae2!important;\n}\n#header .header-messengers{\n position:static!important;\n transform:none!important;\n display:flex!important;\n flex:0 0 auto!important;\n align-items:center!important;\n gap:8px!important;\n}\n#header .header-messengers>a{\n width:38px!important;height:38px!important;\n display:grid!important;place-items:center!important;\n border:1px solid rgba(232,235,224,.16)!important;\n border-radius:50%!important;\n background:rgba(255,255,255,.055)!important;\n color:#e7eae2!important;\n}\n#menu{\n position:fixed!important;\n top:0!important;\n left:52.5%!important;\n right:auto!important;\n transform:translateX(-50%)!important;\n width:max-content!important;\n max-width:calc(100vw - 610px)!important;\n height:76px!important;\n display:flex!important;\n align-items:center!important;\n justify-content:center!important;\n gap:clamp(8px,.82vw,14px)!important;\n margin:0!important;\n padding:0!important;\n}\n#menu li{flex:0 0 auto!important}\n#menu a{\n color:#dce1d8!important;\n font-size:clamp(10px,.72vw,12px)!important;\n line-height:1.2!important;\n letter-spacing:0!important;\n white-space:nowrap!important;\n}\n#menu a:hover,#menu a.active{color:#cfcac2!important}\n#menu a.active:after{background:linear-gradient(90deg,transparent,#9a948b,transparent)!important}\n#header .header-call svg,#header .header-messengers>a svg{color:#cfcac2!important}\n.panel:not(.panel--hero),\n.panel:not(.panel--hero):nth-of-type(even),\n.panel:not(.panel--hero):nth-of-type(odd){\n position:relative!important;\n min-height:0!important;\n padding-top:clamp(68px,7vw,100px)!important;\n padding-bottom:clamp(68px,7vw,100px)!important;\n background:#18181b!important;\n color:#f6f4f0!important;\n}\n.panel:not(.panel--hero)>.bg{\n display:block!important;\n position:absolute!important;\n inset:0!important;\n z-index:0!important;\n opacity:1!important;\n filter:saturate(.82) brightness(.88)!important;\n background-size:cover!important;\n background-position:center center!important;\n background-repeat:no-repeat!important;\n pointer-events:none!important;\n}\n.panel:not(.panel--hero)>.bg:after{\n content:\"\"!important;\n position:absolute!important;\n inset:0!important;\n background:\n  linear-gradient(90deg,rgba(19,24,20,.78) 0%,rgba(19,24,20,.59) 48%,rgba(19,24,20,.72) 100%),\n  linear-gradient(180deg,rgba(19,24,20,.16),rgba(19,24,20,.38))!important;\n}\n.panel:not(.panel--hero)>.wrap{\n position:relative!important;\n z-index:2!important;\n width:100%!important;\n max-width:1280px!important;\n margin-inline:auto!important;\n padding-inline:clamp(20px,3.8vw,48px)!important;\n}\n.panel:not(.panel--hero)>.wrap>.content{\n position:relative!important;\n z-index:2!important;\n width:100%!important;\n max-width:100%!important;\n margin-inline:auto!important;\n}\n.panel:not(.panel--hero) .sec-head{\n width:100%!important;\n max-width:760px!important;\n margin:0 auto clamp(30px,3.6vw,46px)!important;\n text-align:center!important;\n}\n.panel:not(.panel--hero) .sec-head h2,\n.panel:not(.panel--hero) h2,\n.panel:not(.panel--hero) .about-body h2,\n.panel:not(.panel--hero) .contact-info h2{\n color:#f6f4f0!important;\n -webkit-text-fill-color:#f6f4f0!important;\n background:none!important;\n text-shadow:none!important;\n line-height:1.12!important;\n text-wrap:balance;\n}\n.panel:not(.panel--hero) .sec-head p,\n.panel:not(.panel--hero) .sub,\n.panel:not(.panel--hero) .section-note,\n.panel:not(.panel--hero) .about-body p,\n.panel:not(.panel--hero) .contact-info>p,\n.panel:not(.panel--hero) .features li{\n color:rgba(240,238,231,.78)!important;\n}\n.panel:not(.panel--hero) .kicker,\n.panel:not(.panel--hero) .sec-head .kicker,\n.panel:not(.panel--hero) .about-body .kicker{\n color:#cfcac2!important;\n}\n.panel:not(.panel--hero) .stats,\n.panel:not(.panel--hero) .svc-grid,\n.panel:not(.panel--hero) .steps,\n.panel:not(.panel--hero) .guar-grid,\n.panel:not(.panel--hero) .city-grid{\n align-items:stretch!important;\n}\n.stats{\n display:grid!important;\n grid-template-columns:repeat(4,minmax(0,1fr))!important;\n gap:18px!important;\n}\n.svc-grid{\n display:grid!important;\n grid-template-columns:repeat(3,minmax(0,1fr))!important;\n gap:20px!important;\n}\n.steps{\n display:grid!important;\n grid-template-columns:repeat(3,minmax(0,1fr))!important;\n gap:20px!important;\n}\n.guar-grid{\n display:grid!important;\n grid-template-columns:repeat(4,minmax(0,1fr))!important;\n gap:18px!important;\n}\n.city-grid{\n display:grid!important;\n grid-template-columns:repeat(3,minmax(0,1fr))!important;\n gap:18px!important;\n}\n.about{\n display:grid!important;\n grid-template-columns:minmax(250px,.78fr) minmax(0,1.22fr)!important;\n align-items:center!important;\n gap:clamp(28px,5vw,68px)!important;\n}\n.contact-grid{\n display:grid!important;\n grid-template-columns:repeat(2,minmax(0,1fr))!important;\n align-items:start!important;\n gap:clamp(28px,5vw,64px)!important;\n}\n.stat,.svc,.step,.guar,.city,.about-card,.rev-card,.call-block{\n box-sizing:border-box!important;\n border:1px solid rgba(232,235,224,.16)!important;\n border-radius:20px!important;\n background:linear-gradient(145deg,rgba(49,57,50,.92),rgba(37,44,38,.94))!important;\n box-shadow:0 16px 38px rgba(0,0,0,.16)!important;\n color:#f6f4f0!important;\n}\n.stat,.svc,.step,.guar,.city{\n height:100%!important;\n min-width:0!important;\n}\n.stat{\n min-height:158px!important;\n padding:26px 20px!important;\n display:flex!important;\n flex-direction:column!important;\n align-items:center!important;\n justify-content:center!important;\n gap:8px!important;\n text-align:center!important;\n}\n.svc,.step,.guar,.city{\n min-height:220px!important;\n padding:clamp(22px,2.3vw,30px)!important;\n display:flex!important;\n flex-direction:column!important;\n align-items:flex-start!important;\n}\n.about-card{height:100%!important;padding:clamp(22px,2.4vw,32px)!important}\n.rev-card{\n min-height:250px!important;\n padding:clamp(22px,2.4vw,30px)!important;\n}\n.call-block{padding:clamp(22px,2.4vw,32px)!important}\n.stat .num{\n color:#cfcac2!important;\n background:none!important;\n -webkit-background-clip:initial!important;\n -webkit-text-fill-color:#cfcac2!important;\n filter:none!important;\n}\n.stat .lbl,.panel:not(.panel--hero) .stat .lbl{color:#a8a29a!important}\n.about-card h3,.svc h3,.step h3,.guar h3,.city h3,.rev-card h3{\n color:#f6f4f0!important;\n line-height:1.25!important;\n}\n.about-card p,.svc p,.step p,.guar p,.city p,.rev-card p{\n color:rgba(240,238,231,.76)!important;\n}\n.car-slide{\n overflow:hidden!important;\n border:1px solid rgba(232,235,224,.18)!important;\n border-radius:20px!important;\n background:#1f2024!important;\n box-shadow:0 16px 38px rgba(0,0,0,.2)!important;\n}\n.car-slide img{display:block!important;width:100%!important;object-fit:cover!important}\n.project-quiz,#lead .lead-shell{\n background:linear-gradient(145deg,rgba(49,57,50,.97),rgba(37,44,38,.98))!important;\n border:1px solid rgba(232,235,224,.17)!important;\n border-radius:22px!important;\n box-shadow:0 18px 48px rgba(0,0,0,.2)!important;\n color:#f6f4f0!important;\n}\n#quiz .quiz-field>span,#quiz .quiz-field legend,#quiz .quiz-step-label,\n#lead .lead-copy h2,#lead .lead-copy p,#lead .site-lead-form label>span,\n#lead .lead-simple-kicker b,#lead .lead-simple-choice>span{\n color:#edf0e9!important;\n}\n#quiz input:not([type=radio]),#quiz textarea,#quiz select,#quiz .quiz-select-trigger,\n#lead input,#lead textarea,#lead select{\n background:#202720!important;\n color:#f6f4f0!important;\n border:1px solid rgba(232,235,224,.2)!important;\n border-radius:12px!important;\n box-shadow:none!important;\n}\n#quiz input::placeholder,#quiz textarea::placeholder,#lead input::placeholder,#lead textarea::placeholder{color:#98a397!important}\n#quiz .quiz-options label span,#quiz .quiz-controls button,#lead .choice{\n background:#303930!important;\n color:#e9ede5!important;\n border:1px solid rgba(232,235,224,.18)!important;\n border-radius:12px!important;\n}\n#quiz .quiz-options input:checked+span,#lead .choice.is-selected,#lead .choice[aria-pressed=true]{\n background:rgba(24,24,27,.2)!important;\n border-color:#9a948b!important;\n color:#f6f4f0!important;\n}\n#quiz .quiz-select-options{background:#303930!important;border:1px solid rgba(232,235,224,.18)!important}\n#quiz .quiz-select-option{color:#e9ede5!important}\n#quiz .quiz-select-option:hover,#quiz .quiz-select-option[aria-selected=true]{background:rgba(24,24,27,.18)!important;color:#fff!important}\n#quiz .quiz-consent,#lead .lead-legal-links a,#lead .lead-consent span,#lead .lead-note{color:#a8a29a!important}\n#quiz #quizNext,#quiz #quizSubmit,.btn-solid,.panel .btn-solid{\n background:#78958a!important;\n border-color:#78958a!important;\n color:#fff!important;\n box-shadow:0 9px 24px rgba(0,0,0,.18)!important;\n}\n#quiz #quizNext:hover,#quiz #quizSubmit:hover,.btn-solid:hover,.panel .btn-solid:hover{\n background:#6e6a64!important;border-color:#6e6a64!important;\n}\n.panel:not(.panel--hero) .btn-line{\n background:rgba(255,255,255,.035)!important;\n color:#edf0e9!important;\n border-color:rgba(232,235,224,.36)!important;\n}\nfooter,.footer{\n background:#202620!important;\n color:#a8a29a!important;\n border-top:1px solid rgba(232,235,224,.14)!important;\n}\nfooter a,.footer a{color:#e7ebe3!important}\n@media(max-width:1250px){\n #header .nav{width:calc(100% - 40px)!important}\n #header .header-call,#header .header-messengers{display:none!important}\n #menu{max-width:calc(100vw - 280px)!important;gap:clamp(7px,.8vw,12px)!important}\n #menu a{font-size:10px!important}\n .stats,.guar-grid{grid-template-columns:repeat(2,minmax(0,1fr))!important}\n .svc-grid,.steps,.city-grid{grid-template-columns:repeat(2,minmax(0,1fr))!important}\n}\n@media(max-width:1050px){\n #header .header-call,#header .header-messengers{display:none!important}\n #menu{max-width:calc(100vw - 260px)!important}\n}\n@media(max-width:860px){\n #header,#header.solid{height:68px!important}\n #header .nav{height:68px!important;width:calc(100% - 36px)!important}\n #header .logo{max-width:calc(100% - 64px)!important}\n #header .burger{display:block!important;margin-left:auto!important}\n #menu{\n  position:fixed!important;\n  top:auto!important;\n  left:0!important;\n  right:0!important;\n  bottom:0!important;\n  transform:translateY(105%)!important;\n  width:100%!important;\n  max-width:none!important;\n  height:auto!important;\n  display:flex!important;\n  flex-direction:column!important;\n  align-items:stretch!important;\n  gap:4px!important;\n  padding:18px 20px calc(22px + env(safe-area-inset-bottom))!important;\n  background:#293129!important;\n  border:1px solid rgba(232,235,224,.16)!important;\n  border-radius:22px 22px 0 0!important;\n  box-shadow:0 -18px 50px rgba(0,0,0,.36)!important;\n }\n #menu.open{transform:translateY(0)!important}\n #menu a{color:#e7ebe3!important;font-size:15px!important}\n #menu .sheet-handle span{background:#9a948b!important}\n .panel:not(.panel--hero){padding-top:62px!important;padding-bottom:62px!important}\n .about,.contact-grid{grid-template-columns:1fr!important;gap:24px!important}\n .stats{grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:12px!important}\n .svc-grid,.steps,.guar-grid,.city-grid{grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:14px!important}\n .stat{min-height:136px!important;padding:20px 14px!important}\n .svc,.step,.guar,.city{min-height:190px!important;padding:20px!important}\n .rev-card{padding:22px!important}\n}\n@media(max-width:600px){\n .panel:not(.panel--hero){padding-top:54px!important;padding-bottom:54px!important}\n .panel:not(.panel--hero)>.wrap{padding-inline:18px!important}\n .svc-grid,.steps,.guar-grid,.city-grid{grid-template-columns:1fr!important}\n .svc,.step,.guar,.city{min-height:0!important}\n .about-card,.call-block,.rev-card{border-radius:17px!important}\n .sec-head{margin-bottom:26px!important}\n .stat{min-height:124px!important}\n}\n@media(prefers-reduced-motion:reduce){.panel,.stat,.svc,.step,.guar,.city,.about-card,.rev-card,.call-block,.car-slide{transition:none!important}}\n/* FINAL PUBLIC PAGE OVERRIDES — real kitchen photography, unified copy typography and surfaces */\n:root{\n --ep-bg:#18181b!important;--ep-paper:#1f2024!important;--ep-ink:#f6f4f0!important;\n --ep-muted:#a8a29a!important;--ep-line:rgba(232,235,224,.16)!important;\n --ep-accent:#9a948b!important;--ep-font:'Manrope',Arial,sans-serif!important;\n}\nhtml,body{background:#18181b!important;color:#f6f4f0!important;font-family:var(--ep-font)!important}\nbody,body *:not(svg):not(path):not(i):not(.icon){font-family:var(--ep-font)!important}\nh1,h2,h3,h4,h5,h6{font-family:var(--ep-font)!important;font-weight:600!important;letter-spacing:-.035em!important}\np,li,a,button,label,input,textarea,select,small,strong,span{font-family:var(--ep-font)!important}\n.panel:not(.panel--hero),#about,#process,.local-seo-panel,#lead,#quiz,#contacts{\n background:#18181b!important;color:var(--ep-ink)!important;\n}\n.panel:not(.panel--hero)>.bg,.panel--dark>.bg,\n#about>.bg,#process>.bg,.local-seo-panel>.bg,\n#lead>.bg,#quiz>.bg,#contacts>.bg{\n display:block!important;position:absolute!important;inset:0!important;z-index:0!important;\n opacity:1!important;visibility:visible!important;filter:saturate(.82) brightness(.66)!important;\n background-size:cover!important;background-position:center center!important;background-repeat:no-repeat!important;\n pointer-events:none!important;\n}\n.panel:not(.panel--hero)>.bg:after,.panel--dark>.bg:after,\n#about>.bg:after,#process>.bg:after,.local-seo-panel>.bg:after,\n#lead>.bg:after,#quiz>.bg:after,#contacts>.bg:after{\n content:\"\"!important;position:absolute!important;inset:0!important;display:block!important;\n background:linear-gradient(90deg,rgba(20,25,21,.84),rgba(20,25,21,.68) 52%,rgba(20,25,21,.82))!important;\n}\n.panel:not(.panel--hero)>.wrap,.panel:not(.panel--hero)>.content,\n#about>.wrap,#process>.wrap,.local-seo-panel>.wrap,\n#lead>.wrap,#quiz>.wrap,#contacts>.wrap{position:relative!important;z-index:2!important}\n.panel:not(.panel--hero) h2,.panel:not(.panel--hero) h3,\n.panel:not(.panel--hero) .sec-head h2,.panel:not(.panel--hero) .about-body h2,\n#about h2,#process h2,#lead h2,#quiz h2,#contacts h2{\n color:#f6f4f0!important;-webkit-text-fill-color:#f6f4f0!important;background:none!important;\n}\n.panel:not(.panel--hero) p,.panel:not(.panel--hero) .sub,\n.panel:not(.panel--hero) .sec-head p,.panel:not(.panel--hero) .section-note,\n.panel:not(.panel--hero) .about-body p,#lead p,#quiz p,#contacts p{color:#a8a29a!important}\n.panel .kicker,.panel .eyebrow,.sec-head .kicker,.about-body .kicker{color:#a9c1b5!important;-webkit-text-fill-color:#a9c1b5!important}\n.stat,.svc,.guar,.step,.about-card,.rev-card,.car-slide,.empty,.city,.call-block,\n#lead .lead-shell,#quiz .project-quiz{\n background:rgba(43,51,44,.94)!important;color:#f6f4f0!important;\n border:1px solid rgba(232,235,224,.17)!important;border-radius:16px!important;\n box-shadow:0 14px 36px rgba(0,0,0,.2)!important;backdrop-filter:blur(8px)!important;\n}\n.stat .num,.step .n{color:#cfcac2!important;-webkit-text-fill-color:#cfcac2!important;background:none!important}\n.stat .lbl,.svc p,.guar p,.step p,.rev-sub,.rev-text,.about-card p,.features li,.city p{color:#a8a29a!important}\n.stat h3,.svc h3,.guar h3,.step h3,.rev-name,.about-card h3,.city h3{color:#f6f4f0!important}\n#header,#header.solid{background:rgba(35,41,36,.96)!important;color:#f6f4f0!important;border-bottom:1px solid var(--ep-line)!important;box-shadow:0 8px 26px rgba(0,0,0,.18)!important;backdrop-filter:blur(18px)!important}\n#header a,#menu a,#header .header-call{color:#e8ebe4!important}\n#menu{background:#18181b!important}\n#menu a.active,#menu a:hover{color:#a9c1b5!important}\n#header .header-messengers>a{background:#1f2024!important;border:1px solid var(--ep-line)!important;color:#f6f4f0!important}\nfooter,.footer{background:#202620!important;color:#a8a29a!important;border-top:1px solid var(--ep-line)!important}\nfooter a,.footer a,footer .flogo{color:#e8ebe4!important}\n#lead .lead-copy h2,#lead .lead-copy p,#lead .site-lead-form label>span,\n#lead .lead-simple-kicker b,#lead .lead-simple-choice>span,\n#quiz .quiz-field>span,#quiz .quiz-field legend,#quiz .quiz-step-label{color:#f6f4f0!important}\n#lead input,#lead textarea,#lead select,#quiz input:not([type=radio]),#quiz textarea,#quiz select,#quiz .quiz-select-trigger{\n background:#222922!important;color:#f6f4f0!important;border:1px solid var(--ep-line)!important;\n border-radius:9px!important;box-shadow:none!important;font:500 14px/1.5 var(--ep-font)!important;\n}\n#lead input::placeholder,#lead textarea::placeholder,#quiz input::placeholder,#quiz textarea::placeholder{color:#a0a99f!important}\n#lead .choice,#quiz .quiz-options label span,#quiz .quiz-controls button,#quiz .quiz-select-options{\n background:#1f2024!important;color:#f6f4f0!important;border:1px solid var(--ep-line)!important;\n}\n#lead .choice.is-selected,#lead .choice[aria-pressed=true],#quiz .quiz-options input:checked+span,\n#quiz .quiz-select-option:hover,#quiz .quiz-select-option[aria-selected=true]{\n background:rgba(24,24,27,.2)!important;border-color:#9a948b!important;color:#fff!important;\n}\n#quiz .quiz-select-option{color:#f6f4f0!important}\n#quiz .quiz-consent,#lead .lead-legal-links a,#lead .lead-consent span,#lead .lead-note{color:#a8a29a!important}\n#quiz #quizNext,#quiz #quizSubmit{background:#829d91!important;color:#172019!important;border-color:#829d91!important}\n.btn,.panel .btn,.c-action,.site-lead-form .lead-submit,#quiz button,\n.quiz-messengers>a,.footer-contact-icons>a,.car-nav,.lb-nav,.lb-close,.cookie-bar .btn{\n font-family:var(--ep-font)!important;font-weight:650!important;letter-spacing:.01em!important;\n text-transform:none!important;box-shadow:none!important;transition:background .2s ease,border-color .2s ease,color .2s ease,transform .2s ease!important;\n}\n.btn,.panel .btn,.site-lead-form .lead-submit,#quiz button:not(.quiz-select-option),.cookie-bar .btn{\n min-height:46px!important;padding:12px 21px!important;border-radius:9px!important;\n border:1px solid rgba(24,24,27,.42)!important;font-size:13px!important;line-height:1.25!important;\n}\n.btn-solid,.panel .btn-solid,.site-lead-form .lead-submit,#quiz #quizNext,#quiz #quizSubmit,.cookie-bar .btn{\n background:#829d91!important;color:#172019!important;border-color:#829d91!important;\n}\n.btn-solid:hover,.panel .btn-solid:hover,.site-lead-form .lead-submit:hover,#quiz #quizNext:hover,#quiz #quizSubmit:hover,.cookie-bar .btn:hover{\n background:#a0b7aa!important;color:#172019!important;transform:translateY(-1px)!important;\n}\n.btn-line,.panel:not(.panel--hero) .btn-line{\n background:rgba(255,255,255,.035)!important;color:#f6f4f0!important;border:1px solid rgba(232,235,224,.34)!important;\n}\n.btn-line:hover,.panel:not(.panel--hero) .btn-line:hover{background:rgba(24,24,27,.14)!important;border-color:#9a948b!important;transform:translateY(-1px)!important}\n.c-action,.quiz-messengers>a,.footer-contact-icons>a,.car-nav,.lb-nav,.lb-close{\n background:#1f2024!important;color:#f6f4f0!important;border:1px solid var(--ep-line)!important;border-radius:9px!important;\n}\n.c-action.c-call{background:#829d91!important;color:#172019!important;border-color:#829d91!important}\n.car-nav:hover,.lb-nav:hover,.lb-close:hover{background:#829d91!important;color:#172019!important}\n.scroll-cue{color:#f6f4f0!important;font:700 10px/1.2 var(--ep-font)!important;letter-spacing:.16em!important;text-transform:uppercase!important}\n.scroll-cue span{color:inherit!important}\n.scroll-cue-arrow{color:#a9c1b5!important}\n.btn:focus-visible,button:focus-visible,a:focus-visible,input:focus-visible,textarea:focus-visible,select:focus-visible{outline:2px solid #9a948b!important;outline-offset:3px!important}\n@media(max-width:860px){#menu{background:#18181b!important}#menu a{color:#f6f4f0!important}}\n@media(max-width:600px){.panel:not(.panel--hero){padding-top:62px!important;padding-bottom:62px!important}.btn,.panel .btn,.site-lead-form .lead-submit,#quiz button:not(.quiz-select-option),.cookie-bar .btn{min-height:46px!important;padding:12px 16px!important;font-size:12px!important}}\n\n\n\n/* SITE-WIDE FINAL REPAIR: consistent photo sections, copy and typography */\n:root{--site-deep:#18181b!important;--site-deep-2:#18181b!important;--site-card:#1f2024!important;--site-ink:#f6f4f0!important;--site-muted:#a8a29a!important;--site-line:rgba(232,235,224,.16)!important;--site-accent:#9a948b!important}\nhtml,body{background:#18181b!important;color:#f6f4f0!important}\nbody{font-family:'Manrope',Arial,sans-serif!important}\nbody *:not(svg):not(path):not(i):not(.icon){font-family:'Manrope',Arial,sans-serif!important}\nh1,h2,h3,h4,h5,h6{font-family:'Manrope',Arial,sans-serif!important;font-weight:600!important;letter-spacing:-.025em!important}\n.panel:not(.panel--hero),.panel--dark,.panel--center,.project-quiz-panel,#about,#works,#reviews,#services,#process,#guarantees,#cities,#consult,#contacts,#quiz,.local-seo-panel{\n position:relative!important;background-color:#18181b!important;color:#f6f4f0!important;isolation:isolate!important\n}\n.panel--dark>.bg,.panel>.bg,#about>.bg,#works>.bg,#reviews>.bg,#services>.bg,#process>.bg,#guarantees>.bg,#cities>.bg,#consult>.bg,#contacts>.bg,#quiz>.bg{\n display:block!important;visibility:visible!important;opacity:1!important;position:absolute!important;inset:0!important;\n width:100%!important;height:100%!important;z-index:0!important;pointer-events:none!important;\n background-color:#18181b!important;background-size:cover!important;background-position:center center!important;background-repeat:no-repeat!important;\n filter:saturate(.78) brightness(.66)!important\n}\n.panel--dark>.bg:after,.panel>.bg:after{\n content:\"\"!important;display:block!important;position:absolute!important;inset:0!important;\n background:linear-gradient(90deg,rgba(20,25,21,.78),rgba(20,25,21,.62) 50%,rgba(20,25,21,.78))!important\n}\n.panel--dark>.wrap,.panel>.wrap,.panel>.content{position:relative!important;z-index:1!important}\n.panel:not(.panel--hero) .content,.panel:not(.panel--hero) .wrap{color:#f6f4f0!important}\n.panel:not(.panel--hero) h2,.panel:not(.panel--hero) h3,.panel:not(.panel--hero) .sec-head h2,.panel:not(.panel--hero) .about-body h2{color:#f6f4f0!important;-webkit-text-fill-color:#f6f4f0!important;background:none!important}\n.panel:not(.panel--hero) p,.panel:not(.panel--hero) .sub,.panel:not(.panel--hero) .sec-head p,.panel:not(.panel--hero) .about-body p,.panel:not(.panel--hero) li{color:#a8a29a!important}\n.panel:not(.panel--hero) .kicker,.panel:not(.panel--hero) .eyebrow{color:#a9c1b5!important;-webkit-text-fill-color:#a9c1b5!important}\n.stat,.svc,.step,.guar,.city,.about-card,.rev-card,.car-slide,.call-block,.lead-shell,.project-quiz{\n background:rgba(45,53,46,.94)!important;color:#f6f4f0!important;border:1px solid rgba(232,235,224,.16)!important;border-radius:15px!important;box-shadow:0 12px 30px rgba(0,0,0,.18)!important\n}\n.stat h3,.svc h3,.step h3,.guar h3,.city h3,.about-card h3,.rev-name{color:#f6f4f0!important}\n.stat p,.svc p,.step p,.guar p,.city p,.about-card p,.rev-text{color:#a8a29a!important}\n#header,#header.solid{background:rgba(35,41,36,.97)!important;color:#f6f4f0!important;border-bottom:1px solid var(--site-line)!important}\n#menu{background:#18181b!important}\n#menu a,#header a{color:#e8ebe4!important}\nfooter,.footer{background:#202620!important;color:#a8a29a!important}\nfooter a,.footer a{color:#e8ebe4!important}\n#lead,#quiz,#contacts{background-color:#18181b!important;color:#f6f4f0!important}\n#lead input,#lead textarea,#lead select,#quiz input:not([type=radio]),#quiz textarea,#quiz select,#quiz .quiz-select-trigger{background:#202620!important;color:#f6f4f0!important;border:1px solid var(--site-line)!important}\n.btn,.btn-solid,.btn-line,.car-nav,.lb-nav,.lb-close,.c-action,.site-lead-form button,#quiz button,.cookie-bar button{\n font-family:'Manrope',Arial,sans-serif!important;font-weight:650!important;text-transform:none!important;letter-spacing:.01em!important;border-radius:9px!important;box-shadow:none!important;transition:background .18s ease,border-color .18s ease,color .18s ease,transform .18s ease!important\n}\n.btn-solid,.site-lead-form button[type=submit],#quiz button[type=submit],#quiz #quizNext,#quiz #quizSubmit{background:#829d91!important;color:#172019!important;border:1px solid #829d91!important}\n.btn-line{background:rgba(255,255,255,.035)!important;color:#f6f4f0!important;border:1px solid rgba(232,235,224,.32)!important}\n.btn:hover,.car-nav:hover,.lb-nav:hover,.lb-close:hover,.c-action:hover{transform:translateY(-1px)!important}\n.scroll-cue{font-family:'Manrope',Arial,sans-serif!important;color:#e8ebe4!important;letter-spacing:.14em!important}\n.swipe-hint{font-family:'Manrope',Arial,sans-serif!important;color:#a8a29a!important;letter-spacing:.1em!important}\n@media(max-width:860px){#menu{background:#18181b!important}#menu a{color:#f6f4f0!important}}\n\n\n\n/* Refined, lighter photographic direction — no dark edge bands or heavy overlays. */\n:root{--site-deep:#1f2024!important;--site-deep-2:#26262a!important;--site-card:rgba(48,57,49,.78)!important;--site-ink:#f6f4f0!important;--site-muted:#b8b2a9!important;--site-accent:#a8a29a!important}\nhtml,body{background:#1f2024!important;color:#f6f4f0!important}\nbody{background:linear-gradient(180deg,#394039 0%,#1f2024 48%,#394039 100%)!important}\n.panel:not(.panel--hero),.panel:not(.panel--hero):nth-of-type(even),.panel:not(.panel--hero):nth-of-type(odd),#lead,#quiz,#contacts{background-color:#1f2024!important}\n.panel::before,.panel::after{display:none!important}\n.panel:not(.panel--hero)>.bg,.panel--dark>.bg,#about>.bg,#works>.bg,#reviews>.bg,#services>.bg,#process>.bg,#guarantees>.bg,#cities>.bg,#consult>.bg,#contacts>.bg,#quiz>.bg{opacity:1!important;filter:saturate(.9) brightness(.96)!important;background-position:center!important}\n.panel:not(.panel--hero)>.bg:after,.panel--dark>.bg:after,.panel>.bg:after{background:linear-gradient(90deg,rgba(31,37,32,.48),rgba(31,37,32,.30) 50%,rgba(31,37,32,.48))!important}\n.panel:not(.panel--hero) h2,.panel:not(.panel--hero) h3,.panel:not(.panel--hero) .sec-head h2{color:#f6f4f0!important}\n.panel:not(.panel--hero) p,.panel:not(.panel--hero) .sub,.panel:not(.panel--hero) li{color:#b8b2a9!important}\n.stat,.svc,.step,.guar,.city,.about-card,.rev-card,.call-block,.project-quiz,#lead .lead-shell{background:rgba(43,51,44,.78)!important;border:1px solid rgba(238,239,229,.13)!important;border-radius:18px!important;box-shadow:0 12px 30px rgba(0,0,0,.12)!important;backdrop-filter:blur(5px)!important;-webkit-backdrop-filter:blur(5px)!important}\n.panel--hero .hero-photo:after{background:linear-gradient(90deg,rgba(24,31,26,.58) 0%,rgba(24,31,26,.30) 56%,rgba(24,31,26,.10) 100%),linear-gradient(0deg,rgba(24,31,26,.22),transparent 44%)!important}\n.panel--hero .scroll-cue{left:50%!important;right:auto!important;bottom:30px!important;transform:translateX(-50%)!important;display:flex!important;align-items:center!important;justify-content:center!important;gap:10px!important;width:max-content!important;text-align:center!important}\n.panel--hero .scroll-cue-arrow{animation:ostCue 1.8s ease-in-out infinite}\n@keyframes ostCue{0%,100%{transform:translateY(0);opacity:.72}50%{transform:translateY(5px);opacity:1}}\nhtml.js .reveal:not(.in),html.js .rv:not(.in){opacity:0!important;transform:translate3d(0,16px,0)!important;transition:opacity .58s cubic-bezier(.2,.7,.2,1),transform .68s cubic-bezier(.2,.7,.2,1)!important;will-change:opacity,transform}\nhtml.js .reveal.in,html.js .rv.in{opacity:1!important;transform:translate3d(0,0,0)!important;will-change:auto}\n.btn,.quiz-controls button,.car-nav,.lb-nav,.lb-close,.c-action,.quiz-messengers>a,.footer-contact-icons>a,#menu a,.header-messengers>a{transition:transform .22s ease,background-color .22s ease,border-color .22s ease,color .22s ease,box-shadow .22s ease!important}\n@media(hover:hover) and (pointer:fine){.btn:hover,.quiz-controls button:hover,.car-nav:hover,.lb-nav:hover,.lb-close:hover,.c-action:hover,.quiz-messengers>a:hover,.footer-contact-icons>a:hover{transform:translateY(-2px)!important}.stat:hover,.svc:hover,.step:hover,.guar:hover,.city:hover,.about-card:hover,.rev-card:hover,.call-block:hover{transform:translateY(-3px)!important;border-color:rgba(24,24,27,.34)!important}.car-slide img{transition:transform .55s cubic-bezier(.2,.7,.2,1)!important}.car-slide:hover img{transform:scale(1.025)!important}}\n.quiz-step-label{display:flex!important;align-items:center!important;gap:13px!important;margin-bottom:22px!important}\n.quiz-step-label b{display:inline-flex!important;align-items:baseline!important;gap:4px!important;white-space:nowrap!important}\n.quiz-step-label b i{font-style:normal!important;font-size:10px!important;opacity:.62!important}\n.quiz-progress{overflow:hidden!important}\n.quiz-progress span{display:block!important;height:100%!important;transition:width .38s cubic-bezier(.2,.7,.2,1)!important}\n.quiz-step[hidden]{display:none!important}\n#quiz .quiz-controls{display:flex!important;align-items:center!important;justify-content:space-between!important;gap:12px!important;margin-top:24px!important}\n#quiz #quizNext,#quiz #quizSubmit{min-width:190px!important}\n@media(max-width:760px){.panel--hero .scroll-cue{display:flex!important;bottom:20px!important}.panel--hero .wrap{padding-bottom:86px!important}}\n@media(max-width:480px){.panel--hero .scroll-cue{bottom:15px!important;font-size:9px!important}.panel--hero .wrap{padding-bottom:82px!important}#quiz .quiz-controls{display:grid!important;grid-template-columns:1fr 1.5fr!important}#quiz #quizNext,#quiz #quizSubmit{min-width:0!important}}\n@media(prefers-reduced-motion:reduce){.js .reveal{opacity:1!important;transform:none!important;transition:none!important}.panel--hero .scroll-cue-arrow{animation:none!important}*,*::before,*::after{scroll-behavior:auto!important;transition-duration:.01ms!important;animation-duration:.01ms!important;animation-iteration-count:1!important}}\n</style>\n\n\n\n\n\n\n\n<style id=\"responsive-premium-polish\">\n/* Responsive premium layer — keeps CMS content and form contract intact */\n:root{--site-gutter:clamp(18px,4.2vw,76px);--site-max:1440px}\nhtml{scroll-behavior:smooth;scroll-padding-top:88px}\nbody{overflow-x:clip}\n.wrap{width:min(100% - 2*var(--site-gutter),var(--site-max));max-width:var(--site-max);padding-left:0;padding-right:0}\n.panel{min-height:min(100svh,980px);padding-block:clamp(88px,10vw,148px)}\n.panel .bg{inset:-8% 0}\n.scroll-cue{left:50%!important;right:auto!important;bottom:clamp(20px,3.2vh,38px)!important;transform:translateX(-50%)!important;width:max-content;max-width:calc(100% - 32px);text-align:center!important;z-index:20}\n.scroll-cue .line{margin-inline:auto!important}\n.gold-divider{width:min(100% - 2*var(--site-gutter),var(--site-max));margin-inline:auto;display:flex;align-items:center;gap:14px;opacity:.72}\n.gold-divider i{height:1px;flex:1;background:linear-gradient(90deg,transparent,rgba(181,156,136,.55))}\n.gold-divider b{display:block;width:6px;height:6px;border:1px solid #b8b2a9;transform:rotate(45deg);background:#18181b}\n#quiz{padding-block:clamp(76px,9vw,132px);background:#e9e3da!important;color:#18181b!important}\n#quiz>.bg{opacity:.16;filter:saturate(.65)}\n#quiz .wrap{position:relative;z-index:2}\n#quiz .content{width:100%;max-width:980px;margin-inline:auto}\n#quiz .sec-head{max-width:720px;margin:0 auto clamp(28px,4vw,48px);text-align:center}\n#quiz .sec-head h2{font-size:clamp(34px,5vw,62px);line-height:1.04;margin:12px 0 16px;color:#18181b}\n#quiz .sec-head p{max-width:620px;margin-inline:auto;color:#6e6962;line-height:1.75}\n#quiz .project-quiz{display:grid;gap:clamp(20px,3vw,34px);padding:clamp(22px,4.5vw,52px);background:linear-gradient(145deg,#f8f5ef,#e8e0d5);border:1px solid rgba(75,67,58,.15);border-radius:26px;box-shadow:0 28px 80px rgba(48,40,31,.13);color:#18181b}\n#quiz .quiz-progress{height:4px;border-radius:20px;background:rgba(54,52,50,.12);overflow:hidden}\n#quiz .quiz-progress span{display:block;height:100%;border-radius:20px;background:linear-gradient(90deg,#78958d,#18181b);transition:width .45s ease}\n#quiz .quiz-step{min-width:0;display:grid;gap:24px}\n#quiz .quiz-step[hidden]{display:none!important}\n#quiz .quiz-step-label{display:flex;align-items:center;gap:16px;padding-bottom:16px;border-bottom:1px solid rgba(54,52,50,.14)}\n#quiz .quiz-step-label>b{font:600 13px/1 Manrope,Arial,sans-serif;letter-spacing:.12em;color:#78958d}\n#quiz .quiz-step-label>b i{font-style:normal;color:#a49b90}\n#quiz .quiz-step-label>span{font-size:clamp(16px,2vw,20px);font-weight:600;color:#18181b}\n#quiz .quiz-field{display:grid;gap:11px;min-width:0;margin:0;padding:0;border:0}\n#quiz .quiz-field>span,#quiz .quiz-field legend{font-size:12px;font-weight:650;letter-spacing:.035em;color:#625d56}\n#quiz .quiz-field select,#quiz .quiz-field input:not([type=radio]),#quiz .quiz-field textarea{width:100%;min-height:54px;padding:14px 17px;border:1px solid rgba(54,52,50,.2)!important;border-radius:13px!important;background:#fbfaf7!important;color:#18181b!important;font-family:inherit;font-size:15px;font-weight:500;line-height:1.4;box-shadow:0 3px 12px rgba(54,52,50,.035)!important}\n#quiz .quiz-field select{appearance:none;-webkit-appearance:none;padding-right:48px;background-image:url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='16' height='16' viewBox='0 0 24 24' fill='none' stroke='%2378958d' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='m6 9 6 6 6-6'/%3E%3C/svg%3E\")!important;background-repeat:no-repeat!important;background-position:right 17px center!important}\n#quiz .quiz-field select:focus,#quiz .quiz-field input:focus,#quiz .quiz-field textarea:focus{outline:0!important;border-color:#78958d!important;box-shadow:0 0 0 4px rgba(120,149,141,.14)!important}\n#quiz .quiz-options{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}\n#quiz .quiz-options label{position:relative;display:flex;align-items:center;min-height:58px;padding:14px 16px;border:1px solid rgba(54,52,50,.16);border-radius:13px;background:rgba(255,255,255,.52);cursor:pointer;transition:border-color .2s,background .2s,transform .2s}\n#quiz .quiz-options label:hover{transform:translateY(-2px);border-color:#78958d;background:#fff}\n#quiz .quiz-options input{position:absolute;opacity:0;pointer-events:none}\n#quiz .quiz-options label:has(input:checked){border-color:#78958d;background:#e4eeea;box-shadow:inset 0 0 0 1px #78958d}\n#quiz .quiz-options label:has(input:checked) span{color:#365b55}\n#quiz .quiz-options label span{font-size:14px;font-weight:600;color:#494640}\n#quiz .quiz-actions{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}\n#quiz button,#quiz .btn{min-height:52px;border-radius:999px}\n#quiz .quiz-step-label,#quiz .quiz-field,#quiz .quiz-options{min-width:0}\n@media(min-width:1600px){.wrap{width:min(100% - 144px,1560px);max-width:1560px}.panel{padding-block:clamp(130px,9vw,180px)}}\n@media(min-width:1920px){.wrap{width:min(100% - 180px,1680px);max-width:1680px}.panel{min-height:min(100svh,1080px)}}\n@media(max-width:900px){.panel{min-height:auto;padding-block:100px}.panel#hero{min-height:100svh;padding-block:110px 100px}.wrap{width:calc(100% - 40px)}}\n@media(max-width:600px){:root{--site-gutter:18px}.wrap{width:calc(100% - 36px)}.panel{padding-block:76px}.panel#hero{min-height:100svh;padding-block:100px 100px}.scroll-cue{font-size:9px;letter-spacing:3px;bottom:18px!important}.gold-divider{gap:9px}#quiz{padding-block:76px}#quiz .project-quiz{padding:21px 17px;border-radius:19px;gap:22px}#quiz .quiz-options{grid-template-columns:1fr;gap:8px}#quiz .quiz-options label{min-height:54px}#quiz .quiz-step{gap:19px}#quiz .quiz-step-label{gap:11px}#quiz .sec-head{margin-bottom:26px}#quiz .sec-head h2{font-size:clamp(32px,9vw,43px)}}\n@media(max-width:380px){.wrap{width:calc(100% - 30px)}#quiz .project-quiz{padding:18px 14px}#quiz .quiz-options label{padding:12px 13px}}\n@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}*,*::before,*::after{animation-duration:.01ms!important;animation-iteration-count:1!important;transition-duration:.01ms!important;scroll-behavior:auto!important}}\n</style>\n\n\n\n</head>\n<body>\n\n<div class=\"progress\" id=\"progress\"></div>\n<div class=\"grain\" aria-hidden=\"true\"></div>\n<div class=\"orb orb-1\" aria-hidden=\"true\"></div>\n<div class=\"orb orb-2\" aria-hidden=\"true\"></div>\n<div class=\"orb orb-3\" aria-hidden=\"true\"></div>\n\n<header id=\"header\">\n  <div class=\"wrap nav\">\n    <a href=\"#top\" class=\"logo\" id=\"logo\">\n      <span class=\"brand-ava-w\">\n        <img class=\"brand-ava\" src=\"{{brand.logo_url}}\" width=\"46\" height=\"46\" alt=\"{{brand.name}}{{#if brand.sub}} — {{brand.sub}}{{/if}}\">\n      </span>\n      <span class=\"brand-txt\"><span class=\"name\">{{brand.name}}</span><span class=\"sub\">{{brand.sub}}</span></span>\n    </a>\n    <button class=\"burger\" id=\"burger\" type=\"button\" aria-controls=\"menu\" aria-expanded=\"false\" aria-label=\"Меню\"><span></span><span></span><span></span></button>\n    <a class=\"header-call\" href=\"tel:+79508465397\" aria-label=\"Позвонить в мастерскую: +7 950 846-53-97\">\n      <img class=\"contact-brand-icon contact-phone-icon\" src=\"https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTDQLB5jPDLsFN7lDIyML7pfoLD14VdD3o2uBXcCcLX6g&amp;s=10\" alt=\"\" width=\"22\" height=\"22\" loading=\"lazy\" decoding=\"async\"><span>+7 950 846-53-97</span>\n    </a>\n    <div class=\"header-messengers\" aria-label=\"Мессенджеры мастерской\">\n      \n      <a class=\"max-link\" href=\"{{#if brand.max}}{{brand.max}}{{else}}https://max.ru/u/f9LHodD0cOLkOe-0ry1E-iPN0dQsDrEfuWMpHG9UhcGpqwtMAgC0KlOlVmM{{/if}}\" target=\"_blank\" rel=\"noopener noreferrer\" aria-label=\"Написать в MAX\"><img class=\"max-mark\" src=\"https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSMjcyn3EjLZQPbqynA3RI8DJKygMgRWxAB_a3Jzl1mlA&s=10\" alt=\"\" width=\"20\" height=\"20\" loading=\"lazy\" decoding=\"async\"></a>\n      \n      \n    </div>\n  </div>\n</header>\n<ul class=\"menu\" id=\"menu\">\n  <li class=\"menu-top\"><span>Меню</span><button type=\"button\" class=\"menu-close\" aria-label=\"Закрыть меню\"><svg width=\"20\" height=\"20\" viewBox=\"0 0 20 20\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.7\" stroke-linecap=\"round\" aria-hidden=\"true\"><path d=\"M4 4L16 16M16 4L4 16\"/></svg></button></li>\n  <li><a href=\"#about\">О мастерской</a></li>\n  <li><a href=\"#works\">Работы</a></li>\n  <li><a href=\"#reviews\">Отзывы</a></li>\n  <li><a href=\"#services\">Услуги</a></li>\n  <li><a href=\"#process\">Как работаем</a></li>\n  <li><a href=\"#cities\">Города</a></li>\n  <li><a href=\"#contacts\">Контакты</a></li>\n  <li><a href=\"#consult\">Консультация</a></li>\n  <li><a href=\"#quiz\">Рассчитать проект</a></li>\n</ul>\n<div class=\"scrim\" id=\"scrim\"></div>\n<nav class=\"section-rail\" aria-label=\"Навигация по разделам\"><a href=\"#top\" aria-label=\"Главная\"></a><a href=\"#about\" aria-label=\"О мастерской\"></a><a href=\"#works\" aria-label=\"Работы\"></a><a href=\"#reviews\" aria-label=\"Отзывы\"></a><a href=\"#services\" aria-label=\"Услуги\"></a><a href=\"#process\" aria-label=\"Как работаем\"></a><a href=\"#cities\" aria-label=\"Города\"></a><a href=\"#contacts\" aria-label=\"Контакты\"></a><a href=\"#quiz\" aria-label=\"Рассчитать проект\"></a></nav>\n\n<section class=\"panel panel--hero\" id=\"top\"{{#if hero.watermark}} data-watermark=\"{{hero.watermark}}\"{{/if}}>\n  <div class=\"hero-photo\" aria-hidden=\"true\">{{#if hero.bg}}<img src=\"{{hero.bg}}\" data-fallback=\"https://sun9-49.vkuserphoto.ru/s/v1/ig2/54RqB_cEOPzF_Xj9-FdI8pIegVBTKXk1KqQ7UYCmZ6CO7lzkigXLPoiQurkUnKJRXvN60EnbppdZ61nbnwiuVh6I.jpg?quality=95&amp;as=1448x1086&amp;from=bu&amp;u=3cGCCyzcPcdydR6nNijaiupMvTquIwYh9wVg-sQITaM&amp;cs=1448x0\" alt=\"\" fetchpriority=\"high\" decoding=\"async\">{{else}}<img src=\"https://sun9-49.vkuserphoto.ru/s/v1/ig2/54RqB_cEOPzF_Xj9-FdI8pIegVBTKXk1KqQ7UYCmZ6CO7lzkigXLPoiQurkUnKJRXvN60EnbppdZ61nbnwiuVh6I.jpg?quality=95&as=1448x1086&from=bu&u=3cGCCyzcPcdydR6nNijaiupMvTquIwYh9wVg-sQITaM&cs=1448x0\" alt=\"\" fetchpriority=\"high\" decoding=\"async\">{{/if}}</div>\n  <div class=\"wrap hero-wrap\"><div class=\"hero-layout\">\n    <div class=\"content hero-main\">\n      <span class=\"eyebrow\">{{hero.eyebrow}}</span>\n      <h1 id=\"heroTitle\">{{hero.title_before}}{{#if hero.title_em}} <em class=\"shimmer\">{{hero.title_em}}</em>{{/if}}</h1>\n      <p class=\"sub\">{{hero.sub|nl2br}}</p>\n      <div class=\"btn-row\">\n        {{#if hero.btn1}}<a href=\"{{hero.btn1_href}}\" class=\"btn btn-solid\">{{hero.btn1}}</a>{{/if}}\n        {{#if hero.btn2}}<a href=\"{{hero.btn2_href}}\" class=\"btn btn-line\">{{hero.btn2}}</a>{{/if}}\n        <a href=\"#quiz\" class=\"btn btn-line hero-calc\">Рассчитать проект</a>\n      </div>\n    </div>\n    {{#if stats.items}}<aside class=\"hero-proof\" aria-label=\"О мастерской\">\n      <div class=\"hero-proof-label\">Кухни и корпусная мебель на заказ</div>\n      <div class=\"hero-proof-grid\">{{#each stats.items}}<div class=\"hero-proof-item\"><strong>{{this.prefix}}{{this.num}}{{this.decimal|decimal}}{{this.suffix}}</strong><span>{{this.label}}</span></div>{{/each}}</div>\n      <a class=\"hero-proof-link\" href=\"#about\">Познакомиться с мастерской <span aria-hidden=\"true\">↗</span></a>\n    </aside>{{/if}}\n  </div></div>\n  <div class=\"scroll-cue\" aria-label=\"Прокрутите страницу вниз\"><span>ЛИСТАЙТЕ ВНИЗ</span><i class=\"scroll-cue-arrow\" aria-hidden=\"true\">↓</i></div>\n</section>\n{{#if local_seo_current}}<section class=\"panel panel--center local-seo-panel\"><div class=\"wrap\"><div class=\"content\"><div class=\"kicker\">{{local_seo_current.name}}</div><h2>{{local_seo_current.title}}</h2><p class=\"sub\">{{local_seo_current.description}}</p><p class=\"local-seo-copy\">Кухни на заказ, корпусная мебель и решения по индивидуальным размерам для жителей {{local_seo_current.name}}. Свяжитесь с мастерской, чтобы обсудить задачу и договориться о замере.</p></div></div></section>{{/if}}\n\n<div class=\"gold-divider\"><i></i><b></b><i></i></div>\n\n{{!-- Цифры уже показаны в hero-proof: отдельную повторную секцию не выводим. --}}\n\n{{#if sections.about}}<section class=\"panel panel--dark\" id=\"about\">\n  <div class=\"bg\" style=\"background-image:url('{{{about.bg}}}')\"></div>\n  <div class=\"wrap\"><div class=\"content\">\n    <div class=\"about\">\n      <div class=\"about-card reveal\">\n        <div class=\"avatar\"><img src=\"{{about.photo}}\" width=\"130\" height=\"130\" loading=\"lazy\" decoding=\"async\" alt=\"{{about.name}}{{#if about.role}} — {{about.role}}{{/if}}\"></div>\n        <h3>{{about.name}}</h3>\n        <div class=\"role\">{{about.role}}</div>\n        <p class=\"about-ip-link\"><a class=\"consult-inline-link\" href=\"/ip\">Сведения об ИП руководителя ↗</a></p>\n        <div class=\"sep\"></div>\n        <p>{{{about.card_text|html}}}</p>\n      </div>\n      <div class=\"about-body reveal\">\n        <div class=\"kicker\">{{about.kicker}}</div>\n        <h2>{{about.title}}</h2>\n        <p>{{{about.text|html}}}</p>\n        {{#if about.features}}<ul class=\"features\">\n          {{#each about.features}}<li>{{this}}</li>\n          {{/each}}\n        </ul>{{/if}}\n      </div>\n    </div>\n  </div></div>\n</section>{{/if}}\n\n<div class=\"site-breadcrumbs\"><div class=\"wrap\"><a href=\"#top\">Главная</a><span>›</span><span>Кухни и мебель на заказ</span></div></div>\n<div class=\"gold-divider\"><i></i><b></b><i></i></div>\n\n<div class=\"gold-divider\"><i></i><b></b><i></i></div>\n{{#if sections.consult}}<section class=\"panel panel--center panel--dark\" id=\"consult\">\n  <div class=\"bg\" style=\"background-image:url('{{{consult.bg}}}')\"></div>\n  <div class=\"wrap\"><div class=\"content consult\">\n    <span class=\"kicker reveal\" style=\"color:var(--gold-soft);letter-spacing:6px;text-transform:uppercase;font-size:12px;font-weight:600\">{{consult.kicker}}</span>\n    <h2 class=\"k reveal\">{{consult.title}}</h2>\n    <a href=\"tel:{{consult.phone_raw}}\" class=\"phone reveal\">{{consult.phone}}</a>\n    <p class=\"reveal\">Позвоните или напишите нам в <a class=\"consult-inline-link\" href=\"{{#if brand.max}}{{brand.max}}{{else}}https://max.ru/u/f9LHodD0cOLkOe-0ry1E-iPN0dQsDrEfuWMpHG9UhcGpqwtMAgC0KlOlVmM{{/if}}\" target=\"_blank\" rel=\"noopener noreferrer\" aria-label=\"Написать в MAX\">MAX</a> — расскажем про кухни и мебель, всё обсудим и договоримся о бесплатном замере.</p>\n  </div></div>\n</section>{{/if}}\n\n{{#if sections.works}}<section class=\"panel panel--center panel--dark\" id=\"works\"{{#if works.watermark}} data-watermark=\"{{works.watermark}}\"{{/if}}>\n  <div class=\"bg\" style=\"background-image:url('{{{works.bg}}}')\"></div>\n  <div class=\"wrap\"><div class=\"content\">\n    <div class=\"sec-head reveal\">\n      <div class=\"kicker\">{{works.kicker}}</div>\n      <h2>{{works.title}}</h2>\n      <p>{{works.subtitle}}</p>\n    </div>\n    {{#if works.items}}\n    <div class=\"carousel reveal\">\n      <button class=\"car-nav car-prev\" id=\"carPrev\" aria-label=\"Назад\">❮</button>\n      <div class=\"car-track\" id=\"carTrack\">\n        {{#each works.items}}<div class=\"car-slide\"><img loading=\"lazy\" decoding=\"async\" src=\"{{this.url}}\" alt=\"{{this.alt}}\"></div>\n        {{/each}}\n      </div>\n      <button class=\"car-nav car-next\" id=\"carNext\" aria-label=\"Вперёд\">❯</button>\n      <div class=\"car-dots\" id=\"carDots\"></div>\n      <div class=\"swipe-hint\" aria-label=\"Подсказка к галерее\">{{works.hint}}</div>\n    </div>\n    {{/if}}\n    {{#if works.more_label}}<p class=\"section-note\">{{works.more_text}} <a href=\"{{works.more_href}}\" target=\"_blank\" rel=\"noopener\">{{works.more_label}}</a></p>{{/if}}\n  </div></div>\n</section>{{/if}}\n\n{{#if sections.quiz}}<section class=\"panel panel--dark project-quiz-panel\" id=\"quiz\">\n  <div class=\"bg\" style=\"background-image:url('{{{quiz.bg}}}')\"></div>\n  <div class=\"wrap\"><div class=\"content\">\n    <div class=\"sec-head reveal\"><div class=\"kicker\">{{quiz.kicker}}</div><h2>{{quiz.title}}</h2><p>{{quiz.subtitle}}</p></div>\n    <form class=\"project-quiz reveal\" id=\"projectQuiz\" novalidate>\n      <div class=\"quiz-progress\"><span id=\"quizProgressBar\"></span></div>\n      <div class=\"quiz-step is-active\" data-quiz-step=\"0\">\n        <div class=\"quiz-step-label\"><b>01 <i>/ 03</i></b><span>{{quiz.step1_title}}</span></div>\n        <div class=\"quiz-field\"><label for=\"quizCity\">{{quiz.city_label}}</label><select id=\"quizCity\" name=\"city\" required><option value=\"\" selected disabled>Выберите город</option><option>Ростов-на-Дону</option><option>Батайск</option><option>Азов</option></select></div>\n        <fieldset class=\"quiz-field\"><legend>{{quiz.type_label}}</legend><div class=\"quiz-options\">\n          <label><input type=\"radio\" name=\"furniture_type\" value=\"Кухня\" required><span>Кухню</span></label>\n          <label><input type=\"radio\" name=\"furniture_type\" value=\"Шкаф или гардеробную\"><span>Шкаф / гардеробную</span></label>\n          <label><input type=\"radio\" name=\"furniture_type\" value=\"Прихожую\"><span>Прихожую</span></label>\n          <label><input type=\"radio\" name=\"furniture_type\" value=\"Другая корпусная мебель\"><span>Другую мебель</span></label>\n        </div></fieldset>\n      </div>\n      <div class=\"quiz-step\" data-quiz-step=\"1\" hidden>\n        <div class=\"quiz-step-label\"><b>02 <i>/ 03</i></b><span>{{quiz.step2_title}}</span></div>\n        <label class=\"quiz-field\"><span>{{quiz.style_label}}</span><select name=\"style\"><option value=\"\">Пока не определились</option><option>Современный</option><option>Классический</option><option>Минимализм</option><option>Другой / нужна консультация</option></select></label>\n        <label class=\"quiz-field\"><span>{{quiz.dimensions_label}}</span><input name=\"dimensions\" maxlength=\"180\" placeholder=\"Например: прямая кухня, длина примерно 3 метра\"></label>\n        <label class=\"quiz-field\"><span>{{quiz.details_label}}</span><textarea name=\"details\" rows=\"3\" maxlength=\"700\" placeholder=\"Материалы, техника, хранение и другие важные детали\"></textarea></label>\n      </div>\n      <div class=\"quiz-step\" data-quiz-step=\"2\" hidden>\n        <div class=\"quiz-step-label\"><b>03 <i>/ 03</i></b><span>{{quiz.step3_title}}</span></div>\n        <label class=\"quiz-field\"><span>{{quiz.name_label}}</span><input name=\"name\" autocomplete=\"given-name\" maxlength=\"80\" required placeholder=\"Имя\"></label>\n        <label class=\"quiz-field\"><span>{{quiz.phone_label}}</span><input name=\"phone\" type=\"tel\" autocomplete=\"tel\" inputmode=\"tel\" maxlength=\"40\" required placeholder=\"+7 (___) ___-__-__\"></label>\n        <label class=\"quiz-consent\"><input type=\"checkbox\" name=\"personal_data_consent\" required><span>Согласен(на) на обработку персональных данных согласно <a href=\"/personal-data-consent\" target=\"_blank\" rel=\"noopener\">условиям согласия</a> и <a href=\"/privacy\" target=\"_blank\" rel=\"noopener\">политике конфиденциальности</a>.</span></label>\n        <label class=\"quiz-honeypot\" aria-hidden=\"true\">Сайт<input name=\"website\" tabindex=\"-1\" autocomplete=\"off\"></label>\n      </div>\n      <div class=\"quiz-controls\"><button type=\"button\" class=\"quiz-back\" id=\"quizBack\" disabled>Назад</button><button type=\"button\" class=\"quiz-next\" id=\"quizNext\">Продолжить дальше <span aria-hidden=\"true\">→</span></button><button type=\"submit\" class=\"quiz-submit\" id=\"quizSubmit\" hidden>{{quiz.submit_label}} <span aria-hidden=\"true\">↗</span></button></div>\n      <p class=\"quiz-status\" id=\"quizStatus\" role=\"status\" aria-live=\"polite\"></p>\n    </form>\n    <div class=\"quiz-messengers\" aria-label=\"Другие способы связи\">\n      <span>Удобнее напрямую?</span>\n      <a href=\"tel:+79508465397\" aria-label=\"Позвонить\"><img class=\"contact-brand-icon contact-phone-icon\" src=\"https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTDQLB5jPDLsFN7lDIyML7pfoLD14VdD3o2uBXcCcLX6g&amp;s=10\" alt=\"\" width=\"22\" height=\"22\" loading=\"lazy\" decoding=\"async\">Телефон</a>\n      \n      <a href=\"{{brand.vk}}\" target=\"_blank\" rel=\"noopener noreferrer\" aria-label=\"ВКонтакте\"><img class=\"contact-brand-icon contact-vk-icon\" src=\"https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSlC4EWkQLGtNqnUiD-PDPvqf-pTS095tkv37AJGYU8AA&amp;s=10\" alt=\"\" width=\"22\" height=\"22\" loading=\"lazy\" decoding=\"async\">ВКонтакте</a>\n       <a class=\"quiz-max\" href=\"{{#if brand.max}}{{brand.max}}{{else}}https://max.ru/u/f9LHodD0cOLkOe-0ry1E-iPN0dQsDrEfuWMpHG9UhcGpqwtMAgC0KlOlVmM{{/if}}\" target=\"_blank\" rel=\"noopener noreferrer\" aria-label=\"Написать в MAX\"><img class=\"max-mark\" src=\"https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSMjcyn3EjLZQPbqynA3RI8DJKygMgRWxAB_a3Jzl1mlA&s=10\" alt=\"\" width=\"20\" height=\"20\" loading=\"lazy\" decoding=\"async\">MAX</a>\n\n    </div>\n  </div></div>\n</section>{{/if}}\n\n<div class=\"lightbox\" id=\"lightbox\">\n  <button class=\"lb-close\" id=\"lbClose\" aria-label=\"Закрыть\">×</button>\n  <div class=\"lb-stage\" id=\"lbStage\">\n    <img id=\"lbImg\" alt=\"Работа\">\n  </div>\n  <div class=\"lb-bar\">\n    <button class=\"lb-nav lb-prev\" id=\"lbPrev\" aria-label=\"Назад\">❮</button>\n    <div class=\"lb-count\" id=\"lbCount\"></div>\n    <button class=\"lb-nav lb-next\" id=\"lbNext\" aria-label=\"Вперёд\">❯</button>\n  </div>\n</div>\n\n<div class=\"gold-divider\"><i></i><b></b><i></i></div>\n\n{{#if sections.reviews}}<section class=\"panel panel--center\" id=\"reviews\"{{#if reviews.watermark}} data-watermark=\"{{reviews.watermark}}\"{{/if}}>\n  <div class=\"bg\" style=\"background-image:url('{{{reviews.bg}}}')\"></div>\n  <div class=\"wrap\"><div class=\"content\">\n    <div class=\"sec-head reveal\">\n      <div class=\"kicker\">{{reviews.kicker}}</div>\n      <h2>{{reviews.title}}</h2>\n      <p>{{reviews.subtitle}}</p>\n    </div>\n    {{#if reviews.items}}\n    <div class=\"carousel reveal\">\n      <button class=\"car-nav car-prev\" id=\"revPrev\" aria-label=\"Назад\">❮</button>\n      <div class=\"car-track rev-track\" id=\"revTrack\">\n        {{#each reviews.items}}<div class=\"rev-card\">\n          <div class=\"rev-head\">\n            <span class=\"rev-ava-w\"><span class=\"rev-ava-txt\" aria-hidden=\"true\">{{this.initial}}</span>{{#if this.avatar}}<img class=\"rev-ava\" loading=\"lazy\" decoding=\"async\" width=\"50\" height=\"50\" src=\"{{this.avatar}}\" alt=\"\" aria-hidden=\"true\">{{/if}}</span>\n            <div><div class=\"rev-name\">{{this.name}}</div><div class=\"rev-sub\">{{this.sub}}</div></div>\n            {{#if this.stars}}<div class=\"rev-stars\">{{this.stars|stars}}</div>{{/if}}\n          </div>\n          {{#if this.video}}<div class=\"rev-video\">\n            <div class=\"video-box\" data-src=\"{{this.video}}\" style=\"background-image:url('{{{this.poster}}}{{#unless this.poster}}{{{reviews.video_poster}}}{{/unless}}')\" role=\"button\" aria-label=\"Смотреть видеоотзыв {{this.name}}\">\n              <span class=\"vb-play\"><svg viewBox=\"0 0 24 24\"><path d=\"M8 5v14l11-7z\"/></svg></span>\n            </div>\n          </div>{{/if}}\n          <p class=\"rev-text\">{{this.text|nl2br}}</p>\n          {{#if this.photo}}<div class=\"rev-photo\"><img loading=\"lazy\" decoding=\"async\" src=\"{{this.photo}}\" alt=\"Фото к отзыву {{this.name}}\"></div>{{/if}}\n        </div>\n        {{/each}}\n      </div>\n      <button class=\"car-nav car-next\" id=\"revNext\" aria-label=\"Вперёд\">❯</button>\n      <div class=\"car-dots\" id=\"revDots\"></div>\n      <div class=\"swipe-hint\">{{reviews.hint}}</div>\n    </div>\n    {{/if}}\n    {{#if reviews.more_label}}<p class=\"section-note\">{{reviews.more_text}} <a href=\"{{reviews.more_href}}\" target=\"_blank\" rel=\"noopener\">{{reviews.more_label}}</a></p>{{/if}}\n  </div></div>\n</section>{{/if}}\n\n<div class=\"gold-divider\"><i></i><b></b><i></i></div>\n\n{{#if services.items}}\n{{#if sections.services}}<section class=\"panel panel--dark\" id=\"services\"{{#if services.watermark}} data-watermark=\"{{services.watermark}}\"{{/if}}>\n  <div class=\"bg\" style=\"background-image:url('{{{services.bg}}}')\"></div>\n  <div class=\"wrap\"><div class=\"content\">\n    <div class=\"sec-head reveal\">\n      <div class=\"kicker\">{{services.kicker}}</div>\n      <h2>{{services.title}}</h2>\n      <p>{{services.subtitle}}</p>\n    </div>\n    <div class=\"svc-grid\">\n      {{#each services.items}}<div class=\"svc reveal\">{{{this.icon_svg}}}<h3>{{this.title}}</h3><p>{{this.text}}</p></div>\n      {{/each}}\n    </div>\n  </div></div>\n</section>{{/if}}\n<div class=\"gold-divider\"><i></i><b></b><i></i></div>\n{{/if}}\n\n{{#if process.items}}\n{{#if sections.process}}<section class=\"panel panel--dark\" id=\"process\">\n  <div class=\"bg\" style=\"background-image:url('{{{process.bg}}}')\"></div>\n  <div class=\"wrap\"><div class=\"content\">\n    <div class=\"sec-head reveal\">\n      <div class=\"kicker\">{{process.kicker}}</div>\n      <h2>{{process.title}}</h2>\n    </div>\n    <div class=\"steps\">\n      {{#each process.items}}<div class=\"step reveal\"><div class=\"n\">{{this.n}}</div><h3>{{this.title}}</h3><p>{{this.text}}</p></div>\n      {{/each}}\n    </div>\n  </div></div>\n</section>{{/if}}\n<div class=\"gold-divider\"><i></i><b></b><i></i></div>\n{{/if}}\n\n{{#if guarantees.items}}\n{{#if sections.guarantees}}<section class=\"panel panel--dark\">\n  <div class=\"bg\" style=\"background-image:url('{{{guarantees.bg}}}')\"></div>\n  <div class=\"wrap\"><div class=\"content\">\n    <div class=\"sec-head reveal\">\n      <div class=\"kicker\">{{guarantees.kicker}}</div>\n      <h2>{{guarantees.title}}</h2>\n    </div>\n    <div class=\"guar-grid\">\n      {{#each guarantees.items}}<div class=\"guar reveal\"><div class=\"ico\">{{{this.icon_svg}}}</div><h3>{{this.title}}</h3><p>{{this.text}}</p></div>\n      {{/each}}\n    </div>\n  </div></div>\n</section>{{/if}}\n<div class=\"gold-divider\"><i></i><b></b><i></i></div>\n{{/if}}\n\n{{#if cities.items}}\n{{#if sections.cities}}<section class=\"panel panel--center panel--dark\" id=\"cities\">\n  <div class=\"bg\" style=\"background-image:url('{{{cities.bg}}}')\"></div>\n  <div class=\"wrap\"><div class=\"content\">\n    <div class=\"sec-head reveal\">\n      <div class=\"kicker\">{{cities.kicker}}</div>\n      <h2>{{cities.title}}</h2>\n      <p>{{cities.subtitle}}</p>\n    </div>\n    <div class=\"city-grid\">\n      {{#each cities.items}}<div class=\"city reveal\"><div class=\"city-name\">{{this.name}}</div><div class=\"city-line\"></div><p>{{this.text}}</p></div>\n      {{/each}}\n    </div>\n  </div></div>\n</section>{{/if}}\n<div class=\"gold-divider\"><i></i><b></b><i></i></div>\n{{/if}}\n\n{{#if sections.cta}}<section class=\"panel panel--center panel--dark\">\n  <div class=\"bg\" style=\"background-image:url('{{{cta.bg}}}')\"></div>\n  <div class=\"wrap\"><div class=\"content cta\">\n    <h2 class=\"reveal shimmer\">{{cta.title}}</h2>\n    <p class=\"reveal\">{{{cta.text|html}}}</p>\n    <a href=\"tel:{{cta.phone_raw}}\" class=\"btn btn-solid reveal\">{{cta.button}}</a>\n  </div></div>\n</section>{{/if}}\n\n<div class=\"gold-divider\"><i></i><b></b><i></i></div>\n\n{{#if sections.contacts}}<section class=\"panel panel--dark\" id=\"contacts\">\n  <div class=\"bg\" style=\"background-image:url('{{{contacts.bg}}}')\"></div>\n  <div class=\"wrap\"><div class=\"content\">\n    <div class=\"contact-grid\">\n      <div class=\"contact-info reveal\">\n        <div class=\"kicker\">{{contacts.kicker}}</div>\n        <h2>{{contacts.title}}</h2>\n        <p>{{contacts.subtitle}}</p>\n        {{#each contacts.lines}}<div class=\"c-line\"><div class=\"c-ico\">{{{this.icon_svg}}}</div><div><div class=\"lab\">{{this.label}}</div>{{#if this.href}}<a class=\"val\" href=\"{{this.href}}\"{{#if this.external}} target=\"_blank\" rel=\"noopener\"{{/if}}>{{this.value}}</a>{{else}}<div class=\"val\">{{this.value}}</div>{{/if}}</div></div>\n        {{/each}}\n      </div>\n      <div class=\"reveal\">\n        <div class=\"call-block\">\n          <div class=\"cb-lab\">{{contacts.call_label}}</div>\n          <a class=\"cb-num\" href=\"tel:{{brand.phone_raw}}\">{{contacts.call_number}}</a>\n          <div class=\"cb-hint\">{{{contacts.call_hint|html}}}</div>\n          <div class=\"contact-actions\">\n            {{#each contacts.buttons}}<a class=\"c-action {{this.cls}}\" href=\"{{this.href}}\"{{#if this.external}} target=\"_blank\" rel=\"noopener\"{{/if}}>{{{this.icon_svg}}}{{this.label}}</a>\n            {{/each}}\n          </div>\n        </div>\n      </div>\n    </div>\n  </div></div>\n</section>{{/if}}\n\n{{#if sections.footer}}<footer>\n  <div class=\"flogo\">{{brand.name}}<span> · {{brand.sub}}</span></div>\n  <div class=\"footer-contact-icons\" aria-label=\"Связаться с мастерской\">\n    <a href=\"tel:+79508465397\" aria-label=\"Позвонить по телефону +7 950 846-53-97\" title=\"Телефон\"><img class=\"contact-brand-icon contact-phone-icon\" src=\"https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTDQLB5jPDLsFN7lDIyML7pfoLD14VdD3o2uBXcCcLX6g&amp;s=10\" alt=\"\" width=\"22\" height=\"22\" loading=\"lazy\" decoding=\"async\"><span>Позвонить</span></a>\n    <a href=\"https://vk.ru/mebel.ostrovsky\" target=\"_blank\" rel=\"noopener noreferrer\" aria-label=\"Группа Кухни Островский во ВКонтакте\" title=\"ВКонтакте\"><img class=\"contact-brand-icon contact-vk-icon\" src=\"https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSlC4EWkQLGtNqnUiD-PDPvqf-pTS095tkv37AJGYU8AA&amp;s=10\" alt=\"\" width=\"22\" height=\"22\" loading=\"lazy\" decoding=\"async\"><span>ВКонтакте</span></a>\n    \n    <a class=\"footer-max\" href=\"{{#if brand.max}}{{brand.max}}{{else}}https://max.ru/u/f9LHodD0cOLkOe-0ry1E-iPN0dQsDrEfuWMpHG9UhcGpqwtMAgC0KlOlVmM{{/if}}\" target=\"_blank\" rel=\"noopener noreferrer\" aria-label=\"Написать в MAX\" title=\"MAX\"><img class=\"max-mark\" src=\"https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSMjcyn3EjLZQPbqynA3RI8DJKygMgRWxAB_a3Jzl1mlA&amp;s=10\" alt=\"\" width=\"20\" height=\"20\"><span>MAX</span></a>\n    \n  </div>\n  <p>{{footer.line}}</p>\n  <p style=\"margin-top:8px\">© <span id=\"year\">{{year}}</span> {{footer.copyright}}</p>\n  <nav class=\"footer-legal\" aria-label=\"Правовая информация\"><a href=\"/privacy\">Политика конфиденциальности</a><span aria-hidden=\"true\">·</span><a href=\"/personal-data-consent\">Согласие на обработку персональных данных</a><span aria-hidden=\"true\">·</span><a href=\"/ip\">ИП руководителя</a></nav>\n  <div class=\"developer-credit\"><a href=\"https://t.me/flidges\" target=\"_blank\" rel=\"noopener noreferrer\">Сайт разработан @flidges <span aria-hidden=\"true\">↗</span></a></div>\n  <div class=\"hosting-credit\">Сайт размещён на <a href=\"https://relaxdev.ru/\" target=\"_blank\" rel=\"noopener noreferrer\">relaxdev.ru</a></div>\n</footer>{{/if}}\n\n{{#if sections.cookie}}<div class=\"cookie-bar\" id=\"cookieBar\">\n  <p>{{cookie.text}}{{#if cookie.link_href}} <a href=\"{{cookie.link_href}}\" style=\"color:var(--gold-soft)\">{{cookie.link_label}}</a>.{{/if}}</p>\n  <button class=\"btn btn-solid\" id=\"cookieOk\">{{cookie.button}}</button>\n</div>{{/if}}\n\n<script>\n(function(){\nconst CFG0=window.__OST_ANIM||{enabled:true,parallax:false,hover3d:false,safe:true};\nconst touch=('ontouchstart' in window)||(navigator.maxTouchPoints>0);\nconst lowEnd=(navigator.hardwareConcurrency&&navigator.hardwareConcurrency<=4)||((navigator.deviceMemory||99)<=4);\nconst safe=CFG0.safe!==false;\nconst reduced=!CFG0.enabled||matchMedia('(prefers-reduced-motion: reduce)').matches;\nconst parallax=!!CFG0.parallax&&!safe&&!touch&&!lowEnd;\nconst fine=!!CFG0.hover3d&&!safe&&!touch&&!lowEnd;\n""" +
r"""
const burger=document.getElementById('burger');
const menu=document.getElementById('menu');
const scrim=document.getElementById('scrim');
if(burger && menu && scrim){
  const close=menu.querySelector('.menu-close');
  const desktop=matchMedia('(min-width:1081px)');
  const links=Array.from(menu.querySelectorAll('a[href^="#"]'));
  const last=menu.querySelector('li:last-child a:last-child') || links[links.length-1];
  function setMenu(open,restore=true){
    if(open && desktop.matches)return;
    menu.classList.toggle('open',open);
    scrim.classList.toggle('show',open);
    burger.setAttribute('aria-expanded',String(open));
    document.documentElement.classList.toggle('drawer-active',open);
    if(open){
      menu.scrollTop=0;
      // The current section is only visible inside the drawer.
      let current=null;
      let distance=Infinity;
      for(const link of links){
        const section=document.getElementById(link.hash.slice(1));
        if(!section)continue;
        const rect=section.getBoundingClientRect();
        const d=Math.max(0,rect.top-110,110-rect.bottom);
        if(d<distance){current=link;distance=d}
      }
      for(const link of links){
        link.classList.toggle('active',link===current);
        if(link===current)link.setAttribute('aria-current','location');
        else link.removeAttribute('aria-current');
      }
      close.focus({preventScroll:true});
    }else if(restore && !desktop.matches)burger.focus({preventScroll:true});
  }
  burger.addEventListener('click',()=>setMenu(!menu.classList.contains('open')));
  close.addEventListener('click',()=>setMenu(false));
  scrim.addEventListener('click',()=>setMenu(false));
  menu.addEventListener('click',e=>{if(e.target.closest('a'))setMenu(false,false)});
  document.addEventListener('keydown',e=>{
    if(!menu.classList.contains('open'))return;
    if(e.key==='Escape'){e.preventDefault();setMenu(false)}
    if(e.key==='Tab' && e.shiftKey && document.activeElement===close){e.preventDefault();last.focus()}
    else if(e.key==='Tab' && !e.shiftKey && document.activeElement===last){e.preventDefault();close.focus()}
  });
  const reset=()=>{if(menu.classList.contains('open'))setMenu(false,false)};
  if(desktop.addEventListener)desktop.addEventListener('change',reset);
  else desktop.addListener(reset);
  window.addEventListener('pageshow',reset);
}
""" +
"if(parallax&&!reduced){\n  /* параллакс без замеров на каждом кадре: позиции считаем заранее (дешёво и без лагов) */\n  let items=[],vh=innerHeight;\n  function measure(){\n    vh=innerHeight;\n    items=[];\n    document.querySelectorAll('.panel .bg').forEach(function(bg){\n      const p=bg.parentElement;let top=0,el=p;\n      while(el){top+=el.offsetTop;el=el.offsetParent;}\n      items.push({el:bg,top:top,h:p.offsetHeight,k:-0.22});\n    });\n    document.querySelectorAll('.panel .content').forEach(function(cn){\n      const p=cn.parentElement;let top=0,el=p;\n      while(el){top+=el.offsetTop;el=el.offsetParent;}\n      items.push({el:cn,top:top,h:p.offsetHeight,k:-0.05});\n    });\n  }\n  let pT=false;\n  function parallax(){\n    if(pT)return;pT=true;\n    requestAnimationFrame(function(){\n      const sy=window.scrollY||pageYOffset;\n      for(let i=0;i<items.length;i++){\n        const it=items[i];\n        const c=(it.top+it.h/2)-(sy+vh/2);\n        if(Math.abs(c)>vh*2.2)continue;\n        it.el.style.transform='translate3d(0,'+(c*it.k).toFixed(1)+'px,0)';\n      }\n      pT=false;\n    });\n  }\n  measure();parallax();\n  window.addEventListener('scroll',parallax,{passive:true});\n  let rz;window.addEventListener('resize',function(){clearTimeout(rz);rz=setTimeout(function(){measure();parallax();},300);});\n  window.addEventListener('load',function(){setTimeout(function(){measure();parallax();},400);});\n}\nfunction animateCount(el){\n  const target=parseFloat(el.dataset.count)||0;\n  const dec=parseInt(el.dataset.decimal||'0',10);\n  const suffix=el.dataset.suffix||'',prefix=el.dataset.prefix||'';\n  const dur=1200,start=performance.now();\n  function tick(t){let p=Math.min((t-start)/dur,1);p=1-Math.pow(1-p,3);const val=(target*p).toFixed(dec);el.textContent=prefix+(dec?val:Math.round(target*p))+suffix;if(p<1)requestAnimationFrame(tick);}\n  requestAnimationFrame(tick);\n}\nconst counters=document.querySelectorAll('.stat .num');\nif('IntersectionObserver' in window){\n  const statIO=new IntersectionObserver(es=>{es.forEach(e=>{if(e.isIntersecting){animateCount(e.target);statIO.unobserve(e.target);}});},{threshold:.5});\n  counters.forEach(el=>statIO.observe(el));\n  const io=new IntersectionObserver(es=>{es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target);}});},{threshold:.12});\n  document.querySelectorAll('.reveal').forEach(el=>io.observe(el));\n}else{\n  counters.forEach(animateCount);\n  document.querySelectorAll('.reveal').forEach(el=>el.classList.add('in'));\n}\nfunction initCarousel(trackId,prevId,nextId,dotsId){\n  const track=document.getElementById(trackId);\n  if(!track)return;\n  const prev=document.getElementById(prevId),next=document.getElementById(nextId),dotsBox=document.getElementById(dotsId);\n  const items=[...track.children];\n  if(!items.length){if(prev)prev.style.display='none';if(next)next.style.display='none';return;}\n  if(dotsBox){\n    dotsBox.innerHTML='';\n    items.forEach((_,i)=>{\n      const d=document.createElement('button');\n      d.className='car-dot'+(i===0?' active':'');\n      d.setAttribute('aria-label','Слайд '+(i+1));\n      d.addEventListener('click',()=>track.scrollTo({left:i*step(),behavior:reduced?'auto':'smooth'}));\n      dotsBox.appendChild(d);\n    });\n  }\n  const step=()=>items.length>1 ? items[1].offsetLeft-items[0].offsetLeft : track.clientWidth;\n  if(prev)prev.addEventListener('click',()=>track.scrollBy({left:-step(),behavior:reduced?'auto':'smooth'}));\n  if(next)next.addEventListener('click',()=>track.scrollBy({left:step(),behavior:reduced?'auto':'smooth'}));\n}\ninitCarousel('carTrack','carPrev','carNext','carDots');\ninitCarousel('revTrack','revPrev','revNext','revDots');\nif(fine&&!reduced){\n  document.querySelectorAll('.car-slide').forEach(slide=>{const img=slide.querySelector('img');slide.addEventListener('mousemove',e=>{const r=slide.getBoundingClientRect();const dx=(e.clientX-r.left)/r.width-.5;const dy=(e.clientY-r.top)/r.height-.5;img.style.transform='scale(1.07) translate('+(dx*8)+'px,'+(dy*8)+'px)';});slide.addEventListener('mouseleave',()=>{img.style.transform='';});});\n}\nconst lightbox=document.getElementById('lightbox'),lbStage=document.getElementById('lbStage'),lbImg=document.getElementById('lbImg'),lbCount=document.getElementById('lbCount');\nconst lbItems=[...document.querySelectorAll('#carTrack .car-slide img')];\nlet lbIdx=0,scale=1,tx=0,ty=0,startX=0,startY=0,startDist=0,startScale=1,moved=false;\nfunction lbApply(){lbImg.style.transform='translate('+tx+'px,'+ty+'px) scale('+scale+')';}\nfunction lbReset(){scale=1;tx=0;ty=0;lbApply();lbImg.style.transition='transform .25s ease';setTimeout(()=>{lbImg.style.transition='transform .18s ease-out';},260);}\nfunction openLb(i){if(!lbItems.length)return;lbIdx=(i+lbItems.length)%lbItems.length;lbImg.src=lbItems[lbIdx].src;lbImg.alt=lbItems[lbIdx].alt;if(lbCount)lbCount.textContent=(lbIdx+1)+' / '+lbItems.length;lbReset();if(lightbox){lightbox.classList.add('open');document.body.style.overflow='hidden';}}\nfunction closeLb(){if(!lightbox)return;lightbox.classList.remove('open');document.body.style.overflow='';}\nfunction lbStep(d){openLb(lbIdx+d);}\nlbItems.forEach((img,i)=>img.addEventListener('click',()=>openLb(i)));\nconst lbCloseBtn=document.getElementById('lbClose'),lbPrevBtn=document.getElementById('lbPrev'),lbNextBtn=document.getElementById('lbNext');\nif(lbCloseBtn)lbCloseBtn.addEventListener('click',closeLb);\nif(lbPrevBtn)lbPrevBtn.addEventListener('click',e=>{e.stopPropagation();lbStep(-1);});\nif(lbNextBtn)lbNextBtn.addEventListener('click',e=>{e.stopPropagation();lbStep(1);});\nif(lightbox)lightbox.addEventListener('click',e=>{if(e.target===lightbox)closeLb();});\ndocument.addEventListener('keydown',e=>{if(lightbox&&lightbox.classList.contains('open')){if(e.key==='Escape')closeLb();if(e.key==='ArrowLeft')lbStep(-1);if(e.key==='ArrowRight')lbStep(1);}});\nif(lbStage){\n  let lastTap=0;\n  lbStage.addEventListener('touchstart',e=>{\n    if(e.touches.length===2){startDist=Math.hypot(e.touches[0].clientX-e.touches[1].clientX,e.touches[0].clientY-e.touches[1].clientY);startScale=scale;moved=true;}\n    else if(e.touches.length===1){startX=e.touches[0].clientX;startY=e.touches[0].clientY;moved=false;}\n    const now=Date.now();\n    if(now-lastTap<280){if(scale>1){lbReset();}else{scale=2;tx=0;ty=0;lbApply();}lastTap=0;}else{lastTap=now;}\n  },{passive:true});\n  lbStage.addEventListener('touchmove',e=>{\n    if(e.touches.length===2){e.preventDefault();const d=Math.hypot(e.touches[0].clientX-e.touches[1].clientX,e.touches[0].clientY-e.touches[1].clientY);scale=Math.min(4,Math.max(1,startScale*d/startDist));tx=0;ty=0;lbApply();}\n    else if(e.touches.length===1&&scale>1){const dx=e.touches[0].clientX-startX,dy=e.touches[0].clientY-startY;tx+=dx;ty+=dy;startX=e.touches[0].clientX;startY=e.touches[0].clientY;lbApply();}\n  },{passive:false});\n  lbStage.addEventListener('touchend',e=>{\n    if(e.touches.length===0&&scale===1&&!moved){const dx=e.changedTouches[0].clientX-startX;if(Math.abs(dx)>60)lbStep(dx<0?1:-1);}\n    if(e.touches.length===0&&scale<1)scale=1;\n  },{passive:true});\n}\ndocument.querySelectorAll('.video-box').forEach(box=>{\n  box.addEventListener('click',()=>{\n    if(box.querySelector('iframe'))return;\n    const iframe=document.createElement('iframe');\n    iframe.src=box.dataset.src;\n    iframe.setAttribute('allow','autoplay; encrypted-media; fullscreen; picture-in-picture');\n    iframe.setAttribute('allowfullscreen','1');\n    iframe.title='Видеоотзыв';\n    box.innerHTML='';\n    box.appendChild(iframe);\n  });\n});\n/* cookie: помним и в localStorage, и в cookie; если браузер всё запрещает — не надоедаем */\nconst cookieBar=document.getElementById('cookieBar'),cookieOk=document.getElementById('cookieOk');\nfunction ckAccepted(){\n  try{if(localStorage.getItem('cookiesAccepted')==='1')return true;}catch(e){}\n  return document.cookie.indexOf('cookiesAccepted=1')>=0;\n}\nfunction ckStore(){\n  try{localStorage.setItem('cookiesAccepted','1');}catch(e){}\n  try{document.cookie='cookiesAccepted=1; max-age=31536000; path=/; SameSite=Lax';}catch(e){}\n}\nfunction ckWorks(){\n  try{localStorage.setItem('__ck','1');localStorage.removeItem('__ck');return true;}catch(e){return false;}\n}\ntry{\n  if(cookieBar&&cookieOk&&!ckAccepted()&&ckWorks()){\n    setTimeout(function(){cookieBar.classList.add('show');},900);\n    cookieOk.addEventListener('click',function(){\n      ckStore();\n      cookieBar.classList.remove('show');\n      setTimeout(function(){if(cookieBar.parentNode)cookieBar.parentNode.removeChild(cookieBar);},700);\n    });\n  }else if(cookieBar&&cookieBar.parentNode){\n    cookieBar.parentNode.removeChild(cookieBar);\n  }\n}catch(e){}\nconst y=document.getElementById('year');if(y)y.textContent=new Date().getFullYear();\n})();\n</script>\n\n<script id=\"beautyScript\">\n(function(){\n  var d=document;\n  var CFG=window.__OST_ANIM||{enabled:true,parallax:false,hover3d:false,sparks:true,scroll:true,text:true,safe:true,intensity:'full'};\n  var OFF=/[?&]anim=0/.test(location.search);\n  var FORCE=/[?&]anim=1/.test(location.search);\n  var prefersReduced=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;\n  var touch=('ontouchstart' in window)||(navigator.maxTouchPoints>0);\n  var lowEnd=(navigator.hardwareConcurrency&&navigator.hardwareConcurrency<=4)||((navigator.deviceMemory||99)<=4);\n  var safe=CFG.safe!==false;\n  var heroCfg=window.__OST_HERO_ROTATION||null;/* Статичный фон первого экрана — без автоматической смены фото. */\n  var reduced=OFF||prefersReduced||(!CFG.enabled&&!FORCE);\n  var fine=!!CFG.hover3d&&!safe&&!touch&&!lowEnd;\n  var parallax=!!CFG.parallax&&!safe&&!touch&&!lowEnd;\n  if(reduced)d.documentElement.classList.add('no-anim');\n  d.documentElement.classList.add('ost-anim-'+(CFG.intensity||'calm'));if(CFG.safe)d.documentElement.classList.add('ost-safe-anim');\n  function all(sel,root){return Array.prototype.slice.call((root||d).querySelectorAll(sel));}\n  if(!reduced&&CFG.hover3d){all('.svc,.guar,.city,.rev-card,.about-card,.stat,.call-block').forEach(function(el){el.classList.add('ost-depth')})}\n\n  /* 1. Заголовок героя — появление по словам */\n  var h1=d.getElementById('heroTitle');\n  if(h1&&!reduced&&CFG.text){\n    var texts=[];\n    (function collect(n){for(var i=0;i<n.childNodes.length;i++){var c=n.childNodes[i];\n      if(c.nodeType===3&&c.nodeValue.trim())texts.push(c);else if(c.nodeType===1)collect(c);}})(h1);\n    var idx=0;\n    texts.forEach(function(txt){\n      var parts=txt.nodeValue.split(/(\\s+)/),frag=d.createDocumentFragment();\n      parts.forEach(function(p){\n        if(!p)return;\n        if(/^\\s+$/.test(p)){frag.appendChild(d.createTextNode(p));return;}\n        var sp=d.createElement('span');sp.className='w';sp.textContent=p;\n        sp.style.animationDelay=(0.04+idx*0.05).toFixed(2)+'s';idx++;\n        frag.appendChild(sp);\n      });\n      txt.parentNode.replaceChild(frag,txt);\n    });\n    if(idx)h1.classList.add('split');\n    setTimeout(function(){h1.classList.add('split-done');},1800);\n  }\n  /* плавное появление первого экрана */\n  if(!reduced){\n    ['.panel--hero .eyebrow','.panel--hero .sub','.panel--hero .btn-row','.panel--hero .scroll-cue'].forEach(function(sel,i){\n      all(sel).forEach(function(el){\n        el.style.opacity='0';el.style.transform='translate3d(0,18px,0)';\n        el.style.transition='opacity .8s cubic-bezier(.22,1,.36,1) '+(0.1+i*0.1)+'s,transform .8s cubic-bezier(.22,1,.36,1) '+(0.1+i*0.1)+'s';\n        setTimeout(function(){el.style.opacity='1';el.style.transform='none';},40);\n      });\n    });\n  }\n\n  /* 2. Появление блоков по скроллу (у .reveal уже своё — его не трогаем) */\n  var RV='.c-line,.features li,.gold-divider,.section-note,.swipe-hint,.lb-bar,.eyebrow,.sub,.btn-row,.scroll-cue,.rev-text,.svc p,.step p,.guar p,.city p,.stat .lbl,footer .flogo,footer .social-row,footer p,.cookie-bar';\n  var rvEls=all(RV).filter(function(el){return !el.classList.contains('reveal')&&!el.closest('#heroTitle');});\n  if(reduced||!CFG.scroll||!('IntersectionObserver' in window)){rvEls.forEach(function(el){el.classList.add('rv','in')});}\n  else{\n    rvEls.forEach(function(el,i){el.classList.add('rv');el.style.transitionDelay=((i%6)*70)+'ms';});\n    var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target);}});},{threshold:.12,rootMargin:'0px 0px -40px 0px'});\n    rvEls.forEach(function(el){io.observe(el)});\n  }\n  /* ступенчатая задержка карточек в сетках */\n  all('.svc-grid,.steps,.guar-grid,.city-grid,.stats,.features').forEach(function(grid){\n    all(':scope > *',grid).forEach(function(el,i){ if(!el.style.transitionDelay) el.style.transitionDelay=(Math.min(i,6)*80)+'ms'; });\n  });\n\n  /* 3. Волна от клика на всех кнопках и ссылках */\n  d.addEventListener('click',function(e){\n    if(reduced)return;\n    var t=e.target.closest('.btn,.c-action,.soc,.car-dot,.car-nav,.lb-nav,.lb-close,.menu a,.svc,.step,.guar,.city,.rev-card,.stat,.c-line');\n    if(!t||t.tagName==='A'&&t.getAttribute('href')&&t.getAttribute('href').length<1)return;\n    var r=t.getBoundingClientRect(),size=Math.max(r.width,r.height);\n    if(!size)return;\n    var sp=d.createElement('span');sp.className='ripple-el';\n    sp.style.width=sp.style.height=size+'px';\n    sp.style.left=(e.clientX-r.left-size/2)+'px';\n    sp.style.top=(e.clientY-r.top-size/2)+'px';\n    if(getComputedStyle(t).position==='static')t.style.position='relative';\n    t.appendChild(sp);\n    setTimeout(function(){if(sp.parentNode)sp.parentNode.removeChild(sp);},840);\n  },{passive:true});\n\n\n  /* 6. Лёгкий наклон карточек под курсором + магнитные кнопки */\n  if(fine&&!reduced){\n    all('.svc,.step,.guar,.city,.rev-card,.about-card,.call-block,.stat').forEach(function(card){\n      card.addEventListener('mouseenter',function(){card.style.transitionDuration='.18s';});\n      card.addEventListener('mousemove',function(e){\n        var r=card.getBoundingClientRect();\n        var px=(e.clientX-r.left)/r.width-.5,py=(e.clientY-r.top)/r.height-.5;\n        card.style.transform='perspective(900px) translateY(-10px) rotateX('+(-py*4.5).toFixed(2)+'deg) rotateY('+(px*5.5).toFixed(2)+'deg)';\n      });\n      card.addEventListener('mouseleave',function(){card.style.transform='';card.style.transitionDuration='';});\n    });\n    all('.btn-solid,.c-action.c-call').forEach(function(btn){\n      btn.addEventListener('mousemove',function(e){\n        var r=btn.getBoundingClientRect();\n        var dx=(e.clientX-r.left-r.width/2)/r.width,dy=(e.clientY-r.top-r.height/2)/r.height;\n        btn.style.transform='translate('+(dx*6).toFixed(1)+'px,'+(dy*6-3).toFixed(1)+'px) scale(1.02)';\n      });\n      btn.addEventListener('mouseleave',function(){btn.style.transform='';});\n    });\n    /* орбы реагируют на курсор */\n    var orbs=all('.orb');\n    if(orbs.length){\n      var ox=0,oy=0,ox2=0,oy2=0;\n      window.addEventListener('mousemove',function(e){ox=(e.clientX/innerWidth-.5);oy=(e.clientY/innerHeight-.5);},{passive:true});\n      (function loop(){\n        ox2+=(ox-ox2)*.05;oy2+=(oy-oy2)*.05;\n        orbs.forEach(function(o,i){o.style.marginLeft=(ox2*(18+i*12)).toFixed(1)+'px';o.style.marginTop=(oy2*(14+i*10)).toFixed(1)+'px';});\n        requestAnimationFrame(loop);\n      })();\n    }\n  }\n\n  /* 9. Плавная загрузка изображений без текстовых и декоративных заглушек */\n  all('img').forEach(function(im){\n    if(im.classList.contains('rev-ava')||im.classList.contains('brand-ava')||im.closest('#lbStage'))return;\n    if(!reduced){im.classList.add('img-fade');}\n    function ready(){im.classList.remove('img-fade');im.classList.add('img-ready');}\n    function failed(){\n      var fallback=im.getAttribute('data-fallback');\n      if(fallback&&im.src!==fallback){im.removeAttribute('data-fallback');im.src=fallback;return;}\n      if(im.classList.contains('rev-ava')||im.closest('.car-slide')){var item=im.closest('.car-slide')||im;item.parentNode&&item.parentNode.removeChild(item);return;}\n      im.style.display='none';\n    }\n    if(im.complete){if(im.naturalWidth>0){ready();}else{failed();}}\n    im.addEventListener('load',ready);\n    im.addEventListener('error',failed);\n  });\n  setTimeout(function(){all('img.img-fade').forEach(function(im){im.classList.remove('img-fade');im.classList.add('img-ready');});},4000);\n\n  /* 11. Страховка: если блок в поле зрения, но так и не показался — показываем */\n  function forceVisible(){\n    all('.rv:not(.in),.reveal:not(.in)').forEach(function(el){\n      var r=el.getBoundingClientRect();\n      if(r.top<window.innerHeight*0.95&&r.bottom>0){el.classList.add('in');}\n    });\n  }\n  setTimeout(forceVisible,2500);\n  window.addEventListener('load',function(){setTimeout(forceVisible,600);});\n\n  /* 7. Искры от клика */\n  d.addEventListener('click',function(e){\n    if((reduced||!CFG.sparks)&&!FORCE)return;\n    for(var i=0;i<7;i++){\n      var sp3=d.createElement('span');sp3.className='spark';\n      var ang=(Math.PI*2*i)/7+Math.random()*.6,dist=26+Math.random()*34;\n      sp3.style.left=(e.clientX-3)+'px';sp3.style.top=(e.clientY-3)+'px';\n      sp3.style.setProperty('--dx',(Math.cos(ang)*dist).toFixed(1)+'px');\n      sp3.style.setProperty('--dy',(Math.sin(ang)*dist).toFixed(1)+'px');\n      sp3.style.animationDelay=(i*0.012).toFixed(3)+'s';\n      d.body.appendChild(sp3);\n      (function(el){setTimeout(function(){if(el.parentNode)el.parentNode.removeChild(el);},900);})(sp3);\n    }\n  },{passive:true});\n\n  /* 8. Каскад слайдов карусели при появлении */\n  if('IntersectionObserver' in window&&!reduced){\n    all('#carTrack,#revTrack').forEach(function(track){\n      var kids=Array.prototype.slice.call(track.children);\n      var io2=new IntersectionObserver(function(es){\n        es.forEach(function(en){\n          if(!en.isIntersecting)return;\n          kids.forEach(function(k,i){\n            var el=k.querySelector('.car-slide')||k;\n            el.classList.add('pop');\n            el.style.animationDelay=(Math.min(i,9)*70)+'ms';\n          });\n          io2.unobserve(en.target);\n        });\n      },{threshold:.15});\n      io2.observe(track);\n    });\n  }\n  console.log('%cКухни Островский · сборка 2026-10-07-v10 · анимации включены'+(reduced?' (у вас в системе отключена анимация — принудительно: добавьте ?anim=1 к адресу)':''),'color:#b8b2a9');\n})();\n\n/* CMS UX: лёгкая предзагрузка ближайших фото + share/copy */\n(function(){\n  var imgs=Array.prototype.slice.call(document.querySelectorAll('.car-slide img,.rev-photo img'));\n  if('requestIdleCallback' in window){requestIdleCallback(function(){imgs.slice(0,4).forEach(function(im){if(im.currentSrc){var x=new Image();x.src=im.currentSrc}})},{timeout:1200})}\n  window.ostCopy=function(text){if(!text)return; if(navigator.clipboard){navigator.clipboard.writeText(text).then(function(){if(window.showToast)showToast('Скопировано')}).catch(function(){})}};\n  window.ostShare=function(url,title){if(navigator.share){navigator.share({title:title||document.title,url:url}).catch(function(){})}else if(navigator.clipboard){navigator.clipboard.writeText(url).then(function(){if(window.showToast)showToast('Ссылка скопирована')})}};\n})();\n</script>\n<script>\n(function(){\n var form=document.getElementById('projectQuiz');\n if(!form||form.dataset.quizReady==='1')return;\n var steps=Array.prototype.slice.call(form.querySelectorAll('[data-quiz-step]'));\n var index=0;\n var bar=document.getElementById('quizProgressBar');\n var back=document.getElementById('quizBack');\n var next=document.getElementById('quizNext');\n var submit=document.getElementById('quizSubmit');\n var status=document.getElementById('quizStatus');\n if(!steps.length||!back||!next||!submit||!status){if(status){status.textContent='Анкета временно недоступна. Обновите страницу или свяжитесь с нами напрямую.';status.classList.add('is-error');}return;}\n form.dataset.quizReady='1';\n function show(){\n   steps.forEach(function(step,i){\n     step.hidden=i!==index;\n     step.classList.toggle('is-active',i===index);\n     step.setAttribute('aria-hidden',String(i!==index));\n   });\n   if(bar)bar.style.width=((index+1)/steps.length*100)+'%';\n   back.disabled=index===0;\n   next.hidden=index===steps.length-1;\n   submit.hidden=index!==steps.length-1;\n   next.innerHTML=(index===0?'Продолжить к деталям':'Продолжить к контактам')+' <span aria-hidden=\"true\">→</span>';\n   status.textContent='Этап '+(index+1)+' из '+steps.length+' · '+(index===0?'Город и мебель':index===1?'Параметры проекта':'Контактные данные');status.classList.remove('is-error');\n }\n function announce(message,isError){status.textContent=message;status.classList.toggle('is-error',!!isError);if(isError){window.requestAnimationFrame(function(){status.scrollIntoView({behavior:'smooth',block:'nearest'});});}}\n function valid(){\n   var fields=steps[index].querySelectorAll('input[required],select[required],textarea[required]');\n   var radioGroups={};\n   for(var i=0;i<fields.length;i++){\n     var field=fields[i];\n     if(field.type==='radio'){\n       if(radioGroups[field.name])continue;\n       radioGroups[field.name]=true;\n       if(!form.querySelector('input[name=\"'+field.name+'\"]:checked')){\n         announce('Выберите тип мебели, чтобы продолжить.',true);\n         var first=steps[index].querySelector('input[name=\"'+field.name+'\"]');\n         if(first)first.focus();\n         return false;\n       }\n       continue;\n     }\n     if(field.type==='checkbox'&&!field.checked){\n       announce('Необходимо подтвердить согласие на обработку персональных данных.',true);\n       field.focus();\n       return false;\n     }\n     if(!String(field.value||'').trim()){\n       var trigger=field.classList&&field.classList.contains('quiz-select-native')?field.parentNode.querySelector('.quiz-select-trigger'):null;\n       (trigger||field).focus();\n       announce(field.name==='city'?'Сначала выберите город.':'Заполните обязательные поля, чтобы продолжить.',true);\n       return false;\n     }\n   }\n   announce('',false);\n   return true;\n }\n function move(delta){\n   if(delta>0&&!valid())return;\n   index=Math.max(0,Math.min(index+delta,steps.length-1));\n   show();\n   window.requestAnimationFrame(function(){\n     steps[index].scrollIntoView({behavior:'smooth',block:'nearest'});\n   });\n }\n next.addEventListener('click',function(e){e.preventDefault();move(1)});\n back.addEventListener('click',function(e){e.preventDefault();move(-1)});\n form.addEventListener('change',function(e){if(e.target&&e.target.matches('input,select,textarea'))status.classList.remove('is-error')});\n form.addEventListener('submit',function(e){\n   e.preventDefault();\n   if(!valid())return;\n   var d=new FormData(form);\n   var message=['Расчёт проекта с сайта','Тип мебели: '+(d.get('furniture_type')||'не указан'),'Стиль: '+(d.get('style')||'не указан'),'Размеры: '+(d.get('dimensions')||'не указаны'),'Пожелания: '+(d.get('details')||'не указаны')].join('\\n');\n   if(submit.disabled)return;var payload={name:d.get('name'),phone:d.get('phone'),message:message,city:d.get('city'),furniture_type:d.get('furniture_type'),style:d.get('style'),source:'quiz',page:location.pathname,personal_data_consent:d.get('personal_data_consent')==='on',website:d.get('website')||''};\n   submit.disabled=true;\n   submit.innerHTML='Отправляем…';\n   status.textContent='Передаём параметры проекта в мастерскую…';status.classList.remove('is-error');\n   fetch('/api/lead',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)})\n     .then(function(response){return response.json().then(function(data){if(!response.ok)throw new Error(data.error||'Не удалось отправить данные проекта');return data;});})\n     .then(function(){\n       form.innerHTML='<div class=\"quiz-success\"><span>✓</span><h3>{{quiz.success_title}}</h3><p>{{quiz.success_text}}</p></div>';\n     })\n     .catch(function(error){\n       status.textContent=error.message||'Не удалось отправить заявку. Попробуйте ещё раз.';status.classList.add('is-error');\n       submit.disabled=false;\n       submit.innerHTML='Повторить отправку <span aria-hidden=\"true\">↗</span>';\n     });\n });\n show();\n})();\n</script>\n\n<script>\n/* Accessible branded dropdowns for the project calculator; native select remains the data source. */\n(function(){\n  var form=document.getElementById('projectQuiz');if(!form)return;\n  var selects=form.querySelectorAll('select');\n  Array.prototype.forEach.call(selects,function(select){\n    if(select.dataset.customized==='1')return;\n    select.dataset.customized='1';\n    var wrap=document.createElement('div');wrap.className='quiz-select-wrap';\n    select.parentNode.insertBefore(wrap,select);wrap.appendChild(select);\n    select.classList.add('quiz-select-native');select.setAttribute('aria-hidden','true');select.tabIndex=-1;\n    var fieldLabel=wrap.parentNode.querySelector('label');var trigger=document.createElement('button');trigger.type='button';trigger.className='quiz-select-trigger';trigger.setAttribute('aria-haspopup','listbox');trigger.setAttribute('aria-expanded','false');trigger.setAttribute('aria-label',(fieldLabel?fieldLabel.textContent.trim()+': ':'')+'Выберите вариант');\n    var label=document.createElement('span');label.textContent=select.options[select.selectedIndex]?.text||'Выберите вариант';\n    var arrow=document.createElement('i');arrow.className='select-arrow';arrow.setAttribute('aria-hidden','true');trigger.append(label,arrow);\n    var list=document.createElement('div');list.className='quiz-select-options';list.setAttribute('role','listbox');list.tabIndex=-1;trigger.id=select.id?select.id+'Trigger':'quizSelectTrigger';if(fieldLabel)fieldLabel.htmlFor=trigger.id;list.setAttribute('aria-labelledby',trigger.id);\n    var opts=[];\n    Array.prototype.forEach.call(select.options,function(opt,index){\n      var b=document.createElement('button');b.type='button';b.className='quiz-select-option';b.setAttribute('role','option');b.setAttribute('aria-selected',String(opt.value===select.value));b.textContent=opt.text;b.disabled=opt.disabled||opt.value==='';\n      b.addEventListener('click',function(){select.value=opt.value;select.dispatchEvent(new Event('change',{bubbles:true}));label.textContent=opt.text;trigger.setAttribute('aria-label',(fieldLabel?fieldLabel.textContent.trim()+': ':'')+opt.text);opts.forEach(function(x){x.setAttribute('aria-selected',String(x===b))});close();trigger.focus()});\n      list.appendChild(b);opts.push(b);\n    });\n    wrap.append(trigger,list);\n    function close(){wrap.classList.remove('is-open');trigger.setAttribute('aria-expanded','false')}\n    function open(){wrap.classList.add('is-open');trigger.setAttribute('aria-expanded','true')}\n    trigger.addEventListener('click',function(){wrap.classList.contains('is-open')?close():open()});\n    trigger.addEventListener('keydown',function(e){if(e.key==='ArrowDown'||e.key==='Enter'||e.key===' '){e.preventDefault();open();var first=opts.find(function(x){return !x.disabled});if(first)first.focus()}});\n    list.addEventListener('keydown',function(e){var enabled=opts.filter(function(x){return !x.disabled}),i=enabled.indexOf(document.activeElement);if(e.key==='Escape'){e.preventDefault();close();trigger.focus()}else if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();i=(i+(e.key==='ArrowDown'?1:-1)+enabled.length)%enabled.length;if(enabled[i])enabled[i].focus()}else if(e.key==='Tab'){close()}});\n    select.addEventListener('change',function(){var opt=select.options[select.selectedIndex];label.textContent=opt?opt.text:'Выберите вариант';opts.forEach(function(x,i){x.setAttribute('aria-selected',String(select.options[i]&&select.options[i].value===select.value))})});\n    document.addEventListener('click',function(e){if(!wrap.contains(e.target))close()});\n  });\n})();\n</script>\n\n{{{code.body}}}\n<script id=\"ostrovsky-smooth-navigation-2026\">\n(function(){\n if(window.__ostrovskySmoothNavigation)return;window.__ostrovskySmoothNavigation=true;\n document.addEventListener('click',function(e){\n  var a=e.target&&e.target.closest?e.target.closest('a[href^=\"#\"],[data-scroll-target]'):null;\n  if(!a)return;\n  var raw=a.getAttribute('data-scroll-target')||a.getAttribute('href');\n  if(!raw||raw===\"#\")return;\n  var id=raw.charAt(0)===\"#\"?raw.slice(1):raw;\n  var target=document.getElementById(decodeURIComponent(id));\n  if(!target)return;\n  if(window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches)return;\n  e.preventDefault();\n  try{history.pushState(null,'','#'+encodeURIComponent(id))}catch(_){}\n  target.scrollIntoView({behavior:'smooth',block:'start'});\n },{passive:false});\n})();\n</script>\n</body>\n</html>\n")


# ============================================================
#  ШАБЛОНИЗАТОР  {{path}}  {{{path|raw}}}  {{#each list}}  {{#if x}} {{else}}
# ============================================================
#  важно: {{{...}}} и {{...}} разбираются раздельно, иначе тег перед "}"
#  (например в JSON-LD: "longitude": {{geo_lon}}}) съедал бы лишнюю скобку
_TAG_RE = re.compile(r"\{\{\{(.*?)\}\}\}|\{\{(.*?)\}\}", re.S)


def _tag_expr(m):
    """Возвращает (выражение, is_raw) для совпадения _TAG_RE."""
    raw = m.group(1)
    if raw is not None:
        return raw.strip(), True
    return (m.group(2) or "").strip(), False


def _escape(s):
    return _html.escape(s, quote=True)


def _stringify(v):
    if v is None:
        return ""
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, float):
        return ("%f" % v).rstrip("0").rstrip(".")
    if isinstance(v, int):
        return str(v)
    if isinstance(v, (dict, list, tuple)):
        return ""
    return str(v)


def _truthy(v):
    if v is None:
        return False
    if isinstance(v, bool):
        return v
    if isinstance(v, (int, float)):
        return v != 0
    if isinstance(v, (list, tuple, dict)):
        return len(v) > 0
    s = str(v).strip()
    return s != "" and s.lower() not in ("0", "false", "none", "null", "нет")


def _lookup(ctx, path):
    path = (path or "").strip()
    if not path:
        return ""
    if path == "this":
        return ctx.get("this", "")
    if path.startswith("this."):
        cur = ctx.get("this")
        rest = path[5:]
    elif path.startswith("@"):
        return ctx.get(path, "")
    else:
        cur = ctx
        rest = path
    for part in rest.split("."):
        if part == "":
            continue
        if isinstance(cur, dict):
            cur = cur.get(part)
        elif isinstance(cur, (list, tuple)):
            if part.lstrip("-").isdigit():
                i = int(part)
                cur = cur[i] if -len(cur) <= i < len(cur) else None
            else:
                return ""
        else:
            return ""
        if cur is None:
            return ""
    return cur


def _nl2br(value, escape=True):
    s = _stringify(value).replace("\r\n", "\n")
    if escape:
        s = _escape(s)
    return s.replace("\n", "<br>")


def _apply_filter(name, value):
    name = (name or "").strip()
    if name == "decimal":
        # Unlike #if, preserve decimal zero: 5 + "0" must display as 5.0.
        text = _stringify(value).strip()
        return "." + _escape(text) if text else ""
    if name == "nl2br":
        return _nl2br(value, True)
    if name == "html":                      # доверенный HTML из админки (можно <b>, <br>)
        return _nl2br(value, False)
    if name == "stars":
        try:
            n = int(float(str(value).strip()))
        except Exception:
            return _escape(_stringify(value))
        n = max(0, min(5, n))
        return "\u2605" * n + "\u2606" * (5 - n)
    if name == "json":
        return json.dumps(_stringify(value), ensure_ascii=False)[1:-1]
    if name == "up":
        return _escape(_stringify(value).upper())
    return _escape(_stringify(value))


def _extract_block(tpl, pos):
    """Возвращает (тело, else-ветка, новая_позиция) для блока #each/#if/#unless."""
    depth = 0
    main, alt = [], []
    cur = main
    seen_else = False
    p = pos
    while True:
        m = _TAG_RE.search(tpl, p)
        if not m:
            cur.append(tpl[p:])
            return "".join(main), ("".join(alt) if seen_else else ""), len(tpl)
        expr, _raw = _tag_expr(m)
        cur.append(tpl[p:m.start()])
        p = m.end()
        if expr.startswith("#each ") or expr.startswith("#if ") or expr.startswith("#unless "):
            depth += 1
            cur.append(m.group(0))
        elif expr in ("/each", "/if", "/unless"):
            if depth == 0:
                return "".join(main), ("".join(alt) if seen_else else ""), p
            depth -= 1
            cur.append(m.group(0))
        elif expr == "else" and depth == 0 and not seen_else:
            seen_else = True
            cur = alt
        else:
            cur.append(m.group(0))


def render(tpl, ctx):
    out = []
    pos = 0
    while True:
        m = _TAG_RE.search(tpl, pos)
        if not m:
            out.append(tpl[pos:])
            break
        out.append(tpl[pos:m.start()])
        token = m.group(0)
        expr, is_raw = _tag_expr(m)
        pos = m.end()

        if expr.startswith("#each "):
            body, _alt, pos = _extract_block(tpl, pos)
            val = _lookup(ctx, expr[6:])
            if isinstance(val, dict):
                val = [val]
            if isinstance(val, (list, tuple)):
                total = len(val)
                for i, item in enumerate(val):
                    sub = dict(ctx)
                    sub["this"] = item
                    sub["@index"] = i + 1
                    sub["@first"] = (i == 0)
                    sub["@last"] = (i == total - 1)
                    out.append(render(body, sub))
        elif expr.startswith("#if ") or expr.startswith("#unless "):
            neg = expr.startswith("#unless ")
            body, alt, pos = _extract_block(tpl, pos)
            cond = _truthy(_lookup(ctx, expr.split(" ", 1)[1]))
            if neg:
                cond = not cond
            out.append(render(body if cond else alt, ctx))
        elif expr.startswith("#"):
            _b, _a, pos = _extract_block(tpl, pos)
        elif expr.startswith(("/", "else", "!")):
            continue
        else:
            name, _, filt = expr.partition("|")
            val = _lookup(ctx, name)
            if is_raw or filt.strip() == "raw":
                out.append(_stringify(val))
            else:
                out.append(_apply_filter(filt, val))
    return "".join(out)


# ============================================================
#  РАБОТА С ДАННЫМИ
# ============================================================
def _json_clone(obj):
    return json.loads(json.dumps(obj, ensure_ascii=False))


def _merge_deep(base, over):
    if not isinstance(base, dict) or not isinstance(over, dict):
        return _json_clone(over)
    res = dict(base)
    for k, v in over.items():
        if k in res and isinstance(res[k], dict) and isinstance(v, dict):
            res[k] = _merge_deep(res[k], v)
        else:
            res[k] = _json_clone(v)
    return res


def _migrate(raw):
    """Приводит старые ключи из БД к новой схеме (не теряя контент)."""
    if not isinstance(raw, dict):
        return {}
    d = _json_clone(raw)

    about = d.get("about")
    if isinstance(about, dict):
        if "body" in about and "card_text" not in about:
            about["card_text"] = about.pop("text", "")
            about["text"] = about.pop("body", "")
        about.pop("body", None)

    hero = d.get("hero")
    if isinstance(hero, dict):
        if hero.get("eyebrow", "").strip() == "Мебель и кухни на заказ1":
            hero["eyebrow"] = "Мебель и кухни на заказ"
        hero.setdefault("btn1_href", "#consult")
        hero.setdefault("btn2_href", "#works")
        hero["rotation_enabled"] = False

    # Update the six legacy service pictograms already stored in Supabase.
    services = d.get("services")
    if isinstance(services, dict) and isinstance(services.get("items"), list):
        icon_updates = {
            "M3 9h18M3 9v10a1 1 0 0 0 1 1h16a1 1 0 0 0 1-1V9M3 9l2-4h14l2 4M8 9v2M12 9v2M16 9v2": "M3 9.5 12 4l9 5.5M5 10v9h14v-9M8 19v-5h8v5M3 21h18M8 10h.01M12 10h.01M16 10h.01",
            "M3 3h18v18H3zM3 8h18M8 8v13M16 8v13": "M5 3.5h14a1.5 1.5 0 0 1 1.5 1.5v15H3.5V5A1.5 1.5 0 0 1 5 3.5ZM12 4v16M7.5 8h1M15.5 8h1M7.5 12h1M15.5 12h1",
            "M12 3v18M3 12h18M5 5l14 14M19 5L5 19": "M4 20V8.5L12 3l8 5.5V20M4 20h16M8 20v-6h8v6M7 9h.01M17 9h.01",
            "M14 6l4 4M5 19l7-7M17 3l4 4-4 4-1-1-1 1-4-4 1-1-1-1 4-4z": "M14.5 6.5a4.5 4.5 0 0 0-5.8 5.8L3 18l3 3 5.7-5.7a4.5 4.5 0 0 0 5.8-5.8l-2.7 2.7-3-3 2.7-2.7Z",
            "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM12 3v18M3 12h18": "M4 7h16M4 17h16M7 4v6M11 4v3M15 4v6M19 14v6M4 4v16M20 4v16",
            "M3 12a9 9 0 1 0 9-9M3 12h6M3 12l4-4M3 12l4 4": "M20 7v5h-5M20 12a8 8 0 1 1-2.3-5.7M4 17v-5h5"
        }
        for item in services["items"]:
            if isinstance(item, dict) and str(item.get("icon") or "").strip() in icon_updates:
                item["icon"] = icon_updates[str(item.get("icon") or "").strip()]

    nav = d.get("nav")
    if isinstance(nav, dict):
        items = nav.get("items") if isinstance(nav.get("items"), list) else []
        canonical = [("Руководитель", "#about"), ("Работы", "#works"), ("Отзывы", "#reviews"), ("Услуги", "#services"), ("Как работаем", "#process"), ("Города", "#cities"), ("Контакты", "#contacts")]
        old_by_href = {str(x.get("href")): x for x in items if isinstance(x, dict)}
        nav["items"] = [{"label": label, "href": href, **{k:v for k,v in old_by_href.get(href, {}).items() if k not in ("label", "href")}} for label, href in canonical]
        if nav.get("cta_label") in ("Связаться с руководителем", "Рассчитать проект") and str(nav.get("cta_href") or "").startswith("tel:"):
            nav["cta_label"] = "Рассчитать проект"
            nav["cta_href"] = "#quiz"

    contacts = d.get("contacts")
    if isinstance(contacts, dict) and "lines" not in contacts:
        lines = _json_clone(DEFAULT_DATA.get("contacts", {}).get("lines") or [])
        if lines and contacts.get("regions"):
            lines[0]["value"] = contacts["regions"]
        if lines:
            contacts["lines"] = lines

    if "stats" in d and isinstance(d["stats"], dict):
        d["stats"].setdefault("items", _json_clone(DEFAULT_DATA.get("stats", {}).get("items") or []))
    if not isinstance(d.get("animations"), dict):
        d["animations"] = _json_clone(DEFAULT_DATA.get("animations") or {})
    else:
        for k,v in (DEFAULT_DATA.get("animations") or {}).items():
            d["animations"].setdefault(k, v)
    d.pop("lead_form", None)
    if not isinstance(d.get("quiz"), dict):
        d["quiz"] = _json_clone(DEFAULT_DATA.get("quiz") or {})
    else:
        for k, v in (DEFAULT_DATA.get("quiz") or {}).items():
            d["quiz"].setdefault(k, v)
    if not isinstance(d.get("legal_pages"), dict):
        d["legal_pages"] = _json_clone(DEFAULT_DATA.get("legal_pages") or {})
    else:
        for k, v in (DEFAULT_DATA.get("legal_pages") or {}).items():
            if not isinstance(d["legal_pages"].get(k), dict):
                d["legal_pages"][k] = _json_clone(v)
            else:
                for kk, vv in v.items():
                    d["legal_pages"][k].setdefault(kk, vv)

    if not isinstance(d.get("sections"), dict):
        d["sections"] = _json_clone(DEFAULT_DATA.get("sections") or {})
    else:
        for k,v in (DEFAULT_DATA.get("sections") or {}).items():
            d["sections"].setdefault(k, v)
    d["sections"].pop("lead_form", None)

    # Migrate only former defaults; preserve intentional CMS edits.
    if isinstance(hero, dict):
        if hero.get("title_before") == "Мебель, которая " and hero.get("title_em") == "создаёт настроение":
            hero["eyebrow"] = "Мебель, которая создаёт настроение"
            hero["title_before"] = "Кухни на заказ в "
            hero["title_em"] = "Батайске, Ростове-на-Дону и Азове"
            hero["sub"] = "Создаем кухни и корпусную мебель «под ключ» в Ростове, Батайске и Азове. Индивидуальный проект от замера до монтажа."

    return d


_BROKEN_ICON_FIXES = {
    # Регион работы: путь был склеен без пробела («18.40 0 0 5z») и не рисовался.
    "M12 3v18M3 12h18M5.6 5.6l12.8 12.8M18.4 5.6L5.6 18.40 0 0 5z":
        "M12 21s-7-5.6-7-11a7 7 0 1 1 14 0c0 5.4-7 11-7 11zM12 12.5a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5z",
    # Сайт в VK: «v12» и «1.8.9…» склеились в «v121.8.9…», иконка рисовалась искажённой.
    "M4 20h16M6 20V8l6-4 6 4v121.8.9 4.6 3.6 5.4 8.4h-3.4c-.6-2.5-2.4-4.4-4.3-4.9V19H14z":
        "M14 19c-6 0-9.5-4.5-9.7-12h3c.1 5 2.5 8 4.3 8.8V7h3v5c1.8-.2 3.6-2.6 4.2-5h3c-.6 3.4-2.8 5.8-4.6 6.6 "
        "1.8.9 4.6 3.6 5.4 8.4h-3.4c-.6-2.5-2.4-4.4-4.3-4.9V19H14z",
}


def _icon_markup(value):
    """Иконка может быть: только path (M3 9h18...), внутренностями svg (<circle/><path/>)
    или готовым <svg>. Возвращаем готовую разметку <svg>…</svg>."""
    v = str(value or "").strip()
    v = _BROKEN_ICON_FIXES.get(v, v)
    if not v:
        return ""
    if "<svg" in v:
        return v
    if "<" in v:
        return '<svg viewBox="0 0 24 24" aria-hidden="true">' + v + '</svg>'
    return '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="' + _escape(v) + '"/></svg>'


HERO_BG_URL = (
    "https://sun9-49.vkuserphoto.ru/s/v1/ig2/RbCLaYlX0UjfGuOyiCnDhJw8G_rRkOggtK6MExIDtHmCQLEPGHC_DAspZigaDB_O4BBEHbzs3k8ITAoCPjb6-XLhKCULTw.jpg"
    "?quality=95&as=32x24,48x36,72x54,108x81,160x120,240x180,360x270,480x360,540x405,640x480,720x540,1080x810,1280x960,1440x1080,1448x1086"
    "&from=bu&u=TE_W2pTTpqU4l2ktz4cbzljoi6rUIghO1fY2F9BgJX8&cs=1448x0"
)

_TG_ANCHOR_RE = re.compile(r"<a\b[^>]*(?:t\.me/|telegram)[^>]*>.*?</a>", re.I | re.S)
_TG_IMG_RE = re.compile(r"<img\b[^>]*(?:telegram)[^>]*>", re.I)


def _purge_telegram_html(html):
    """Страховка: вырезает из готового HTML любые следы Telegram."""
    low = html.lower()
    if "telegram" not in low and "t.me/" not in low:
        return html
    html = _TG_ANCHOR_RE.sub("", html)
    html = _TG_IMG_RE.sub("", html)
    chunks = re.split(r"(<[^>]+>)", html)
    for i, chunk in enumerate(chunks):
        if chunk.startswith("<"):
            continue
        chunks[i] = _no_telegram_text(chunk)
    return "".join(chunks)


def _strip_telegram(obj):
    """Убирает любые упоминания Telegram из данных CMS (строки, ссылки, элементы списков)."""
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            if "telegram" in str(k).lower():
                continue
            out[k] = _strip_telegram(v)
        return out
    if isinstance(obj, list):
        res = []
        for v in obj:
            cleaned = _strip_telegram(v)
            probe = json.dumps(cleaned, ensure_ascii=False).lower() if isinstance(cleaned, (dict, list)) else str(cleaned).lower()
            if "t.me/" in probe or "telegram" in probe:
                continue
            res.append(cleaned)
        return res
    if isinstance(obj, str):
        return _no_telegram_text(obj)
    return obj


_TG_PAIRS = (
    ("в Telegram или MAX", "в MAX"),
    ("Telegram или MAX", "MAX"),
    ("Telegram/MAX", "MAX"),
    ("Telegram / MAX", "MAX"),
    ("в Telegram", ""),
    ("Telegram", ""),
)


def _no_telegram_text(text):
    """Убирает слово Telegram из текста, не ломая фразу и пунктуацию."""
    if "telegram" not in text.lower():
        return text
    out = text
    for forig, to in _TG_PAIRS:
        out = re.sub(re.escape(forig), to, out, flags=re.I)
    out = re.sub(r"[ \t]{2,}", " ", out)
    out = re.sub(r"\s+([,.;:!?])", r"\1", out)
    out = re.sub(r"([,;:])\s*([,;:.])", r"\2", out)
    out = re.sub(r"\b(или|и)\s+(?=[.,;:!?])", "", out)
    return out.strip()


def _normalize_context(data):
    """Готовит данные к рендеру: иконки, год, домен."""
    ctx = _strip_telegram(_json_clone(data))

    # Publicly displayed rating is fixed at 5.0. Older Supabase CMS rows may
    # still contain 5.1, so normalize the render context without rewriting CMS.
    for stat in ((ctx.get("stats") or {}).get("items") or []):
        if isinstance(stat, dict) and str(stat.get("label") or "").strip().casefold() == "средняя оценка клиентов":
            stat["num"] = "5"
            stat["decimal"] = "0"
            stat["suffix"] = ""

    def fix_icons(items):
        if isinstance(items, list):
            for it in items:
                if isinstance(it, dict):
                    label = str(it.get("label") or it.get("name") or "").strip().lower()
                    href = str(it.get("href") or "").strip().lower()
                    if "max" in label or href.startswith(("https://max.ru", "http://max.ru")):
                        it["href"] = MAX_URL
                        it["icon_svg"] = '<img class="max-mark" src="https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSMjcyn3EjLZQPbqynA3RI8DJKygMgRWxAB_a3Jzl1mlA&s=10" alt="" width="20" height="20" loading="lazy" decoding="async">'
                    else:
                        it["icon_svg"] = _icon_markup(it.get("icon"))

    fix_icons((ctx.get("services") or {}).get("items"))
    fix_icons((ctx.get("guarantees") or {}).get("items"))
    contacts = ctx.get("contacts") or {}
    fix_icons(contacts.get("lines"))
    fix_icons(contacts.get("buttons"))
    fix_icons((ctx.get("footer") or {}).get("socials"))
    for r in ((ctx.get("reviews") or {}).get("items") or []):
        if isinstance(r, dict):
            nm = str(r.get("name") or "").strip()
            r["initial"] = (nm[:1] or "О").upper()
    origin = ""
    try:
        u = str(((ctx.get("brand") or {}).get("logo_url")) or ((ctx.get("seo") or {}).get("favicon_url")) or "")
        if u.startswith("http"):
            pr = urllib.parse.urlparse(u)
            origin = "{}://{}".format(pr.scheme, pr.netloc)
    except Exception:
        origin = ""
    # Если у блока нет своего номера для tel:, берём общий из brand, чтобы ссылка не была пустой.
    brand_phone = str((ctx.get("brand") or {}).get("phone_raw") or "").strip()
    for block_name in ("consult", "cta"):
        block = ctx.get(block_name)
        if isinstance(block, dict) and not str(block.get("phone_raw") or "").strip() and brand_phone:
            block["phone_raw"] = brand_phone
    # Enforce the requested MAX destination even if a stale CMS row overrides it.
    _brand = ctx.get("brand")
    if isinstance(_brand, dict):
        _brand["max"] = MAX_URL
    ctx["img_origin"] = origin
    ctx["year"] = str(date.today().year)
    ctx["domain"] = _domain(ctx)
    ctx["favicon"] = favicon_source(ctx)
    return ctx


def _domain(data=None):
    """Единый публичный адрес. Не берём устаревший домен из кэша CMS или env."""
    return "https://www.кухниостровский.рф"


def _host(data=None):
    return _domain(data).split("://", 1)[-1]


def _punycode(host):
    try:
        return host.encode("idna").decode("ascii")
    except Exception:
        return host


def _domain_ascii(data=None):
    """ASCII/IDNA-форма канонического домена для HTTP Location headers."""
    return "https://" + _punycode(_host(data))


# ============================================================
#  SUPABASE (REST + Storage, на стандартной библиотеке)
# ============================================================
def _http(method, url, payload=None, headers=None, timeout=HTTP_TIMEOUT, raw_body=None):
    data = raw_body
    if payload is not None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(url, data=data, method=method)
    if payload is not None:
        req.add_header("Content-Type", "application/json")
    for k, v in (headers or {}).items():
        req.add_header(k, v)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read()
            try:
                return r.status, json.loads(body.decode("utf-8")) if body else None, body
            except Exception:
                return r.status, None, body
    except urllib.error.HTTPError as e:
        body = e.read()
        try:
            return e.code, json.loads(body.decode("utf-8")), body
        except Exception:
            return e.code, None, body
    except Exception as e:
        return 0, None, str(e).encode("utf-8")


def _sb_headers():
    key = SUPABASE_SERVICE or SUPABASE_ANON
    return {"apikey": key, "Authorization": "Bearer " + key}


def _fetch_from_supabase(timeout=3):
    """Read selected backend without exposing credentials."""
    if USE_POSTGRES:
        return postgres_store.fetch_content(timeout)
    if not SUPABASE_URL:
        return None, False
    url = "{}/rest/v1/{}?id=eq.{}&select=data".format(SUPABASE_URL, DATA_TABLE, DATA_ROW_ID)
    keys = [k for k in (SUPABASE_SERVICE, SUPABASE_ANON) if k]
    for i, key in enumerate(keys):
        st, js, body = _http("GET", url, headers={"apikey": key, "Authorization": "Bearer " + key}, timeout=timeout)
        if st == 200 and isinstance(js, list):
            if js and isinstance(js[0].get("data"), dict) and js[0]["data"]:
                return js[0]["data"], True
            return None, True
        print("[sb] read({}): HTTP {} {}".format("service" if i == 0 else "anon", st, (body or b"")[:200]), flush=True)
    return None, False


def _save_to_supabase(data):
    if USE_POSTGRES:
        return postgres_store.write_content(data)
    if not SUPABASE_URL:
        return False
    key = SUPABASE_SERVICE or SUPABASE_ANON
    if not key:
        return False
    url = "{}/rest/v1/{}".format(SUPABASE_URL, DATA_TABLE)
    headers = {"apikey": key, "Authorization": "Bearer " + key,
               "Prefer": "resolution=merge-duplicates,return=minimal"}
    st, js, body = _http("POST", url, payload=[{"id": DATA_ROW_ID, "data": data}], headers=headers, timeout=7)
    if 200 <= st < 300:
        print("[save] OK: записано в Supabase ({} КБ)".format(len(json.dumps(data, ensure_ascii=False)) // 1024), flush=True)
        return True
    print("[save] FAIL: HTTP {} {}".format(st, (body or b"")[:300]), flush=True)
    return False


BACKUP_BUCKET = os.environ.get("SUPABASE_BACKUP_BUCKET", "site-backups")
_bucket_state = {"checked": {}, "ok": {}, "reason": {}}
_bucket_lock = threading.Lock()


def _bucket_ensure(name=None, public=True):
    name = name or BUCKET
    if USE_POSTGRES:
        try:
            _pg_prepare()
            _bucket_state["checked"][name] = True
            _bucket_state["ok"][name] = True
            _bucket_state["reason"][name] = "PostgreSQL"
            return True
        except Exception:
            _bucket_state["checked"][name] = True
            _bucket_state["ok"][name] = False
            _bucket_state["reason"][name] = "PostgreSQL недоступен"
            return False
    with _bucket_lock:
        if _bucket_state["ok"].get(name):
            return _bucket_state["ok"].get(name, False)
        _bucket_state["checked"][name] = True
        if not SUPABASE_URL:
            _bucket_state["ok"][name] = False
            _bucket_state["reason"][name] = "Не задан SUPABASE_URL"
            return False
        if not SUPABASE_SERVICE:
            _bucket_state["ok"][name] = False
            _bucket_state["reason"][name] = "Не задан SUPABASE_SERVICE_KEY: для управления Storage нужен service role key"
            return False
        base = SUPABASE_URL + "/storage/v1/bucket"
        st, js, body = _http("GET", base + "/" + urllib.parse.quote(name, safe=""), headers=_sb_headers(), timeout=5)
        if st == 200:
            if name == BACKUP_BUCKET and (not isinstance(js, dict) or js.get('public') is not False):
                return False
            _bucket_state["ok"][name] = True
            _bucket_state["reason"][name] = "Бакет доступен"
            return True
        if st not in (404,):
            _bucket_state["reason"][name] = "Проверка бакета: HTTP {} — {}".format(st or "сетевая ошибка", (body or b"")[:180].decode("utf-8", "replace"))
        st2, js2, body2 = _http("POST", base, payload={"id": name, "name": name, "public": bool(public)},
                             headers=_sb_headers(), timeout=5)
        _bucket_state["ok"][name] = st2 in (200, 201, 409)
        if _bucket_state["ok"][name]:
            _bucket_state["reason"][name] = "Бакет создан или уже существует"
        else:
            _bucket_state["reason"][name] = "Не удалось получить/создать бакет: HTTP {} — {}".format(st2 or "сетевая ошибка", (body2 or b"")[:220].decode("utf-8", "replace"))
        print("[storage] бакет {}: HTTP {} {}".format(name, st2, (body2 or b"")[:200]), flush=True)
        return _bucket_state["ok"][name]


def _storage_put(bucket, name, blob, mime="application/json", upsert=True):
    if USE_POSTGRES:
        return postgres_store.put_asset(bucket, name, blob, mime, overwrite=upsert) if _bucket_ensure(bucket, public=False) else None
    if not _bucket_ensure(bucket, public=False):
        return None
    url = "{}/storage/v1/object/{}/{}".format(SUPABASE_URL, bucket, name)
    headers = _sb_headers()
    headers.update({"Content-Type": mime, "x-upsert": "true" if upsert else "false"})
    st, js, body = _http("POST", url, headers=headers, raw_body=blob, timeout=45)
    if 200 <= st < 300:
        return name
    print("[storage] put {}: HTTP {} {}".format(name, st, (body or b"")[:200]), flush=True)
    return None


def _storage_get(bucket, name, timeout=30):
    if USE_POSTGRES:
        record = postgres_store.get_asset(bucket, name)
        return record[0] if record else None
    url = "{}/storage/v1/object/{}/{}".format(SUPABASE_URL, bucket, name)
    st, js, body = _http("GET", url, headers=_sb_headers(), timeout=timeout)
    return body if st == 200 else None


def _storage_list_bucket(bucket, limit=200):
    if USE_POSTGRES:
        return [{"id": item["name"], "name": item["name"]} for item in postgres_store.list_assets(bucket, limit)]
    if not _bucket_ensure(bucket, public=False):
        return []
    url = "{}/storage/v1/object/list/{}".format(SUPABASE_URL, bucket)
    payload = {"prefix": "", "limit": limit, "offset": 0, "sortBy": {"column": "name", "order": "desc"}}
    st, js, body = _http("POST", url, payload=payload, headers=_sb_headers(), timeout=20)
    if st == 200 and isinstance(js, list):
        return [it for it in js if isinstance(it, dict) and it.get("id") and it.get("name")]
    return []


def _storage_delete(bucket, names):
    if USE_POSTGRES:
        return postgres_store.remove_assets(bucket, names)
    if not names:
        return False
    url = "{}/storage/v1/object/{}".format(SUPABASE_URL, bucket)
    st, js, body = _http("DELETE", url, payload={"prefixes": list(names)}, headers=_sb_headers(), timeout=20)
    return 200 <= st < 300


def _storage_public_url(name):
    if USE_POSTGRES:
        return postgres_store.asset_url(BUCKET, name)
    return "{}/storage/v1/object/public/{}/{}".format(SUPABASE_URL, BUCKET, name)


def _lead_upload_fast(filename, blob, mime):
    """Persist lead media in selected storage backend."""
    if USE_POSTGRES:
        if not _bucket_ensure():
            return None
        name = "lead-" + uuid.uuid4().hex + "-" + re.sub(r"[^a-zA-Z0-9._-]", "-", os.path.basename(filename or "file"))[-70:]
        saved = postgres_store.put_asset(BUCKET, name, blob, mime)
        return postgres_store.asset_url(BUCKET, name) if saved else None
    ext=os.path.splitext(filename or "")[1].lower()
    if ext not in (".jpg",".jpeg",".png",".webp",".gif",".pdf"):
        ext={"image/png":".png","image/webp":".webp","image/gif":".gif","application/pdf":".pdf"}.get(mime,".jpg")
    safe=re.sub(r"[^a-zA-Z0-9._-]","-",os.path.basename(filename or "file"))[-70:]
    name="{}-{}-{}".format(date.today().isoformat(),uuid.uuid4().hex[:10],safe)
    # Сначала пробуем Supabase напрямую с коротким таймаутом.
    if SUPABASE_URL and (SUPABASE_SERVICE or SUPABASE_ANON):
        try:
            url="{}/storage/v1/object/{}/{}".format(SUPABASE_URL,BUCKET,name)
            h=_sb_headers();h.update({"Content-Type":mime,"x-upsert":"true","Cache-Control":"max-age=31536000"})
            st,js,body=_http("POST",url,headers=h,raw_body=blob,timeout=4)
            if 200<=st<300:return _storage_public_url(name)
        except Exception as e:print("[lead-storage] fast upload: {}".format(e),flush=True)
    # Резерв: локально, чтобы заявка не терялась из-за временного падения Storage.
    try:
        root=os.path.join(ROOT,"lead_media");os.makedirs(root,exist_ok=True)
        path=os.path.join(root,name)
        with open(path,"wb") as f:f.write(blob)
        return "/lead-media/"+urllib.parse.quote(name)
    except Exception as e:
        print("[lead-storage] local fallback: {}".format(e),flush=True)
        return None


def _storage_upload(filename, blob, mime):
    if USE_POSTGRES:
        if not _bucket_ensure():
            return None
        ext = os.path.splitext(filename or "")[1].lower()
        if ext not in (".jpg", ".jpeg", ".png", ".webp", ".gif", ".svg", ".avif", ".ico"):
            ext = {"image/png": ".png", "image/webp": ".webp", "image/gif": ".gif", "image/svg+xml": ".svg"}.get(mime, ".jpg")
        name = date.today().isoformat() + "-" + secrets.token_hex(6) + ext
        saved = postgres_store.put_asset(BUCKET, name, blob, mime)
        return postgres_store.asset_url(BUCKET, name) if saved else None
    if not _bucket_ensure():
        return None
    ext = os.path.splitext(filename or "")[1].lower()
    if ext not in (".jpg", ".jpeg", ".png", ".webp", ".gif", ".svg", ".avif", ".ico"):
        ext = {"image/png": ".png", "image/webp": ".webp", "image/gif": ".gif", "image/svg+xml": ".svg"}.get(mime, ".jpg")
    name = "{}-{}{}".format(date.today().isoformat(), secrets.token_hex(6), ext)
    url = "{}/storage/v1/object/{}/{}".format(SUPABASE_URL, BUCKET, name)
    headers = _sb_headers()
    headers.update({"Content-Type": mime, "x-upsert": "true", "Cache-Control": "max-age=31536000"})
    st, js, body = _http("POST", url, headers=headers, raw_body=blob, timeout=45)
    if 200 <= st < 300:
        return _storage_public_url(name)
    print("[storage] upload: HTTP {} {}".format(st, (body or b"")[:200]), flush=True)
    return None


def _storage_list(limit=120):
    if USE_POSTGRES:
        return postgres_store.list_assets(BUCKET, limit)
    if not _bucket_ensure():
        return []
    url = "{}/storage/v1/object/list/{}".format(SUPABASE_URL, BUCKET)
    payload = {"prefix": "", "limit": limit, "offset": 0, "sortBy": {"column": "created_at", "order": "desc"}}
    st, js, body = _http("POST", url, payload=payload, headers=_sb_headers(), timeout=20)
    if st == 200 and isinstance(js, list):
        out = []
        for it in js:
            if not isinstance(it, dict):
                continue
            nm = it.get("name")
            if nm and it.get("id"):          # пропускаем папки
                out.append({"name": nm, "url": _storage_public_url(nm)})
        return out
    return []


# ============================================================
#  ЗАЯВКИ С САЙТА + ЖУРНАЛ
# ============================================================
LEADS_FILE = "leads.json"
AUDIT_FILE = "audit.json"
_leads_lock = threading.Lock()
_audit_lock = threading.Lock()
_private_cache = {}
_private_cache_lock = threading.Lock()
_private_cloud_lock = threading.Lock()


def _private_local_path(filename):
    # Файлы лежат рядом с сервером и никогда не раздаются как статика.
    return os.path.join(ROOT, "." + filename)


def _private_read_local(filename):
    """Читает локальную копию приватного файла; None, если её нет или она битая."""
    try:
        path = _private_local_path(filename)
        if path and os.path.isfile(path):
            with open(path, "r", encoding="utf-8") as stream:
                return json.load(stream)
    except Exception as exc:
        print("[private-json] local read {}: {}".format(filename, exc), flush=True)
    return None


def _private_write_local(filename, obj):
    """Пишет локальную копию атомарно: она переживает сбой облака и рестарт."""
    try:
        path = _private_local_path(filename)
        if not path:
            return False
        tmp = path + ".tmp"
        with open(tmp, "wb") as stream:
            stream.write(json.dumps(obj, ensure_ascii=False, indent=1).encode("utf-8"))
        os.replace(tmp, path)
        return True
    except Exception as exc:
        print("[private-json] local write {}: {}".format(filename, exc), flush=True)
        return False


def _private_read_cloud(filename):
    """Read private JSON from selected backend."""
    if USE_POSTGRES:
        return postgres_store.read_private(filename)
    if not SUPABASE_SERVICE:
        return None
    try:
        blob = _storage_get(BACKUP_BUCKET, filename)
        if not blob:
            return None
        if isinstance(blob, bytes):
            blob = blob.decode("utf-8")
        return json.loads(blob)
    except Exception as exc:
        print("[private-json] cloud read {}: {}".format(filename, exc), flush=True)
        return None


def _merge_records(*sources):
    """Объединяет списки записей без потерь: свежие сверху, дубликаты по id/дате."""
    merged, seen = [], set()
    for source in sources:
        if not isinstance(source, list):
            continue
        for item in source:
            if not isinstance(item, dict):
                continue
            key = str(item.get("id") or "")
            if not key:
                key = "|".join(str(item.get(k) or "") for k in ("at", "name", "phone", "message"))
            if key in seen:
                continue
            seen.add(key)
            merged.append(item)
    merged.sort(key=lambda row: str(row.get("at") or ""), reverse=True)
    return merged


def _private_json_get(filename, default):
    """Return private state from the selected durable backend."""
    if USE_POSTGRES:
        # Never mix stale, container-local leads with the authoritative DB.
        record = postgres_store.read_private(filename)
        if record is None:
            return _json_clone(default)
        return _json_clone(record)
    local = _private_read_local(filename)
    with _private_cache_lock:
        cached = _json_clone(_private_cache.get(filename))
    cloud = _private_read_cloud(filename)

    lists = [row for row in (local, cloud, cached) if isinstance(row, list)]
    if lists:
        obj = _merge_records(*lists)
    elif cloud is not None:
        obj = cloud
    elif local is not None:
        obj = local
    elif cached is not None:
        obj = cached
    else:
        return _json_clone(default)

    with _private_cache_lock:
        _private_cache[filename] = _json_clone(obj)
    return obj


def _private_json_put(filename, obj):
    """Сохраняет приватные данные во все доступные копии: диск, память, облако.

    Раньше сбой облака отменял запись целиком и заявка с сайта терялась.
    Теперь достаточно любой успешной копии.
    """
    stored = False
    with _private_cloud_lock:
        if USE_POSTGRES:
            # PostgreSQL must commit; a local ephemeral file is only a mirror.
            stored = postgres_store.write_private(filename, obj)
            if stored:
                _private_write_local(filename, obj)
                with _private_cache_lock:
                    _private_cache[filename] = _json_clone(obj)
            return stored
        if _private_write_local(filename, obj):
            stored = True
        if SUPABASE_SERVICE:
            try:
                blob = json.dumps(obj, ensure_ascii=False, indent=1).encode("utf-8")
                if _storage_put(BACKUP_BUCKET, filename, blob):
                    stored = True
            except Exception as exc:
                print("[private-json] cloud write {}: {}".format(filename, exc), flush=True)
        with _private_cache_lock:
            _private_cache[filename] = _json_clone(obj)
    return stored


def _load_leads():
    try:
        items = _private_json_get(LEADS_FILE, [])
    except Exception as exc:
        print("[leads] read failed: {}".format(exc), flush=True)
        with _private_cache_lock:
            items = _private_cache.get(LEADS_FILE, [])
    return items if isinstance(items, list) else []


def _save_leads(items):
    return _private_json_put(LEADS_FILE, items[:500])


def _add_lead(name, phone, message, page, ip="", extra=None, ua=""):
    now = time.strftime("%Y-%m-%dT%H:%M:%S")
    ip_hash = hashlib.sha256((ip + "::" + (_session_secret().hex()[:16])).encode("utf-8")).hexdigest()[:16] if ip else ""
    extra = extra if isinstance(extra, dict) else {}
    item = {
        "id": uuid.uuid4().hex[:12], "client_token": secrets.token_urlsafe(18), "at": now, "name": name[:120],
        "phone": phone[:80], "message": message[:1000], "page": page[:300],
        "ip_hash": ip_hash, "ip": (ip or "")[:64], "ua": (ua or "")[:220], "read": False,
        "status": extra.get("status") or "new", "responsible": extra.get("responsible") or "",
        "priority": extra.get("priority") or "normal", "source": extra.get("source") or "site",
        "city": extra.get("city") or "", "furniture_type": extra.get("furniture_type") or "",
        "contact_method": extra.get("contact_method") or "Звонок",
        "personal_data_consent": bool(extra.get("personal_data_consent")),
        "personal_data_consent_at": extra.get("personal_data_consent_at") or "",
        "notes": extra.get("notes") or "", "photo_url": extra.get("photo_url") or "",
        "attachments": extra.get("attachments") or [], "style": extra.get("style") or "", "color": extra.get("color") or "",
        "shape": extra.get("shape") or "", "sections_count": extra.get("sections_count") or "", "appliances": extra.get("appliances") or "",
        "facade": extra.get("facade") or "", "countertop": extra.get("countertop") or "", "handle": extra.get("handle") or "",
        "additional": extra.get("additional") or "",
        "dimensions": extra.get("dimensions") or "", "details": extra.get("details") or "",
        "repeat_client": bool(extra.get("repeat_client")), "client_no_answer": bool(extra.get("client_no_answer")),
    }
    with _leads_lock:
        items = _load_leads()
        items.insert(0, item)
        ok = _save_leads(items)
    return item if ok else None


def _get_leads():
    with _leads_lock:
        return _load_leads()


def _mark_lead(lead_id=None, read=True):
    changed = False
    with _leads_lock:
        items = _load_leads()
        for it in items:
            if lead_id is None or str(it.get("id")) == str(lead_id):
                if bool(it.get("read")) != bool(read):
                    it["read"] = bool(read)
                    changed = True
                if lead_id is not None:
                    break
        if changed:
            _save_leads(items)
    return changed


def _audit(action, who="", details=""):
    item = {"at": time.strftime("%Y-%m-%dT%H:%M:%S"), "action": str(action)[:80],
            "who": str(who)[:100], "details": str(details)[:500]}
    try:
        _append_audit(item)
    except (ValueError, OSError):
        print("Audit storage unavailable", flush=True)


def _append_audit(item):
    with _audit_lock:
        items = _private_json_get(AUDIT_FILE, [])
        if not isinstance(items, list):
            items = []
        items.insert(0, item)
        _private_json_put(AUDIT_FILE, items[:300])


def _get_audit():
    with _audit_lock:
        items = _private_json_get(AUDIT_FILE, [])
    return items if isinstance(items, list) else []


# ============================================================
#  СОТРУДНИКИ, РОЛИ И 2FA
# ============================================================
def _employees():
    x=_private_json_get(EMPLOYEES_FILE,[]); return x if isinstance(x,list) else []
def _save_employees(x): return _private_json_put(EMPLOYEES_FILE,x[-200:])
def _hash_password(password,salt=None):
    salt=salt or secrets.token_hex(16); return salt+"$"+hashlib.pbkdf2_hmac("sha256",str(password).encode(),salt.encode(),180000).hex()
def _verify_password(password,stored):
    try:
        salt,dig=str(stored).split("$",1); cur=hashlib.pbkdf2_hmac("sha256",str(password).encode(),salt.encode(),180000).hex(); return hmac.compare_digest(cur,dig)
    except Exception:return False
def _b32_secret(): return base64.b32encode(secrets.token_bytes(20)).decode().rstrip("=")
def _totp(secret,counter=None):
    counter=int(time.time())//30 if counter is None else counter; raw=base64.b32decode(secret+"="*(-len(secret)%8),casefold=True); d=hmac.new(raw,int(counter).to_bytes(8,"big"),hashlib.sha1).digest(); o=d[-1]&15; n=((d[o]&127)<<24)|(d[o+1]<<16)|(d[o+2]<<8)|d[o+3]; return str(n%1000000).zfill(6)
def _totp_ok(secret,code):
    code=re.sub(r"\D","",str(code or "")); c=int(time.time())//30; return len(code)==6 and bool(secret) and any(hmac.compare_digest(_totp(secret,c+i),code) for i in (-1,0,1))
def _twofa():
    x=_private_json_get(TWOFA_FILE,{}); return x if isinstance(x,dict) else {}
def _save_twofa(x): return _private_json_put(TWOFA_FILE,x)
def _ensure_leader_2fa():
    x=_twofa()
    if not x.get("leader_secret"): x={"leader_secret":_b32_secret(),"leader_enabled":False}; _save_twofa(x)
    return x
def _auth_user(login,password,code=""):
    if ADMIN_LOGIN_ENV and ADMIN_PASSWORD_ENV and hmac.compare_digest(str(login).encode("utf-8"),str(ADMIN_LOGIN_ENV).encode("utf-8")) and hmac.compare_digest(str(password).encode("utf-8"),str(ADMIN_PASSWORD_ENV).encode("utf-8")):
        x=_ensure_leader_2fa()
        if x.get("leader_enabled") and not _totp_ok(x.get("leader_secret"),code): return None,"Требуется код 2FA"
        return {"login":ADMIN_LOGIN_ENV,"role":"leader","name":"Руководитель","permissions":["*"]},None
    for e in _employees():
        if isinstance(e,dict) and str(e.get("login"))==str(login) and _verify_password(password,e.get("password_hash","")):
            if e.get("disabled"): return None,"Учётная запись отключена"
            if e.get("twofa_enabled") and not _totp_ok(e.get("twofa_secret"),code): return None,"Требуется код 2FA"
            return {"login":e.get("login"),"role":e.get("role","manager"),"name":e.get("name") or login,"permissions":e.get("permissions") or []},None
    return None,"Неверный логин или пароль"
def _can(u,p): return bool(u and (u.get("role")=="leader" or p in (u.get("permissions") or []) or "*" in (u.get("permissions") or [])))

def _session_identity(token):
    if not token or "." not in token:return None
    with _auth_lock:
        if _sessions.get(token, 0) <= time.time():
            return None
    body,_,sig=token.rpartition(".")
    try:
        payload=base64.urlsafe_b64decode(body+"="*(-len(body)%4)).decode(); good=hmac.new(_session_secret(),payload.encode(),hashlib.sha256).hexdigest()[:32]
        if not hmac.compare_digest(good,sig):return None
        a=payload.split("|")
        if len(a)==2: login,role,exp=ADMIN_LOGIN_ENV,"leader",int(a[1])
        else: login,role,exp=a[0],a[1],int(a[2])
        if exp<=time.time():return None
        if login and ADMIN_PASSWORD_ENV and login==ADMIN_LOGIN_ENV:return {"login":login,"role":"leader","name":"Руководитель","permissions":["*"]}
        for e in _employees():
            if isinstance(e,dict) and e.get("login")==login and not e.get("disabled"):
                return {"login":login,"role":e.get("role",role),"name":e.get("name") or login,"permissions":e.get("permissions") or []}
    except Exception:pass
    return None
# ============================================================
#  AI (YandexGPT / GigaChat)
# ============================================================
def _ai_yandex(system, user, max_tokens=700):
    if not (YANDEX_API_KEY and FOLDER_ID):
        return None, "нет YANDEX_API_KEY / FOLDER_ID"
    url = "https://llm.api.cloud.yandex.net/foundationModels/v1/completion"
    payload = {
        "modelUri": "gpt://{}/yandexgpt-lite/latest".format(FOLDER_ID),
        "completionOptions": {"stream": False, "temperature": 0.55, "maxTokens": str(int(max_tokens))},
        "messages": [{"role": "system", "text": system}, {"role": "user", "text": user}],
    }
    st, js, body = _http("POST", url, payload=payload,
                         headers={"Authorization": "Api-Key " + YANDEX_API_KEY}, timeout=60)
    if st == 200 and isinstance(js, dict):
        try:
            return js["result"]["alternatives"][0]["message"]["text"], None
        except Exception:
            return None, "неожиданный ответ YandexGPT"
    return None, "YandexGPT HTTP {}: {}".format(st, (body or b"")[:200])


_gc = {"token": "", "exp": 0.0}
_gc_lock = threading.Lock()


def _gigachat_token():
    with _gc_lock:
        if _gc["token"] and _gc["exp"] > time.time() + 60:
            return _gc["token"], None
        if not GIGACHAT_AUTH_KEY:
            return None, "нет GIGACHAT_AUTH_KEY"
        req = urllib.request.Request("https://ngw.devices.sberbank.ru:9443/api/v2/oauth",
                                     data=b"scope=GIGACHAT_API_PERS", method="POST")
        req.add_header("Content-Type", "application/x-www-form-urlencoded")
        req.add_header("Accept", "application/json")
        req.add_header("RqUID", str(uuid.uuid4()))
        req.add_header("Authorization", "Basic " + GIGACHAT_AUTH_KEY)
        ctx = ssl._create_unverified_context()   # у Сбера собственный корневой сертификат
        try:
            with urllib.request.urlopen(req, timeout=25, context=ctx) as r:
                js = json.loads(r.read().decode("utf-8"))
            tok = js.get("access_token")
            if not tok:
                return None, "GigaChat: нет access_token"
            _gc["token"] = tok
            exp = js.get("expires_at")
            _gc["exp"] = (float(exp) / 1000.0) if exp else (time.time() + 1500)
            return tok, None
        except urllib.error.HTTPError as e:
            return None, "GigaChat oauth HTTP {}: {}".format(e.code, e.read()[:200])
        except Exception as e:
            return None, "GigaChat oauth: {}".format(e)


def _ai_gigachat(system, user, max_tokens=700):
    tok, err = _gigachat_token()
    if not tok:
        return None, err
    url = "https://gigachat.devices.sberbank.ru/api/v1/chat/completions"
    payload = {"model": "GigaChat", "temperature": 0.6, "max_tokens": int(max_tokens),
               "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Content-Type", "application/json")
    req.add_header("Accept", "application/json")
    req.add_header("Authorization", "Bearer " + tok)
    try:
        with urllib.request.urlopen(req, timeout=60, context=ssl._create_unverified_context()) as r:
            js = json.loads(r.read().decode("utf-8"))
        return js["choices"][0]["message"]["content"], None
    except urllib.error.HTTPError as e:
        return None, "GigaChat HTTP {}: {}".format(e.code, e.read()[:200])
    except Exception as e:
        return None, "GigaChat: {}".format(e)


def _ai_generate(system, user, max_tokens=700):
    order = ["yandex", "gigachat"] if AI_PROVIDER == "auto" else [AI_PROVIDER]
    errors = []
    for p in order:
        if p == "yandex":
            text, err = _ai_yandex(system, user, max_tokens)
        elif p == "gigachat":
            text, err = _ai_gigachat(system, user, max_tokens)
        else:
            continue
        if text:
            return _clean_ai(text), p, None
        if err:
            errors.append(err)
    return None, None, "; ".join(errors) or "AI не настроен (нет ключей)"


def _clean_ai(text):
    t = (text or "").strip()
    t = re.sub(r"^(?:вариант\s*\d+\s*[:.\-]\s*)", "", t, flags=re.I)
    t = re.sub(r"^\*\*(.+?)\*\*$", r"\1", t)
    t = t.strip().strip('"').strip("«»").strip()
    t = re.sub(r"^(?:Title|Заголовок|Description|Описание|Keywords|Ключевые слова|Текст)\s*[:：]\s*", "", t, flags=re.I)
    return t.replace("**", "").strip()


def _ai_ask(data, task, path, value):
    brand = data.get("brand") or {}
    cities = ", ".join([c.get("name", "") for c in ((data.get("cities") or {}).get("items") or []) if isinstance(c, dict)])
    services = ", ".join([s.get("title", "") for s in ((data.get("services") or {}).get("items") or []) if isinstance(s, dict)])
    seo = data.get("seo") or {}
    base = ("Компания: {}. Города: {}. Услуги: {}. Телефон: {}. Сайт: {}."
            .format(brand.get("name", "Кухни Островский"), cities or "Ростов-на-Дону, Батайск, Азов",
                    services or "кухни и корпусная мебель на заказ",
                    brand.get("phone", ""), seo.get("domain") or DOMAIN))
    system = ("Ты опытный русскоязычный копирайтер и SEO-специалист для локального бизнеса "
              "(мебель на заказ). Пиши живым, конкретным языком, без воды, без markdown, "
              "без кавычек вокруг ответа, без слова «Вариант». Отвечай ТОЛЬКО готовым текстом.")
    user = base + "\nБез emoji. Не выдумывай цены, сроки и проценты.\n\n"
    if task == "seo_title":
        user += "Составь SEO Title (title страницы) до 65 символов: название компании + услуга + 2 города + выгода. Верни одну строку."
    elif task == "seo_description":
        user += ("Составь meta description до 160 символов: что делаем, где, выгода (бесплатный замер и проект), "
                 "телефон в конце. Верни одну строку.")
    elif task == "seo_keywords":
        user += "Составь 12-15 ключевых фраз через запятую (поисковые запросы по кухням и мебели на заказ в этих городах)."
    elif task == "hero_sub":
        user += "Напиши подзаголовок на главном экране: 1-2 предложения, до 220 символов, про кухни и корпусную мебель под ключ."
    elif task == "about_text":
        user += "Напиши блок «о нас» (3-4 предложения, до 400 символов) от лица руководителя мастерской."
    elif task == "service_text":
        user += "Опиши услугу одним предложением до 130 символов. Название услуги: " + (value or "")
    elif task == "city_text":
        user += "Напиши одно предложение до 120 символов про работу в городе: " + (value or "")
    elif task == "cta_text":
        user += "Напиши короткий призыв к действию (1-2 предложения, до 180 символов) с приглашением позвонить."
    elif task == "watermark":
        user += "Придумай ОДНО короткое слово (до 10 символов) для фоновой надписи секции сайта на тему: " + (value or "мебель")
    elif task == "shorten":
        user += "Сократи текст до 1-2 предложений, сохранив смысл и ключевые слова:\n" + (value or "")
    elif task == "expand":
        user += "Дополни и улучши текст (до 3 предложений), сохранив смысл:\n" + (value or "")
    else:
        user += "Улучши текст: убери ошибки и воду, сделай живее, сохрани смысл и длину:\n" + (value or "")
    return system, user


# ============================================================
#  КЭШ ДАННЫХ, СЕССИИ
# ============================================================
_data_lock = threading.Lock()
_data_cache = None
_cache_ts = 0.0
_db_state = {"read": None, "write": None}

_auth_lock = threading.Lock()
_sessions = {}
_login_fails = {}


_signing_key = secrets.token_bytes(32)


def _session_secret():
    return _signing_key


def _new_session(user=None):
    user = user or {"login": ADMIN_LOGIN_ENV, "role": "leader"}
    exp = int(time.time()) + SESSION_TTL
    payload = "|".join([user["login"], user["role"], str(exp), secrets.token_hex(16)])
    sig = hmac.new(_session_secret(), payload.encode(), hashlib.sha256).hexdigest()[:32]
    token = base64.urlsafe_b64encode(payload.encode()).decode().rstrip("=") + "." + sig
    with _auth_lock:
        for old in [k for k, end in _sessions.items() if end <= time.time()]:
            del _sessions[old]
        _sessions[token] = exp
    return token


def _check_session(token): return _session_identity(token) is not None

def _drop_session(token):
    if token:
        with _auth_lock:
            _sessions.pop(token, None)


def _login_blocked(ip):
    with _auth_lock:
        rec = _login_fails.get(ip)
        if not rec:
            return False
        cnt, until = rec
        if until and until < time.time():
            _login_fails.pop(ip, None)
            return False
        return cnt >= 8


def _login_note(ip, ok):
    with _auth_lock:
        if ok:
            _login_fails.pop(ip, None)
            return
        cnt, _ = _login_fails.get(ip, (0, 0))
        _login_fails[ip] = (cnt + 1, time.time() + 600)


def load_fresh():
    """Читает БД синхронно. Если БД недоступна — последний кэш или дефолты."""
    global _data_cache, _cache_ts
    raw, ok = _fetch_from_supabase()
    _db_state["read"] = ok
    with _data_lock:
        if not ok:
            if _data_cache is not None:
                _cache_ts = time.time()
                print("[load] БД недоступна — отдаю кэш", flush=True)
                return _data_cache
            base_defaults = _merge_deep(DEFAULT_DATA, GITHUB_CMS_SNAPSHOT if isinstance(GITHUB_CMS_SNAPSHOT, dict) else {})
            _data_cache = _json_clone(base_defaults)
            _cache_ts = time.time()
            print("[load] БД недоступна — дефолтный контент", flush=True)
            return _data_cache
        if raw is None:
            base_defaults = _merge_deep(DEFAULT_DATA, GITHUB_CMS_SNAPSHOT if isinstance(GITHUB_CMS_SNAPSHOT, dict) else {})
            data = _json_clone(base_defaults)
            print("[load] строка в БД пустая — дефолтный контент", flush=True)
        else:
            db_data = _merge_deep(DEFAULT_DATA, _migrate(raw))
            embedded = _merge_deep(DEFAULT_DATA, GITHUB_CMS_SNAPSHOT if isinstance(GITHUB_CMS_SNAPSHOT, dict) else {})
            # После редеплоя GitHub-снимок может быть новее базы (например, если
            # Supabase временно не отвечал во время сохранения из админки).
            db_rev = _meta_of(db_data)["rev"]
            embedded_rev = _meta_of(embedded)["rev"]
            data = db_data if USE_POSTGRES else (embedded if embedded_rev > db_rev else db_data)
            print("[load] из БД: {} разделов · rev db={} github={}".format(len(raw), db_rev, embedded_rev), flush=True)
        _data_cache = data
        _cache_ts = time.time()
        _bump_data_sig()
    return data


_refresh_lock = threading.Lock()
_refreshing = [False]


def _bg_refresh():
    try:
        load_fresh()
    except Exception as e:
        print("[load] фон-обновление: {}".format(e), flush=True)
    finally:
        _refreshing[0] = False


def _prime_cache():
    global _data_cache, _cache_ts
    with _data_lock:
        if _data_cache is None:
            base = _merge_deep(DEFAULT_DATA, GITHUB_CMS_SNAPSHOT if isinstance(GITHUB_CMS_SNAPSHOT, dict) else {})
            _data_cache = _json_clone(base); _cache_ts = time.time(); _bump_data_sig()
        return _data_cache


def load_data():
    """Отдаёт локальный снимок мгновенно; Supabase обновляет его в фоне."""
    global _cache_ts
    with _data_lock:
        cached = _data_cache
        fresh = cached is not None and (time.time() - _cache_ts < CACHE_TTL)
    if cached is None:
        cached = _prime_cache(); fresh = False
    if not fresh and not _refreshing[0]:
        with _refresh_lock:
            if not _refreshing[0]:
                _refreshing[0] = True
                threading.Thread(target=_bg_refresh, daemon=True).start()
    return cached


def save_data(data):
    global _data_cache, _cache_ts
    ok = _save_to_supabase(data)
    _db_state["write"] = ok
    if ok:
        with _data_lock:
            _data_cache = _merge_deep(DEFAULT_DATA, _migrate(data))
            _cache_ts = time.time()
    return ok


def _meta_of(data):
    m = data.get("_meta") if isinstance(data, dict) else None
    if not isinstance(m, dict):
        m = {}
    try:
        rev = int(m.get("rev") or 0)
    except Exception:
        rev = 0
    return {"rev": rev, "at": str(m.get("at") or ""), "by": str(m.get("by") or "")}


def _backup_name(name):
    return bool(re.fullmatch(r"rev-[0-9]+-[0-9_-]+\.json", name))


def _backup_save(data, rev, keep=40):
    """Копия текущего содержимого в приватный бакет перед перезаписью."""
    try:
        name = "rev-{:05d}-{}.json".format(int(rev), time.strftime("%Y-%m-%d_%H-%M-%S"))
        blob = json.dumps(data, ensure_ascii=False, indent=1).encode("utf-8")
        saved = _storage_put(BACKUP_BUCKET, name, blob, "application/json")
        items = _storage_list_bucket(BACKUP_BUCKET, 200)
        items = sorted((item for item in items if _backup_name(item.get("name", ""))),
                       key=lambda item: item["name"], reverse=True)
        if saved and len(items) > keep:
            old = [it["name"] for it in items[keep:]]
            if old:
                _storage_delete(BACKUP_BUCKET, old)
        return saved
    except Exception as e:
        print("[backup] {}".format(e), flush=True)
        return None


def _github_sync_snapshot_async(data):
    """Асинхронно обновляет CMS-снимок внутри mebel.py в GitHub.
    Supabase остаётся основной рабочей базой; GitHub получает резервный снимок
    между специальными маркерами. Нужен GITHUB_TOKEN с Contents: write.
    """
    if not (GITHUB_SYNC and GITHUB_TOKEN and GITHUB_REPO and GITHUB_FILE):
        return False
    payload = _json_clone(data)
    def worker():
        try:
            api_url = "{}/repos/{}/contents/{}".format(GITHUB_API, GITHUB_REPO, urllib.parse.quote(GITHUB_FILE, safe="/"))
            headers = {"Authorization": "Bearer " + GITHUB_TOKEN, "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "Ostrovsky-CMS/1.0"}
            req = urllib.request.Request(api_url + "?ref=" + urllib.parse.quote(GITHUB_BRANCH), headers=headers)
            with urllib.request.urlopen(req, timeout=15) as r:
                remote = json.loads(r.read().decode("utf-8"))
            sha = remote.get("sha")
            raw = base64.b64decode((remote.get("content") or "").replace("\n", "")).decode("utf-8")
            start, end = "# <<<GITHUB_CMS_DATA_START>>>", "# <<<GITHUB_CMS_DATA_END>>>"
            a, b = raw.find(start), raw.find(end)
            snapshot = repr(payload)
            block = start + "\nGITHUB_CMS_SNAPSHOT = " + snapshot + "\n" + end
            if a < 0 or b < 0 or b <= a:
                # Первая синхронизация со старой версией файла: вставляем маркеры
                # перед DEFAULT_DATA_START, после чего следующие сохранения обновляют только снимок.
                anchor = raw.find("# <<<DEFAULT_DATA_START>>>")
                if anchor < 0:
                    raise RuntimeError("в mebel.py не найдено место для CMS-снимка")
                new_raw = raw[:anchor] + block + "\n" + raw[anchor:]
            else:
                new_raw = raw[:a] + block + raw[b + len(end):]
            da, db = new_raw.find("# <<<DEFAULT_DATA_START>>>"), new_raw.find("# <<<DEFAULT_DATA_END>>>")
            if da >= 0 and db > da:
                ds = da + len("# <<<DEFAULT_DATA_START>>>")
                new_raw = new_raw[:ds] + "\nDEFAULT_DATA = " + repr(payload) + "\n" + new_raw[db:]
            compile(new_raw, GITHUB_FILE, 'exec')
            body = json.dumps({"message": "cms: sync content from admin rev {}".format(_meta_of(payload)["rev"]), "content": base64.b64encode(new_raw.encode("utf-8")).decode("ascii"), "branch": GITHUB_BRANCH, "sha": sha}).encode("utf-8")
            put = urllib.request.Request(api_url, data=body, headers={**headers, "Content-Type":"application/json"}, method="PUT")
            with urllib.request.urlopen(put, timeout=20) as r:
                result = json.loads(r.read().decode("utf-8") or "{}")
            _db_state["github"] = True
            print("[github] CMS snapshot synced: {}".format(result.get("content", {}).get("html_url", "ok")), flush=True)
        except Exception as e:
            _db_state["github"] = False
            print("[github] sync error: {}".format(e), flush=True)
    threading.Thread(target=worker, name="github-cms-sync", daemon=True).start()
    return True


_save_lock = threading.Lock()


def save_versioned(data, client_rev=None, force=False, who=""):
    with _save_lock:
        return _save_locked(data, client_rev, force, who)


def _save_locked(data, client_rev, force, who):
    """Сохранение с защитой от перезаписи чужого снимка (другая вкладка/устройство)."""
    global _data_cache, _cache_ts
    current = load_data()
    cur_rev = _meta_of(current)["rev"]
    try:
        client_rev = cur_rev if client_rev is None else int(client_rev)
    except Exception:
        client_rev = cur_rev
    if not force and client_rev != cur_rev:
        return {"ok": False, "conflict": True, "server_rev": cur_rev, "client_rev": client_rev,
                "server_at": _meta_of(current)["at"],
                "message": "База уже обновлена (rev {}), у вас снимок rev {}.".format(cur_rev, client_rev)}
    backup = "queued"
    try:
        threading.Thread(target=_backup_save, args=(current, cur_rev), name="cms-backup", daemon=True).start()
    except Exception:
        backup = None
    new = _json_clone(data)
    new.pop("_meta", None)
    new["_meta"] = {"rev": cur_rev + 1, "at": time.strftime("%Y-%m-%dT%H:%M:%S"), "by": who[:60]}
    ok = _save_to_supabase(new)
    _db_state["write"] = ok
    if not ok:
        return {"ok": False, "error": "PostgreSQL недоступен" if USE_POSTGRES else "Supabase временно недоступен", "rev": cur_rev}
    _audit("Сохранение контента", who, "rev {} → {}".format(cur_rev, cur_rev + 1))
    github_queued = _github_sync_snapshot_async(new)
    verified = False
    check, ok_read = _fetch_from_supabase(timeout=4)
    if ok_read and isinstance(check, dict) and _meta_of(check)["rev"] >= cur_rev + 1:
        stored = _merge_deep(DEFAULT_DATA, _migrate(check))
        verified = (_meta_of(check)["rev"] == cur_rev + 1)
    else:
        stored = _merge_deep(DEFAULT_DATA, _migrate(new))
    with _data_lock:
        _data_cache = stored
        _cache_ts = time.time()
        _bump_data_sig()
    return {"ok": True, "rev": cur_rev + 1, "verified": bool(verified), "backup": backup, "github_sync": "queued" if github_queued else "not_configured"}


# ============================================================
#  ПРОКСИ VK-КАРТИНОК
# ============================================================
_img_cache = {}
_img_fail = {}
_img_lock = threading.Lock()
_VK_RE = re.compile(r'https://(?:sun\d+-\d+\.)?vkuserphoto\.ru/[^\s"\'\)<>]+')
_PROT_RE = re.compile(r"\x00PROT(\d+)\x00")


def _fetch_image(url):
    now = time.time()
    with _img_lock:
        c = _img_cache.get(url)
        if c and now - c[1] < IMG_TTL:
            return c[0], c[2]
        f = _img_fail.get(url)
        if f and now - f < IMG_FAIL_TTL:
            return None, None
    try:
        req = urllib.request.Request(url, headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0 Safari/537.36",
            "Referer": "https://vk.com/",
            "Accept": "image/avif,image/webp,image/apng,image/*,*/*;q=0.8",
        })
        class NoRedirect(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, *args):
                return None
        with urllib.request.build_opener(NoRedirect).open(req, timeout=IMG_TIMEOUT) as resp:
            data = resp.read(MAX_UPLOAD + 1)
            if len(data) > MAX_UPLOAD or resp.headers.get_content_type() not in {
                'image/png', 'image/jpeg', 'image/gif', 'image/webp', 'image/avif'
            }:
                return None, None
            ct = resp.headers.get("Content-Type", "image/jpeg")
        if data:
            with _img_lock:
                if len(_img_cache) >= 400 or sum(len(v[0]) for v in _img_cache.values()) + len(data) > 64*1024*1024:
                    _img_cache.clear()
                _img_cache[url] = (data, now, ct)
            return data, ct
    except Exception as e:
        print("[img] {} -> {}".format(url[:60], e), flush=True)
    with _img_lock:
        if len(_img_fail) > 500:
            _img_fail.clear()
        _img_fail[url] = now
    return None, None


def _img_proxy_url(url):
    return "/img?u=" + base64.urlsafe_b64encode(url.encode("utf-8")).decode("ascii").rstrip("=")


def _proxify_urls(html):
    """Меняем прямые ссылки VK на /img?u=... (кроме og:image и JSON-LD)."""
    if not IMG_PROXY:
        return html
    stash = []

    def keep(m):
        stash.append(m.group(0))
        return "\x00PROT%d\x00" % (len(stash) - 1)

    html = re.sub(r'<script type="application/ld\+json">.*?</script>', keep, html, flags=re.S)
    html = re.sub(r'<meta property="og:image"[^>]*>', keep, html)
    html = _VK_RE.sub(lambda m: _img_proxy_url(m.group(0)), html)
    if stash:
        html = _PROT_RE.sub(lambda m: stash[int(m.group(1))], html)
    return html


# ============================================================
#  СТРАНИЦА, ROBOTS, SITEMAP, 404
# ============================================================
_page_cache = {"mtime": -1.0, "html": ""}
_page_lock = threading.Lock()


def _rewrite_imported_asset_urls(html):
    """Serve historical public CMS media from verified PostgreSQL assets."""
    if not USE_POSTGRES:
        return html
    prefix = SUPABASE_URL + "/storage/v1/object/public/"
    pattern = re.compile(re.escape(prefix) + r"([a-zA-Z0-9._~%-]+)/([a-zA-Z0-9._~%/-]+)")
    def convert(match):
        return postgres_store.asset_url(
            urllib.parse.unquote(match.group(1)),
            urllib.parse.unquote(match.group(2)),
        )
    return pattern.sub(convert, html)


def _page_template():
    """Страница сайта лежит в этом файле (PAGE). Если рядом положить page.html
    с шаблонными метками ({{hero.…}}), он будет использован вместо встроенного —
    удобно править разметку отдельным файлом."""
    p = os.path.join(ROOT, "page.html")
    try:
        if os.environ.get("USE_EXTERNAL_PAGE","0").lower() in ("1","true","yes","on") and os.path.isfile(p):
            with open(p, "r", encoding="utf-8") as f:
                ext = f.read()
            if "{{hero." in ext or "{{seo." in ext:
                return ext
    except Exception as e:
        print("[page] page.html прочитан с ошибкой: {}".format(e), flush=True)
    return PAGE


_render_cache = {"sig": None, "html": ""}
_render_lock = threading.Lock()
_data_sig = [0]


def _bump_data_sig():
    _data_sig[0] += 1


def _new_year_ui(html, motion):
    # One repeating scallop, with each lamp positioned on the cable.
    from urllib.parse import quote
    lamps = []
    for i, x in enumerate(range(15, 180, 30)):
        y = 1 + x * (180 - x) / 540
        color = ("#ffce78", "#fff4ce", "#ef9775")[i % 3]
        lamps.append(f'<g transform="translate({x} {y:.2f})"><path d="M0 0v4" stroke="#43594b" stroke-width="3"/>'
                     f'<circle cy="6" r="10" fill="url(#halo)"/><ellipse cy="6" rx="3" ry="4" fill="{color}"/>'
                     '<circle cy="5" r="1.5" fill="white"/></g>')
    wire = ('<svg xmlns="http://www.w3.org/2000/svg" width="180" height="34">'
            '<radialGradient id="halo"><stop stop-color="#ffd47e"/><stop offset="1" stop-color="#ffd47e" stop-opacity="0"/></radialGradient>'
            '<path d="M0 1Q90 31 180 1" fill="none" stroke="#385346" stroke-width="1.5"/>'
            + ''.join(lamps) + '</svg>')
    css = """<style id="new-year-style">
#header .ny-lights{position:absolute;top:calc(100% - 2px);left:6%;width:88%;height:34px;
pointer-events:none;background:url("data:image/svg+xml,__WIRE__") center top/180px 34px repeat-x}
#top .ny-snow{position:absolute;inset:0;overflow:hidden;pointer-events:none;z-index:1}
#top .ny-snow i{position:absolute;left:var(--x);top:var(--y);color:#fff;
font:normal var(--size)/1 sans-serif;opacity:.73;text-shadow:0 1px 5px #35485655}
@media(max-width:640px){
 #header .ny-lights{background-size:140px 26px;height:26px}
 #top .ny-snow i:nth-child(even){display:none}
}
@media(prefers-reduced-motion:no-preference){
 #top .ny-snow.moving i{top:-24px;animation:ny-fall var(--time) linear var(--delay) infinite}
 @keyframes ny-fall{0%{opacity:0}12%,75%{opacity:.76}100%{opacity:0;transform:translate(24px,110vh) rotate(140deg)}}
}
</style>""".replace("__WIRE__", quote(wire, safe=""))
    flakes = ''.join(
        f'<i style="--x:{(i*37+3)%99}%;--y:{(i*53+7)%96}%;--size:{10+i%9}px;'
        f'--time:{13+i%8}s;--delay:-{(i*7.31)%(13+i%8):.2f}s">{"❄" if i%5==0 else "•"}</i>'
        for i in range(36))
    snow = '<div aria-hidden="true" class="ny-snow' + (' moving' if motion else '') + '">' + flakes + '</div>'
    html = html.replace('</head>', css + '</head>', 1)
    html = html.replace('</header>', '<div class="ny-lights" aria-hidden="true"></div></header>', 1)
    return re.sub(r'<div class="hero-photo"[^>]*>\s*(?:<img[^>]*>)?', lambda m: m[0] + snow, html, count=1)


def _inject_site_ui(html, data):
    """Добавляет сезонное оформление и заставку первого входа. Форма заявки живёт отдельным блоком в PAGE."""
    anim = data.get("animations") or {}
    enabled = bool(anim.get("enabled", True))
    if (data.get("new_year") or {}).get("enabled", True):
        html = _new_year_ui(html, enabled)
    loader_enabled = enabled and bool(anim.get("loader", True))
    brand = data.get("brand") or {}
    seo = data.get("seo") or {}
    name = _escape(str(brand.get("name") or "Кухни Островский"))
    logo = _escape(str(seo.get("favicon_url") or brand.get("logo_url") or "/favicon-192x192.png"))
    if loader_enabled and 'id="ostSiteLoader"' not in html:
        # Hidden by default so slow assets and disabled JS cannot block the page.
        intro = ('<div id="ostSiteLoader" hidden aria-hidden="true">'
                 '<img width="58" height="58" src="' + logo + '" alt="">'
                 '<div class="ostLoaderName">' + name + '</div></div>')
        intro += """<script>
        (function(){
          const el=document.getElementById('ostSiteLoader');
          if(matchMedia('(prefers-reduced-motion: reduce)').matches || location.hash){el.remove();return}
          try {
            if(sessionStorage.getItem('ostLoaderSeen')){el.remove();return}
            sessionStorage.setItem('ostLoaderSeen','1');
          }catch(e){}
          el.hidden=false;
          setTimeout(()=>el.remove(),940);
        })();
        </script>"""
        html = re.sub(r'<body\b[^>]*>', lambda m:m[0]+intro, html, count=1)
    return html


def _local_city(data,slug):
    return next((x for x in ((data.get("local_seo") or {}).get("cities") or []) if isinstance(x,dict) and x.get("slug")==slug),None)
def render_city_page(slug):
    data=_json_clone(load_data());c=_local_city(data,slug)
    if not c:return None
    dom=_domain(data).rstrip("/");url=dom+"/"+slug+"/";seo=data.setdefault("seo",{});seo.update({"title":c["title"],"description":c["description"],"keywords":c["keywords"],"canonical":url,"og_title":c["title"],"og_description":c["description"]});data["local_seo_current"]=c
    data["hero"]["sub"]="Кухни на заказ и корпусная мебель в {} — по индивидуальным размерам и задаче клиента.".format(c["name"])
    # Локальный SEO-текст должен быть полезным и отличаться по городам, а не повторять ключи механически.
    city_copy={
      "rostov-na-donu":"Проектируем кухни на заказ в Ростове-на-Дону с учётом размеров помещения, расположения коммуникаций и привычек семьи. Помогаем продумать хранение, подобрать фасады и столешницу, согласовать размещение техники. Также изготавливаем шкафы, гардеробные, прихожие и другую корпусную мебель. Чтобы обсудить задачу, оставьте заявку и укажите удобный способ связи.",
      "bataysk":"Изготавливаем кухни на заказ в Батайске и корпусную мебель под особенности конкретного помещения. При планировании учитываем проходы, углы, окна, розетки и места для встроенной техники. Можно обсудить современную, классическую или лаконичную кухню, а также шкаф, гардеробную или прихожую. Напишите, что хотите получить, и укажите город в форме заявки.",
      "azov":"Кухни на заказ в Азове проектируем под размеры помещения и пожелания владельцев: продумываем рабочую поверхность, хранение, фасады и расположение техники. Помимо кухонь, можно обсудить изготовление шкафов, гардеробных, прихожих и мебели для гостиной. Оставьте короткое описание задачи — специалист свяжется с вами выбранным способом."
    }
    data["local_seo_current"]["body_copy"]=city_copy.get(slug,"")
    ctx=_normalize_context(data);html=render(_page_template(),ctx);html=_proxify_urls(html)
    # Дополнительный локальный текст — один блок на конкретной городской странице.
    copy=data["local_seo_current"].get("body_copy","")
    if copy:
      block='<section class="panel local-seo-detail"><div class="wrap"><div class="content"><h2>Мебель под ваше помещение</h2><p>'+_escape(copy)+'</p><p><a class="btn btn-solid" href="#quiz">Рассчитать проект</a></p></div></div></section>'
      if '</main>' in html: html=html.replace('</main>',block+'</main>',1)
      elif '</body>' in html: html=html.replace('</body>',block+'</body>',1)
    return _rewrite_imported_asset_urls(_inject_site_ui(html,data))

def _maintenance_page(status):
    title=_escape(str(status.get("title") or "Мы скоро вернёмся"))
    message=_escape(str(status.get("message") or "На сайте идут плановые технические работы. Мы обновляем сервис, чтобы он работал ещё удобнее. Пожалуйста, зайдите немного позже."))
    eta=_escape(str(status.get("eta") or "")); contact=_escape(str(status.get("contact") or "+7 (950) 846-53-97"))
    paragraphs="".join("<p>"+line.strip()+"</p>" for line in message.splitlines() if line.strip())
    logo=_escape(str(favicon_source() or "/favicon.svg"))
    return """<!doctype html><html lang='ru'><head><meta charset='utf-8'><link rel="icon" type="image/jpeg" sizes="256x256" href="https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/logo/logo-256.jpg"><meta name='viewport' content='width=device-width,initial-scale=1'><meta name='robots' content='noindex,nofollow'><title>"""+title+" — Кухни Островский</title><style>*{box-sizing:border-box}body{margin:0;min-height:100vh;display:grid;place-items:center;padding:24px;linear-gradient(145deg,#28322c,#1f2024 68%,#252d27);color:#f1efe8;font:16px/1.8 system-ui,-apple-system,Segoe UI,sans-serif}.wrap{width:min(760px,100%)}.brand{color:#a8a29a;font-size:12px;letter-spacing:.14em;text-transform:uppercase}.card{margin-top:18px;padding:clamp(24px,6vw,56px);border:1px solid rgba(45,48,45,.14);border-radius:14px;background:#2b342e;border:1px solid rgba(241,239,232,.14);box-shadow:0 18px 44px rgba(0,0,0,.2)}.orb{width:66px;height:66px;border-radius:23px;display:grid;place-items:center;background:#303a33;box-shadow:none;border:1px solid rgba(24,24,27,.3);overflow:hidden}.orb img{width:100%;height:100%;object-fit:contain;padding:7px;border-radius:inherit}.eyebrow{color:#a8a29a;font-size:11px;letter-spacing:.18em;text-transform:uppercase;margin:24px 0 6px}h1{font:650 clamp(34px,7vw,58px)/1.03 Manrope,system-ui,sans-serif;margin:0 0 20px;letter-spacing:-.02em}p{color:#a8a29a;margin:12px 0}.meta{margin-top:24px;padding:18px;border:1px solid rgba(241,239,232,.13);border-radius:8px;background:#252e28;color:#a8a29a}.meta strong{color:#f1efe8}.contact{display:inline-flex;margin-top:22px;padding:13px 20px;border:1px solid #a8a29a;border-radius:7px;color:#a8a29a;text-decoration:none;font-weight:650;transition:background .2s,transform .2s}.contact:hover{background:rgba(85,155,152,.1);transform:translateY(-1px)}@media(prefers-reduced-motion:reduce){*{transition:none!important}}@media(max-width:480px){body{padding:15px}.card{border-radius:10px}}</style></head><body><main class='wrap'><div class='brand'>Кухни Островский · Ростов · Батайск · Азов</div><section class='card'><div class='orb'><img src='"""+logo+"""' alt='Логотип Кухни Островский'></div><div class='eyebrow'>Техническое обслуживание</div><h1>"""+title+"</h1>"+paragraphs+"<div class='meta'>"+("<p><strong>Ориентировочное возвращение:</strong> "+eta+"</p>" if eta else "")+"<p>По срочным вопросам можно связаться с мастерской.</p></div><a class='contact' href='tel:+79508465397'>Связаться: "+contact+"</a></section></main></body></html>"


def _notice_inject(html, notice):
    """Встраивает уведомление внутрь фиксированной шапки — оно не исчезает при прокрутке."""
    if not isinstance(notice, dict) or not notice.get("enabled"):
        return html
    title = _escape(str(notice.get("title") or "Возможны временные сбои"))
    msg = _escape(str(notice.get("message") or "На сайте выполняются технические работы. Некоторые функции могут временно работать нестабильно."))
    banner = ("<aside class='site-maintenance-notice' role='status' aria-live='polite'>"
        "<span class='site-notice-dot' aria-hidden='true'></span><span class='site-notice-copy'><strong>" + title + "</strong><span>" + msg + "</span></span></aside>"
        "<style>.site-maintenance-notice{position:relative;z-index:2;flex:0 0 100%;width:100%;display:flex;align-items:center;justify-content:center;gap:12px;margin:7px 0 0;padding:10px 18px;border:1px solid rgba(85,155,152,.22);border-radius:10px;background:linear-gradient(105deg,rgba(85,155,152,.09),rgba(255,255,255,.55) 48%,rgba(85,155,152,.05));box-shadow:inset 0 1px 0 rgba(255,255,255,.7),0 8px 28px -22px rgba(45,48,45,.18);color:#2D302D;font:12px/1.5 system-ui,-apple-system,Segoe UI,sans-serif;text-align:left;backdrop-filter:blur(12px)}.site-notice-dot{width:8px;height:8px;flex:0 0 8px;border-radius:50%;background:#559B98;box-shadow:0 0 0 4px rgba(85,155,152,.12)}.site-notice-copy{display:grid;gap:2px;min-width:0}.site-notice-copy strong{font-size:12px;font-weight:700;letter-spacing:.02em}.site-notice-copy>span{color:#706F68;font-size:12px;overflow-wrap:anywhere}@media(max-width:700px){.site-maintenance-notice{justify-content:flex-start;margin-top:8px;padding:9px 12px;border-radius:13px}.site-notice-copy>span{font-size:11px}}@media(prefers-reduced-motion:reduce){.site-maintenance-notice{backdrop-filter:none}}</style>")
    if "</header>" in html:
        return html.replace("</header>", banner + "</header>", 1)
    return html.replace("<body>", "<body>" + banner, 1) if "<body>" in html else html


def render_site():
    """Готовый HTML кэшируется до смены данных — страница отдаётся мгновенно."""
    data = load_data()
    with _page_lock:
        mt = _page_cache.get("mtime")
    sig = (_data_sig[0], mt, id(data))
    with _render_lock:
        if _render_cache["sig"] == sig and _render_cache["html"]:
            return _render_cache["html"]
    ctx = _normalize_context(data)
    if isinstance(ctx.get("hero"), dict):
        ctx["hero"]["bg"] = HERO_BG_URL
    try:
        html = render(_page_template(), ctx)
    except Exception as e:
        print("[render] ОШИБКА: {}".format(e), flush=True)
        html = _page_template()
    anim = data.get("animations") or {}
    anim_enabled = bool(anim.get("enabled", True))
    anim_parallax = bool(anim.get("parallax", True))
    anim_hover = bool(anim.get("hover3d", True))
    anim_sparks = bool(anim.get("sparks", True))
    anim_scroll = bool(anim.get("scroll_reveal", True))
    anim_text = bool(anim.get("text_reveal", True))
    anim_safe = bool(anim.get("safe_mode", True))
    anim_mode = str(anim.get("intensity") or "full")
    hero_cfg=data.get('hero') or {};hero_imgs=hero_cfg.get('rotation_images') or [];cfg = '<script>window.__OST_ANIM={enabled:' + str(anim_enabled).lower() + ',parallax:' + str(anim_parallax).lower() + ',hover3d:' + str(anim_hover).lower() + ',sparks:' + str(anim_sparks).lower() + ',scroll:' + str(anim_scroll).lower() + ',text:' + str(anim_text).lower() + ',safe:' + str(anim_safe).lower() + ',intensity:' + json.dumps(anim_mode, ensure_ascii=False) + '};window.__OST_HERO_ROTATION='+json.dumps({'enabled':False,'interval':int(hero_cfg.get('rotation_interval') or 6500),'images':hero_imgs},ensure_ascii=False)+';</script>'
    html = html.replace("</head>", cfg + "</head>", 1)
    html = _proxify_urls(html)
    html = _inject_site_ui(html, data)
    html = _notice_inject(html, data.get("site_notice") or {})
    html = _purge_telegram_html(html)
    html = _rewrite_imported_asset_urls(html)
    with _render_lock:
        _render_cache["sig"] = sig
        _render_cache["html"] = html
    return html


def build_robots(data):
    dom, host = _domain(data), _host(data)
    seo = data.get("seo") or {}
    custom = (seo.get("robots") or "").strip()
    if custom:
        return custom.replace("{{domain}}", dom).replace("{{host}}", host) + "\n"
    return ("User-agent: *\n"
            "Allow: /\n"
            "Disallow: /admin\n"
            "Clean-param: utm_source&utm_medium&utm_campaign&utm_term&utm_content&yclid&gclid\n\n"
            "Host: {}\n"
            "Sitemap: {}/sitemap.xml\n").format(host, dom)


def build_sitemap(data):
    dom = _domain(data)
    today = date.today().isoformat()
    seo = data.get("seo") or {}
    works = [w for w in ((data.get("works") or {}).get("items") or []) if isinstance(w, dict) and w.get("url")]
    parts = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
             '        xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">',
             '  <url>',
             '    <loc>{}</loc>'.format(_escape(dom + "/")),
             '    <lastmod>{}</lastmod>'.format(today),
             '    <changefreq>weekly</changefreq>',
             '    <priority>1.0</priority>']
    brand = (data.get("brand") or {}).get("name") or "Кухни Островский"
    for w in works[:60]:
        url = str(w.get("url") or "")
        if not url.startswith("http"):
            continue
        parts.append('    <image:image><image:loc>{}</image:loc><image:title>{}</image:title></image:image>'.format(
            _escape(url), _escape(str(w.get("alt") or brand))))
    parts.append('  </url>')
    for legal_path in ("/privacy", "/personal-data-consent", "/ip"):
        parts.append("  <url>\n    <loc>{}</loc>\n    <lastmod>{}</lastmod>\n    <changefreq>yearly</changefreq>\n    <priority>0.3</priority>\n  </url>".format(_escape(dom + legal_path), today))
    local_seo = data.get("local_seo") or {}
    if local_seo.get("enabled", True):
        for city in (local_seo.get("cities") or []):
            if not isinstance(city, dict):
                continue
            slug = re.sub(r"[^a-z0-9-]", "", str(city.get("slug") or "").lower())
            if slug not in ("rostov-na-donu", "bataysk", "azov"):
                continue
            parts.append("  <url>\n    <loc>{}</loc>\n    <lastmod>{}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.85</priority>\n  </url>".format(_escape(dom + "/" + slug + "/"), today))
    for it in (seo.get("extra_urls") or []):
        if not isinstance(it, dict):
            continue
        loc = (it.get("loc") or "").strip()
        if not loc:
            continue
        if loc.startswith("/"):
            loc = dom + loc
        parts.append("  <url>\n    <loc>{}</loc>\n    <lastmod>{}</lastmod>\n"
                     "    <changefreq>{}</changefreq>\n    <priority>{}</priority>\n  </url>".format(
                         _escape(loc), today, _escape((it.get("changefreq") or "monthly").strip()),
                         _escape((it.get("priority") or "0.6").strip())))
    parts.append('</urlset>')
    return "\n".join(parts) + "\n"


def build_manifest(data):
    brand = data.get("brand") or {}
    design = data.get("design") or {}
    seo = data.get("seo") or {}
    name = brand.get("name", "Кухни Островский")
    return json.dumps({
        "name": seo.get("title") or name,
        "short_name": name,
        "description": seo.get("description") or "",
        "start_url": "/", "display": "standalone",
        "background_color": design.get("bg", "#101013"),
        "theme_color": design.get("bg", "#101013"),
        "lang": "ru-RU",
        "icons": [{"src": "https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/logo/logo-256.jpg", "sizes": "256x256", "type": "image/jpeg", "purpose": "any"}],
    }, ensure_ascii=False)


PAGE_404_TPL = """<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<link rel="icon" type="image/jpeg" sizes="256x256" href="https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/logo/logo-256.jpg">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="robots" content="noindex, follow">
<title>404 — %(title)s | %(brand)s</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:'Manrope',system-ui,sans-serif;background:%(bg)s;color:%(text_color)s;min-height:100vh;display:flex;align-items:center;justify-content:center;padding:24px;text-align:center}
.card{max-width:560px;width:100%%}
.code{font-family:Georgia,serif;font-size:clamp(80px,18vw,160px);line-height:1;background:linear-gradient(135deg,%(gold_soft)s,%(gold)s 55%%,%(gold_deep)s);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;filter:drop-shadow(0 8px 26px rgba(85,155,152,.2))}
h1{font-family:Manrope,system-ui,sans-serif;font-size:clamp(24px,5vw,34px);color:%(text_color)s;margin:14px 0 10px;letter-spacing:.4px}
p{color:%(muted)s;font-size:15px;line-height:1.7;margin-bottom:28px}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:10px;padding:14px 24px;border-radius:8px;background:%(gold_deep)s;color:#fff;font-weight:650;font-size:14px;letter-spacing:.01em;text-transform:none;text-decoration:none;box-shadow:none;transition:.2s}
.btn:hover{transform:translateY(-1px)}
.contacts{margin-top:30px;color:%(muted)s;font-size:13.5px;line-height:1.9}
.contacts a{color:%(gold_deep)s;text-decoration:none}
</style>


</head>
<body class="error-page">
<div class="card">
  <div class="code">404</div>
  <h1>%(title)s</h1>
  <p>%(text)s</p>
  <a class="btn" href="/">%(button)s</a>
  <div class="contacts">%(contacts)s</div>
</div>
</body>
</html>
"""


def _legal_page(path, data):
    # Legal pages are starter text and require owner review before publication.
    brand = data.get("brand") or {}
    about = data.get("about") or {}
    domain = _escape(_domain(data))
    phone = _escape(brand.get("phone") or "+7 (950) 846-53-97")
    name = "Островский Роман Геннадьевич"
    avatar = "https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/hd/about/roman.jpg"
    if path == "/ip":
        title = "Индивидуальный предприниматель Островский Роман Геннадьевич"
        body = f'''<div class="legal-profile"><img src="{avatar}" alt="Роман Островский — руководитель мебельной мастерской" width="96" height="96"><div><strong>{name}</strong><span>Руководитель мебельной мастерской Островского</span></div></div>
        <h2>Сведения о предпринимателе</h2><p><b>Форма деятельности:</b> индивидуальный предприниматель (ИП).</p><p><b>ОГРНИП:</b> 324619600063820.</p><p><b>ИНН:</b> 110106046808.</p><p><b>Дата государственной регистрации:</b> 20 марта 2024 года.</p><p><b>Адрес регистрации:</b> Ростовская область, город Батайск.</p><p><b>Регистрирующий орган:</b> Межрайонная инспекция Федеральной налоговой службы № 26 по Ростовской области.</p><p><b>Налоговый орган по месту учёта:</b> Межрайонная инспекция ФНС России № 11 по Ростовской области.</p><h2>Связь по вопросам заказа</h2><p>Телефон: <a href="tel:+79508465397">{phone}</a>.</p><p>Сайт: <a href="{domain}/">{domain}</a>.</p><p><a href="https://www.rusprofile.ru/ip/324619600063820" target="_blank" rel="noopener noreferrer">Посмотреть на официальном сайте</a></p>'''
    elif path == "/personal-data-consent":
        title = "Согласие на обработку персональных данных"
        body = f'''<p>Отправляя форму на сайте {domain}, я свободно, своей волей и в своём интересе выражаю согласие индивидуальному предпринимателю Островскому Роману Геннадьевичу (ОГРНИП 324619600063820, ИНН 110106046808) на обработку персональных данных, которые я указываю в форме.</p><h2>Какие данные обрабатываются</h2><p>Фамилия и имя, номер телефона, текст обращения, выбранный город, тип мебели, предпочтительный способ связи, а также технические сведения, необходимые для защиты сайта и обработки заявки.</p><h2>Для чего нужны данные</h2><p>Чтобы принять и обработать обращение, связаться со мной по заявке, уточнить задачу и ответить на вопросы о кухнях и мебели на заказ.</p><h2>Какие действия возможны</h2><p>Сбор, запись, систематизация, хранение, уточнение, использование, передача техническим поставщикам, обеспечивающим работу сайта и хранилища заявок, блокирование и удаление данных в пределах, необходимых для указанных целей и требований законодательства.</p><h2>Срок и отзыв согласия</h2><p>Данные хранятся не дольше, чем это необходимо для обработки обращения и выполнения применимых требований закона. Я могу отозвать согласие, обратившись по телефону <a href="tel:+79508465397">{phone}</a>. Отзыв не влияет на законность обработки, осуществлённой до его получения; отдельные данные могут сохраняться, если этого требует закон.</p><p>Подробности указаны в <a href="/privacy">Политике конфиденциальности</a>.</p>'''
    else:
        title = "Политика конфиденциальности"
        body = f'''<p>Настоящая политика описывает, как индивидуальный предприниматель Островский Роман Геннадьевич (ОГРНИП 324619600063820, ИНН 110106046808) обрабатывает данные посетителей сайта {domain}, когда они отправляют заявку или связываются с мастерской.</p><h2>Оператор и связь</h2><p>Оператор: Островский Роман Геннадьевич, индивидуальный предприниматель. Адрес регистрации по предоставленным сведениям: Ростовская область, город Батайск. Телефон для обращений по персональным данным: <a href="tel:+79508465397">{phone}</a>.</p><h2>Какие данные могут обрабатываться</h2><ul><li>имя и фамилия, если указаны;</li><li>номер телефона;</li><li>текст заявки, город, тип мебели и выбранный способ связи;</li><li>технические сведения о запросе, необходимые для работы сайта, безопасности и диагностики.</li></ul><h2>Цели и правовые основания</h2><p>Данные используются для приёма и обработки заявок, обратной связи, ответа на вопросы о мебели, обеспечения безопасности сайта и устранения технических ошибок. Основанием может быть согласие пользователя, необходимость ответа на обращение и иные основания, предусмотренные законом.</p><h2>Хранение и передача</h2><p>Доступ к заявкам ограничивается уполномоченными пользователями админ-панели. Для работы сайта могут использоваться технические поставщики хостинга, базы данных и файлового хранилища, в том числе Supabase. Передача ограничивается тем, что необходимо для работы сайта и обработки обращений. Фактические настройки размещения, резервного копирования и доступа должен подтвердить оператор.</p><h2>Сроки хранения</h2><p>Данные хранятся в течение времени, необходимого для ответа на обращение и исполнения применимых требований законодательства, после чего удаляются или обезличиваются, если отсутствуют законные основания для дальнейшего хранения.</p><h2>Права пользователя</h2><p>Пользователь может запросить сведения об обработке, уточнение или удаление данных, а также отозвать согласие, если обработка основана на согласии, направив обращение по телефону <a href="tel:+79508465397">{phone}</a>. Отзыв не отменяет обработку, уже выполненную законно, и не исключает хранения, обязательного по закону.</p><h2>Изменения политики</h2><p>Актуальная версия размещается на этой странице. Передача заявки означает, что пользователь ознакомился с политикой; отдельное согласие на обработку запрашивается в форме заявки.</p>'''
    legal_key = {"/privacy":"privacy", "/personal-data-consent":"consent", "/ip":"ip"}.get(path)
    editable = ((data.get("legal_pages") or {}).get(legal_key) or {}) if legal_key else {}
    if editable:
        title = str(editable.get("title") or title)
        raw_body = str(editable.get("body") or "")
        chunks = [x.strip() for x in raw_body.split("\n\n") if x.strip()]
        body = '<div class="legal-sections">' + "".join('<section class="legal-section"><span class="legal-index">%02d</span><div><p>%s</p></div></section>' % (i+1, _escape(par).replace("\n", "<br>")) for i, par in enumerate(chunks)) + '</div>'
        if path == "/ip":
            body = '<div class="legal-profile"><img src="' + avatar + '" alt="Роман Островский — руководитель мебельной мастерской" width="112" height="112"><div><strong>Островский Роман Геннадьевич</strong><span>Индивидуальный предприниматель · Кухни Островский</span><a href="https://www.rusprofile.ru/ip/324619600063820" target="_blank" rel="noopener noreferrer">Посмотреть на официальном сайте</a></div></div>' + body
        if path == "/privacy":
            body += '<section class="legal-section"><span class="legal-index">+</span><div><h2>Учёт посещений сайта</h2><p>Для подсчёта посещаемости сайт может сохранять в браузере случайный идентификатор и учитывать посещённые страницы, время первого и последнего визита и источник перехода. Этот идентификатор не предназначен для установления имени посетителя. Посещения с разных браузеров или устройств могут учитываться отдельно. Записи аналитики ограничены последними 5 000 браузерными идентификаторами и хранятся в техническом файле сервера; фактический срок сохранения зависит от настроек и политики хранения хостинга. Сырые IP-адреса этим журналом посещений не сохраняются.</p></div></section>'
    body += '<p class="legal-note">Изменено: 10.10.2026</p>'

    return '''<!doctype html><html lang="ru"><head><meta charset="utf-8"><link rel="icon" type="image/jpeg" sizes="256x256" href="https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/logo/logo-256.jpg"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="index,follow"><title>'''+_escape(title)+''' — Кухни Островский</title><meta name="description" content="Официальная информация сайта Кухни Островский: контакты, реквизиты и документы по персональным данным.">
<style>'''+'''*{box-sizing:border-box}body{margin:0;background:#18181b;color:#f6f4f0}.legal-page{min-height:100vh;background:radial-gradient(ellipse at 86% 0,rgba(24,24,27,.09),transparent 48%),linear-gradient(180deg,#18181b,#222722 60%,#18181b);color:#f6f4f0;padding:34px 18px 70px;font:15px/1.75 Manrope,system-ui,sans-serif}.legal-wrap{max-width:900px;margin:0 auto}.legal-top{display:flex;justify-content:space-between;gap:18px;align-items:center;margin-bottom:38px}.legal-top a,.legal-page a{color:#a8c1b5}.legal-card{padding:clamp(22px,5vw,52px);border:1px solid rgba(232,235,224,.14);border-radius:26px;background:#1f2024;color:#f6f4f0;box-shadow:0 22px 60px rgba(0,0,0,.2)}.legal-card h1,.legal-card h2{font-family:Manrope,system-ui,sans-serif;line-height:1.2;letter-spacing:-.045em;color:#f6f4f0}.legal-card h1{font-size:clamp(34px,5vw,54px);margin:0 0 20px}.legal-card h2{font-size:25px;margin:30px 0 8px}.legal-card p,.legal-card li{color:#c0c7be}.legal-sections{display:grid;gap:14px;margin-top:26px}.legal-section{display:grid;grid-template-columns:48px minmax(0,1fr);gap:18px;padding:22px 24px;border:1px solid rgba(232,235,224,.12);border-radius:18px;background:#343d36;box-shadow:none}.legal-section p{margin:0;line-height:1.9}.legal-index{display:grid;place-items:center;width:42px;height:42px;border-radius:50%;border:1px solid rgba(24,24,27,.3);background:rgba(24,24,27,.12);color:#a8c1b5;font-size:12px;font-weight:800}.legal-profile a{display:inline-block;margin-top:8px}.legal-profile span{display:block;color:#a8a29a;margin-top:4px}@media(max-width:600px){.legal-section{grid-template-columns:1fr;padding:17px;gap:10px}.legal-index{width:34px;height:34px}}.legal-profile{display:flex;align-items:center;gap:20px;margin:0 0 28px}.legal-profile img{width:96px;height:96px;object-fit:cover;border-radius:50%;border:2px solid #9a948b;box-shadow:0 0 0 7px rgba(24,24,27,.1)}.legal-profile strong{display:block;font-size:18px;color:#f6f4f0}.legal-note{font-size:12px;color:#aeb8b0!important;border-top:1px solid rgba(232,235,224,.12);padding-top:18px;margin-top:28px}@media(max-width:600px){.legal-top{align-items:flex-start;flex-direction:column}.legal-profile{align-items:flex-start}.legal-profile img{width:76px;height:76px}}</style>
</head><body><main class="legal-page"><div class="legal-wrap"><nav class="legal-top"><a href="/">← На главную</a><span>Кухни Островский · Ростов · Батайск · Азов</span></nav><article class="legal-card"><h1>'''+_escape(title)+'''</h1>'''+body+'''</article></div></main></body></html>'''


def build_404(data):
    p = data.get("page404") or {}
    brand = data.get("brand") or {}
    design = data.get("design") or {}
    rows = []
    if brand.get("phone"):
        rows.append('\u260e <a href="tel:%s">%s</a>' % (_escape(brand.get("phone_raw", "")), _escape(brand["phone"])))
    links = []
    if brand.get("vk"):
        links.append('<a href="%s" target="_blank" rel="noopener">ВКонтакте</a>' % _escape(brand["vk"]))
    if links:
        rows.append(' \u00b7 '.join(links))
    return PAGE_404_TPL % {
        "title": _escape(p.get("title") or "Такой страницы нет"),
        "text": _escape(p.get("text") or "Возможно, ссылка устарела или адрес введён с ошибкой."),
        "button": _escape(p.get("button") or "На главную"),
        "brand": _escape(brand.get("name") or "Кухни Островский"),
        "bg": "#18181b",
        "text_color": "#f6f4f0",
        "muted": "#a8a29a",
        "gold": "#9a948b",
        "gold_soft": "#a8c1b5",
        "gold_deep": "#6f9285",
        "contacts": "<br>".join(rows),
    }


# ============================================================
#  FAVICON
# ============================================================
_fc = {"url": "", "data": None, "ts": 0.0}
_ic = {"ico": None, "png16": None, "png32": None, "png180": None, "png192": None}
_fc_lock = threading.Lock()


def _make_icons(data):
    try:
        from PIL import Image
    except Exception:
        return
    try:
        img = Image.open(io.BytesIO(data)).convert("RGBA")
        buf = io.BytesIO()
        img.save(buf, format="ICO", sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])
        _ic["ico"] = buf.getvalue()

        def png(size):
            c = img.copy()
            c.thumbnail((size, size))
            b = io.BytesIO()
            c.save(b, format="PNG")
            return b.getvalue()

        _ic["png16"] = png(16)
        _ic["png32"] = png(32)
        _ic["png180"] = png(180)
        _ic["png192"] = png(192)
    except Exception as e:
        print("[favicon] {}".format(e), flush=True)


def favicon_source(data=None):
    """Единый favicon и touch icon: CMS не может случайно подменить брендовый логотип."""
    return FAVICON_URL


def get_favicon(url=None):
    """Скачивает аватарку и держит её в памяти; при смене URL обновляет."""
    url = url or favicon_source()
    now = time.time()
    with _fc_lock:
        if _fc["data"] is not None and _fc["url"] == url and now - _fc["ts"] < 3600:
            return _fc["data"]
    data, _ct = _fetch_image(url)
    if data:
        with _fc_lock:
            _fc["url"] = url
            _fc["data"] = data
            _fc["ts"] = now
        _make_icons(data)
    return data


def favicon_svg(url=None):
    """SVG-иконка поверх той же аватарки (для современных браузеров)."""
    url = url or favicon_source()
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
            '<defs><clipPath id="r"><rect width="64" height="64" rx="14"/></clipPath></defs>'
            '<image href="' + _escape(url) + '" width="64" height="64" '
            'preserveAspectRatio="xMidYMid slice" clip-path="url(#r)"/></svg>')


# ============================================================
#  СХЕМА АДМИНКИ
# ============================================================
def _svg_icon(_unused=None):
    return {"path": "icon", "label": "Иконка", "type": "textarea", "rows": 2, "mono": True,
            "hint": "Только содержимое атрибута d у <path viewBox=\"0 0 24 24\">. "
                    "Например: M3 9h18M3 9v10a1 1 0 0 0 1 1h16a1 1 0 0 0 1-1V9"}


# Legal documents are editable from the CMS. Plain text is rendered as escaped paragraphs.
DEFAULT_DATA.setdefault("new_year", {"enabled": True})
DEFAULT_DATA.setdefault("legal_pages", {
    "privacy": {"title": "Политика конфиденциальности", "body": "Настоящая политика описывает, как индивидуальный предприниматель Островский Роман Геннадьевич (ОГРНИП 324619600063820, ИНН 110106046808) обрабатывает данные посетителей сайта кухниостровский.рф, когда они отправляют заявку или связываются с мастерской.\n\nОператор: Островский Роман Геннадьевич, индивидуальный предприниматель. Адрес регистрации по предоставленным сведениям: Ростовская область, город Батайск. Телефон для обращений: +7 (950) 846-53-97.\n\nМогут обрабатываться имя и фамилия, номер телефона, текст заявки, выбранный город, тип мебели, предпочтительный способ связи и технические сведения, необходимые для работы сайта и защиты от злоупотреблений.\n\nДанные используются для обработки обращений, обратной связи, безопасности сайта и устранения технических ошибок. Доступ к заявкам ограничивается уполномоченными пользователями админ-панели. Для работы сайта могут использоваться хостинг, база данных и файловое хранилище.\n\nДанные хранятся столько, сколько необходимо для ответа на обращение и исполнения применимых требований законодательства. Пользователь может запросить уточнение или удаление данных либо отозвать согласие по телефону +7 (950) 846-53-97."},
    "consent": {"title": "Согласие на обработку персональных данных", "body": "Отправляя форму на сайте кухниостровский.рф, я выражаю согласие индивидуальному предпринимателю Островскому Роману Геннадьевичу (ОГРНИП 324619600063820, ИНН 110106046808) на обработку персональных данных, которые я указываю в форме.\n\nОбрабатываться могут фамилия и имя, номер телефона, текст обращения, выбранный город, тип мебели и предпочтительный способ связи.\n\nЦель обработки — принять заявку, связаться со мной, уточнить задачу и ответить на вопросы о кухнях и мебели на заказ. Возможные действия включают сбор, запись, хранение, уточнение, использование, блокирование и удаление данных, а также необходимую техническую передачу поставщикам инфраструктуры сайта.\n\nДанные хранятся в течение времени, необходимого для обработки обращения и выполнения применимых требований. Отозвать согласие можно по телефону +7 (950) 846-53-97. Подробности приведены в Политике конфиденциальности."},
    "ip": {"title": "Индивидуальный предприниматель Островский Роман Геннадьевич", "body": "Островский Роман Геннадьевич — индивидуальный предприниматель.\n\nОГРНИП: 324619600063820.\nИНН: 110106046808.\nДата регистрации: 20 марта 2024 года.\nАдрес регистрации: Ростовская область, город Батайск.\nРегистрирующий орган: Межрайонная инспекция ФНС России № 26 по Ростовской области.\nНалоговый орган по месту учёта: Межрайонная инспекция ФНС России № 11 по Ростовской области.\n\nТелефон: +7 (950) 846-53-97.\nСайт: https://www.кухниостровский.рф."}
})

ADMIN_SCHEMA = [
    {"id":"overview","group":"Рабочее","title":"Обзор","hint":"Центр управления сайтом. Здесь нет второго редактора — только единая панель состояния.","fields":[]},
    {"id": "seo", "group": "SEO и код", "title": "SEO и мета", "hint": "Заголовок и описание страницы, Open Graph, robots, sitemap.",
     "fields": [
         {"path": "seo.title", "label": "Title", "type": "textarea", "rows": 2, "ai": "seo_title"},
         {"path": "seo.description", "label": "Description", "type": "textarea", "rows": 3, "ai": "seo_description"},
         {"path": "seo.keywords", "label": "Keywords", "type": "textarea", "rows": 2, "ai": "seo_keywords"},
         {"path": "seo.domain", "label": "Домен сайта", "type": "text", "hint": "Идёт в canonical, robots, sitemap. Можно кириллицей."},
         {"path": "seo.canonical", "label": "Canonical URL", "type": "text"},
         {"path": "seo.robots_meta", "label": "Мета robots", "type": "text"},
         {"path": "seo.og_title", "label": "OG title", "type": "text"},
         {"path": "seo.og_description", "label": "OG description", "type": "textarea", "rows": 2},
         {"path": "seo.og_image", "label": "OG картинка (превью в соцсетях)", "type": "image"},
         {"path": "seo.favicon_url", "label": "Favicon (иконка вкладки и телефона)", "type": "image", "hint": "Пусто = берётся логотип."},
         {"path": "seo.geo_region", "label": "Регион (geo.region)", "type": "text"},
         {"path": "seo.geo_placename", "label": "Город (geo.placename)", "type": "text"},
         {"path": "seo.geo_lat", "label": "Широта", "type": "text"},
         {"path": "seo.geo_lon", "label": "Долгота", "type": "text"},
         {"path": "seo.yandex_verification", "label": "Яндекс: код подтверждения", "type": "text"},
         {"path": "seo.google_verification", "label": "Google: код подтверждения", "type": "text"},
         {"path": "seo.metrika_id", "label": "Номер счётчика Яндекс.Метрики", "type": "text", "hint": "Если заполнить — счётчик вставится сам."},
         {"path": "seo.robots", "label": "robots.txt (весь файл)", "type": "textarea", "rows": 6, "mono": True,
          "hint": "Пусто = сгенерировать автоматически ({{domain}} и {{host}} подставятся сами)."},
     ],
     "lists": [
         {"path": "seo.extra_urls", "label": "Доп. страницы в sitemap", "titleField": "loc",
          "tpl": {"loc": "/", "changefreq": "monthly", "priority": "0.6"},
          "item": [
              {"path": "loc", "label": "URL (можно /ceny/ или полный)", "type": "text"},
              {"path": "changefreq", "label": "changefreq", "type": "select", "options": ["daily", "weekly", "monthly", "yearly"]},
              {"path": "priority", "label": "priority", "type": "text"},
          ]},
     ]},

    {"id": "code", "group": "SEO и код", "title": "Коды и скрипты",
     "hint": "Коды счётчиков, пикселей, чатов. HTML вставляется как есть.",
     "fields": [
         {"path": "code.head", "label": "Код в head (Метрика, Google, пиксели)", "type": "textarea", "rows": 8, "mono": True},
         {"path": "code.body", "label": "Код перед /body (чаты, виджеты)", "type": "textarea", "rows": 8, "mono": True},
     ]},

    {"id": "sections", "group": "Контент", "title": "Секции сайта",
     "hint": "Можно выключить любую секцию — она исчезнет с сайта и из меню по якорю.",
     "fields": [
         {"path": "sections.stats", "label": "Цифры (10+, 5.0, 9/10)", "type": "check"},
         {"path": "sections.about", "label": "О специалисте", "type": "check"},
         {"path": "sections.consult", "label": "Консультация", "type": "check"},
         {"path": "sections.quiz", "label": "Расчёт проекта", "type": "check"},
         {"path": "sections.works", "label": "Работы", "type": "check"},
         {"path": "sections.reviews", "label": "Отзывы", "type": "check"},
         {"path": "sections.services", "label": "Услуги", "type": "check"},
         {"path": "sections.process", "label": "Этапы работы", "type": "check"},
         {"path": "sections.guarantees", "label": "Гарантии", "type": "check"},
         {"path": "sections.cities", "label": "Города", "type": "check"},
         {"path": "sections.cta", "label": "Призыв к действию", "type": "check"},
         {"path": "sections.contacts", "label": "Контакты", "type": "check"},
         {"path": "sections.footer", "label": "Подвал", "type": "check"},
         {"path": "sections.cookie", "label": "Cookie-баннер", "type": "check"},
     ]},

    {"id": "design", "group": "SEO и код", "title": "Дизайн и цвета", "hint": "Цвета, шрифты, скругления и ширина сайта.",
     "fields": [
         {"path": "design.radius", "label": "Скругление карточек", "type": "text", "hint": "Например 24px или 8px."},
         {"path": "design.container", "label": "Ширина контента", "type": "text", "hint": "Например 1180px или 1320px."},
         {"path": "design.bg", "label": "Фон сайта", "type": "color"},
         {"path": "design.gold", "label": "Золотой (основной акцент)", "type": "color"},
         {"path": "design.gold_soft", "label": "Светлое золото", "type": "color"},
         {"path": "design.gold_deep", "label": "Тёмное золото (градиент)", "type": "color"},
         {"path": "design.text", "label": "Основной текст", "type": "color"},
         {"path": "design.muted", "label": "Второстепенный текст", "type": "color"},
         {"path": "design.fonts_url", "label": "Ссылка на шрифты Google", "type": "text", "mono": True},
         {"path": "design.custom_css", "label": "Свой CSS", "type": "textarea", "rows": 8, "mono": True},
     ]},

    {"id": "animations", "group": "Дизайн", "title": "Анимации", 
     "hint": "Все анимации сайта собраны здесь. По умолчанию включён лёгкий режим — плавные появления, аккуратный hover и без тяжёлого параллакса.",
     "fields": [
         {"path": "animations.enabled", "label": "Анимации сайта", "type": "check", "chkLabel": "включены"},
         {"path": "animations.scroll_reveal", "label": "Появление блоков при прокрутке", "type": "check", "chkLabel": "включено"},
         {"path": "animations.text_reveal", "label": "Анимация заголовка по словам", "type": "check", "chkLabel": "включено"},
         {"path": "animations.parallax", "label": "Параллакс фонов", "type": "check", "chkLabel": "включено"},
         {"path": "animations.hover3d", "label": "3D-наклон карточек и фото", "type": "check", "chkLabel": "включено"},
         {"path": "animations.sparks", "label": "Искры при клике", "type": "check", "chkLabel": "включено"},
         {"path": "animations.loader", "label": "Короткая заставка при первом входе", "type": "check", "chkLabel": "включена"},
         {"path": "animations.safe_mode", "label": "Безопасные анимации для всех устройств", "type": "check", "chkLabel": "включено", "hint": "Оставляет плавные появления и hover, но убирает тяжёлые эффекты на слабых устройствах."},
         {"path": "animations.smooth_scroll", "label": "Плавная прокрутка", "type": "check", "chkLabel": "включена"},
         {"path": "animations.intensity", "label": "Интенсивность", "type": "select", "options": [
             {"value": "calm", "label": "Спокойная"},
             {"value": "full", "label": "Полная"},
             {"value": "luxury", "label": "Максимальная"}
         ]},
         {"type": "info", "text": "<b>Важно:</b> обычные CSS-анимации сайта работают всегда. Если выключить общий переключатель, интерактивные эффекты и появления отключатся. Параметр <code>?anim=0</code> временно выключает их только для текущего открытия страницы."}
     ]},

    {"id": "brand", "group": "Контент", "title": "Бренд и меню", "fields": [
        {"path": "brand.name", "label": "Название", "type": "text"},
        {"path": "brand.sub", "label": "Подпись под названием", "type": "text"},
        {"path": "brand.logo_url", "label": "Логотип / аватар", "type": "image"},
        {"path": "brand.phone", "label": "Телефон (как показывать)", "type": "text"},
        {"path": "brand.phone_raw", "label": "Телефон для ссылок tel:", "type": "text"},
        {"path": "brand.vk", "label": "VK (ссылка)", "type": "text"},
        {"path": "brand.max", "label": "MAX (ссылка или tel:)", "type": "text"},
        {"path": "nav.cta_label", "label": "Кнопка звонка в мобильном меню", "type": "text"},
        {"path": "nav.cta_href", "label": "Кнопка звонка — ссылка", "type": "text"},
     ],
     "lists": [
         {"path": "nav.items", "label": "Пункты меню", "titleField": "label",
          "tpl": {"label": "Новый пункт", "href": "#top"},
          "item": [{"path": "label", "label": "Текст", "type": "text"},
                   {"path": "href", "label": "Ссылка (#якорь)", "type": "text"}]},
     ]},

    {"id": "hero", "group": "Контент", "title": "Главный экран", "fields": [
        {"path": "hero.eyebrow", "label": "Надзаголовок", "type": "text"},
        {"path": "hero.title_before", "label": "Заголовок (начало)", "type": "text", "hint": "Главный видимый заголовок первого экрана (H1 вместе с выделенной частью). Один основной смысл на странице."},
        {"path": "hero.title_em", "label": "Заголовок (золотые слова)", "type": "text"},
        {"path": "hero.sub", "label": "Подзаголовок", "type": "textarea", "rows": 3, "ai": "hero_sub", "hint": "Поясняет заголовок обычным языком: что делаете, для кого и в каких городах. Не дублируйте H1 дословно."},
        {"path": "hero.btn1", "label": "Кнопка 1 — текст", "type": "text"},
        {"path": "hero.btn1_href", "label": "Кнопка 1 — ссылка", "type": "text"},
        {"path": "hero.btn2", "label": "Кнопка 2 — текст", "type": "text"},
        {"path": "hero.btn2_href", "label": "Кнопка 2 — ссылка", "type": "text"},
        {"path": "hero.scroll_cue", "label": "Подпись «Листайте» внизу", "type": "text"},
        {"path": "hero.watermark", "label": "Фоновая надпись секции", "type": "text", "ai": "watermark"},
        {"path": "hero.bg", "label": "Фон", "type": "image"},
        {"path": "hero.rotation_enabled", "label": "Смена фото героя", "type": "check", "chkLabel": "включена"},
        {"path": "hero.rotation_interval", "label": "Интервал смены фото (мс)", "type": "text"},
        {"path": "hero.rotation_images", "label": "Фотографии для смены", "type": "textarea", "rows": 4, "hint": "По одному URL на строку. Используйте только реальные фотографии."},
     ]},

    {"id": "stats", "group": "Контент", "title": "Цифры (счётчики)", "fields": [
        {"path": "stats.bg", "label": "Фон", "type": "image"},
     ],
     "lists": [
         {"path": "stats.items", "label": "Цифры", "titleField": "label",
          "tpl": {"prefix": "", "num": "10", "suffix": "+", "decimal": "", "label": "лет опыта"},
          "item": [
              {"path": "num", "label": "Число", "type": "text"},
              {"path": "decimal", "label": "Знаков после запятой (пусто или 1)", "type": "text"},
              {"path": "prefix", "label": "Префикс", "type": "text"},
              {"path": "suffix", "label": "Суффикс (%, +, /10)", "type": "text"},
              {"path": "label", "label": "Подпись", "type": "text"},
          ]},
     ]},

    {"id": "about", "group": "Контент", "title": "О специалисте", "fields": [
        {"path": "about.kicker", "label": "Надзаголовок", "type": "text"},
        {"path": "about.title", "label": "Заголовок", "type": "text"},
        {"path": "about.text", "label": "Текст справа (можно HTML)", "type": "textarea", "rows": 4, "ai": "about_text"},
        {"path": "about.photo", "label": "Фото", "type": "image"},
        {"path": "about.name", "label": "Имя", "type": "text"},
        {"path": "about.role", "label": "Должность", "type": "text"},
        {"path": "about.card_text", "label": "Текст в карточке (можно HTML)", "type": "textarea", "rows": 3, "ai": "improve"},
        {"path": "about.bg", "label": "Фон", "type": "image"},
     ],
     "lists": [
         {"path": "about.features", "label": "Плюсы (галочки)", "titleField": "", "tpl": "Новое преимущество",
          "item": [{"path": "", "label": "", "type": "text", "placeholder": "Например: Гарантия качества"}]},
     ]},

    {"id": "consult", "group": "Контент", "title": "Блок консультации", "fields": [
        {"path": "consult.kicker", "label": "Надзаголовок", "type": "text"},
        {"path": "consult.title", "label": "Заголовок", "type": "text"},
        {"path": "consult.phone", "label": "Телефон (как показывать)", "type": "text"},
        {"path": "consult.phone_raw", "label": "Телефон для tel:", "type": "text"},
        {"path": "consult.text", "label": "Текст (можно HTML)", "type": "textarea", "rows": 3, "ai": "improve"},
        {"path": "consult.bg", "label": "Фон", "type": "image"},
     ]},

    {"id": "works", "group": "Контент", "title": "Работы (фото)", "fields": [
        {"path": "works.kicker", "label": "Надзаголовок", "type": "text"},
        {"path": "works.title", "label": "Заголовок", "type": "text"},
        {"path": "works.subtitle", "label": "Подзаголовок", "type": "textarea", "rows": 2},
        {"path": "works.hint", "label": "Подпись «Листайте»", "type": "text"},
        {"path": "works.watermark", "label": "Фоновая надпись секции", "type": "text", "ai": "watermark"},
        {"path": "works.more_text", "label": "Строка под каруселью", "type": "text"},
        {"path": "works.more_label", "label": "Ссылка — текст", "type": "text"},
        {"path": "works.more_href", "label": "Ссылка — URL", "type": "text"},
        {"path": "works.bg", "label": "Фон", "type": "image"},
     ],
     "lists": [
         {"path": "works.items", "label": "Фотографии работ", "titleField": "alt",
          "tpl": {"url": "", "alt": "Кухня на заказ"},
          "item": [
              {"path": "url", "label": "Картинка", "type": "image"},
              {"path": "alt", "label": "Alt (для SEO)", "type": "text"},
              {"path": "city", "label": "Город", "type": "text"},
              {"path": "type", "label": "Тип мебели", "type": "text"},
              {"path": "style", "label": "Стиль", "type": "text"},
              {"path": "material", "label": "Материал", "type": "text"},
              {"path": "shape", "label": "Форма", "type": "text"},
              {"path": "area", "label": "Площадь помещения", "type": "text"},
              {"path": "layout", "label": "Планировка", "type": "text"},
              {"path": "island", "label": "Остров", "type": "text"},
              {"path": "appliances", "label": "Техника / расположение", "type": "textarea", "rows": 2},
              {"path": "facade", "label": "Фасад", "type": "text"},
              {"path": "countertop", "label": "Столешница", "type": "text"},
              {"path": "handle", "label": "Ручки", "type": "text"},
              {"path": "additional", "label": "Дополнительные элементы", "type": "textarea", "rows": 2},
              {"path": "video", "label": "Видео проекта", "type": "text"},
              {"path": "description", "label": "Описание проекта", "type": "textarea", "rows": 4},
              {"path": "features", "label": "Особенности проекта", "type": "textarea", "rows": 3},
              {"path": "materials", "label": "Использованные материалы", "type": "textarea", "rows": 3},
              {"path": "hardware", "label": "Фурнитура", "type": "textarea", "rows": 3},
          ]},
     ]},

    {"id": "reviews", "group": "Контент", "title": "Отзывы", "fields": [
        {"path": "reviews.kicker", "label": "Надзаголовок", "type": "text"},
        {"path": "reviews.title", "label": "Заголовок", "type": "text"},
        {"path": "reviews.subtitle", "label": "Подзаголовок", "type": "textarea", "rows": 2},
        {"path": "reviews.hint", "label": "Подпись «Листайте»", "type": "text"},
        {"path": "reviews.watermark", "label": "Фоновая надпись секции", "type": "text", "ai": "watermark"},
        {"path": "reviews.more_text", "label": "Строка под каруселью", "type": "text"},
        {"path": "reviews.more_label", "label": "Ссылка — текст", "type": "text"},
        {"path": "reviews.more_href", "label": "Ссылка — URL", "type": "text"},
        {"path": "reviews.bg", "label": "Фон", "type": "image"},
        {"path": "reviews.video_poster", "label": "Превью для видеоотзывов", "type": "image"},
     ],
     "lists": [
         {"path": "reviews.items", "label": "Отзывы", "titleField": "name",
          "tpl": {"name": "", "sub": "", "stars": 5, "avatar": "", "text": "", "video": "", "poster": "", "photo": ""},
          "item": [
              {"path": "name", "label": "Имя", "type": "text"},
              {"path": "sub", "label": "Что заказывали", "type": "text"},
              {"path": "stars", "label": "Звёзд (1-5)", "type": "text"},
              {"path": "avatar", "label": "Аватар", "type": "image"},
              {"path": "text", "label": "Текст отзыва", "type": "textarea", "rows": 4},
              {"path": "photo", "label": "Фото к отзыву (необязательно)", "type": "image", "hint": "Покажется под текстом отзыва."},
              {"path": "video", "label": "Видео: ссылка для iframe (vk video_ext.php)", "type": "text"},
              {"path": "poster", "label": "Превью видео", "type": "image"},
          ]},
     ]},

    {"id": "services", "group": "Контент", "title": "Услуги", "fields": [
        {"path": "services.kicker", "label": "Надзаголовок", "type": "text"},
        {"path": "services.title", "label": "Заголовок", "type": "text"},
        {"path": "services.subtitle", "label": "Подзаголовок", "type": "textarea", "rows": 2},
        {"path": "services.watermark", "label": "Фоновая надпись секции", "type": "text", "ai": "watermark"},
        {"path": "services.bg", "label": "Фон", "type": "image"},
     ],
     "lists": [
         {"path": "services.items", "label": "Услуги", "titleField": "title",
          "tpl": {"title": "", "text": "", "icon": ""},
          "item": [
              {"path": "title", "label": "Название", "type": "text"},
              {"path": "text", "label": "Описание", "type": "textarea", "rows": 2, "ai": "improve"},
              _svg_icon(),
          ]},
     ]},

    {"id": "process", "group": "Контент", "title": "Этапы работы", "fields": [
        {"path": "process.kicker", "label": "Надзаголовок", "type": "text"},
        {"path": "process.title", "label": "Заголовок", "type": "text"},
        {"path": "process.bg", "label": "Фон", "type": "image"},
     ],
     "lists": [
         {"path": "process.items", "label": "Этапы", "titleField": "title",
          "tpl": {"n": "07", "title": "", "text": ""},
          "item": [
              {"path": "n", "label": "Номер", "type": "text"},
              {"path": "title", "label": "Заголовок", "type": "text"},
              {"path": "text", "label": "Текст", "type": "textarea", "rows": 2},
          ]},
     ]},

    {"id": "guarantees", "group": "Контент", "title": "Гарантии", "fields": [
        {"path": "guarantees.kicker", "label": "Надзаголовок", "type": "text"},
        {"path": "guarantees.title", "label": "Заголовок", "type": "text"},
        {"path": "guarantees.bg", "label": "Фон", "type": "image"},
     ],
     "lists": [
         {"path": "guarantees.items", "label": "Пункты", "titleField": "title",
          "tpl": {"title": "", "text": "", "icon": ""},
          "item": [
              {"path": "title", "label": "Заголовок", "type": "text"},
              {"path": "text", "label": "Текст", "type": "textarea", "rows": 2},
              _svg_icon(),
          ]},
     ]},

    {"id": "cities", "group": "Контент", "title": "Города", "fields": [
        {"path": "cities.kicker", "label": "Надзаголовок", "type": "text"},
        {"path": "cities.title", "label": "Заголовок", "type": "text"},
        {"path": "cities.subtitle", "label": "Подзаголовок", "type": "textarea", "rows": 2},
        {"path": "cities.bg", "label": "Фон", "type": "image"},
     ],
     "lists": [
         {"path": "cities.items", "label": "Города", "titleField": "name",
          "tpl": {"name": "", "text": ""},
          "item": [
              {"path": "name", "label": "Город", "type": "text"},
              {"path": "text", "label": "Текст", "type": "textarea", "rows": 2, "ai": "city_text"},
          ]},
     ]},

    {"id": "cta", "group": "Контент", "title": "Призыв к действию", "fields": [
        {"path": "cta.title", "label": "Заголовок", "type": "text"},
        {"path": "cta.text", "label": "Текст (можно HTML)", "type": "textarea", "rows": 3, "ai": "cta_text"},
        {"path": "cta.button", "label": "Кнопка", "type": "text"},
        {"path": "cta.phone_raw", "label": "Телефон для tel:", "type": "text"},
        {"path": "cta.bg", "label": "Фон", "type": "image"},
     ]},

    {"id": "contacts", "group": "Контент", "title": "Контакты", "fields": [
        {"path": "contacts.kicker", "label": "Надзаголовок", "type": "text"},
        {"path": "contacts.title", "label": "Заголовок", "type": "text"},
        {"path": "contacts.subtitle", "label": "Подзаголовок", "type": "textarea", "rows": 2},
        {"path": "contacts.call_label", "label": "Подпись в карточке звонка", "type": "text"},
        {"path": "contacts.call_number", "label": "Телефон в карточке", "type": "text"},
        {"path": "contacts.call_hint", "label": "Текст под телефоном", "type": "textarea", "rows": 2},
        {"path": "contacts.bg", "label": "Фон", "type": "image"},
     ],
     "lists": [
         {"path": "contacts.lines", "label": "Строки контактов", "titleField": "label",
          "tpl": {"label": "", "value": "", "href": "", "icon": ""},
          "item": [
              {"path": "label", "label": "Подпись", "type": "text"},
              {"path": "value", "label": "Значение", "type": "text"},
              {"path": "href", "label": "Ссылка (если нужна)", "type": "text"},
              _svg_icon(),
          ]},
         {"path": "contacts.buttons", "label": "Кнопки связи", "titleField": "label",
          "tpl": {"label": "", "href": "", "cls": "c-call", "external": False, "icon": ""},
          "item": [
              {"path": "label", "label": "Текст", "type": "text"},
              {"path": "href", "label": "Ссылка", "type": "text"},
              {"path": "cls", "label": "Вид", "type": "select", "options": ["c-call", "c-tg", "c-max"]},
              {"path": "external", "label": "Открывать в новой вкладке", "type": "check"},
              _svg_icon(),
          ]},
     ]},

    {"id": "footer", "group": "Контент", "title": "Подвал", "fields": [
        {"path": "footer.line", "label": "Строка описания", "type": "text"},
        {"path": "footer.copyright", "label": "Копирайт", "type": "text"},
     ],
     "lists": [
         {"path": "footer.socials", "label": "Кнопки соцсетей", "titleField": "label",
          "tpl": {"label": "", "href": "", "icon": ""},
          "item": [
              {"path": "label", "label": "Подпись (title)", "type": "text"},
              {"path": "href", "label": "Ссылка", "type": "text"},
              _svg_icon(),
          ]},
     ]},

    {"id": "cookie", "group": "Контент", "title": "Cookie-баннер", "fields": [
        {"path": "cookie.text", "label": "Текст", "type": "textarea", "rows": 2},
        {"path": "cookie.link_label", "label": "Ссылка на политику — текст", "type": "text"},
        {"path": "cookie.link_href", "label": "Ссылка на политику — URL", "type": "text",
         "hint": "Пусто = ссылка не показывается."},
        {"path": "cookie.button", "label": "Кнопка", "type": "text"},
     ]},

    {"id": "page404", "group": "Контент", "title": "Страница 404", "fields": [
        {"path": "page404.title", "label": "Заголовок", "type": "text"},
        {"path": "page404.text", "label": "Текст", "type": "textarea", "rows": 2},
        {"path": "page404.button", "label": "Кнопка", "type": "text"},
     ]},

    {"id": "project_quiz", "group": "Контент", "title": "Расчёт проекта",
     "hint": "Единая форма расчёта проекта на сайте. Заголовки, подписи и фоновая фотография редактируются здесь.",
     "fields": [
         {"path": "quiz.kicker", "label": "Надзаголовок", "type": "text"},
         {"path": "quiz.title", "label": "Заголовок", "type": "text"},
         {"path": "quiz.subtitle", "label": "Описание", "type": "textarea", "rows": 2},
         {"path": "quiz.step1_title", "label": "Шаг 1", "type": "text"},
         {"path": "quiz.step2_title", "label": "Шаг 2", "type": "text"},
         {"path": "quiz.step3_title", "label": "Шаг 3", "type": "text"},
         {"path": "quiz.city_label", "label": "Подпись города", "type": "text"},
         {"path": "quiz.type_label", "label": "Подпись типа мебели", "type": "text"},
         {"path": "quiz.style_label", "label": "Подпись стиля", "type": "text"},
         {"path": "quiz.dimensions_label", "label": "Подпись размеров", "type": "text"},
         {"path": "quiz.details_label", "label": "Подпись пожеланий", "type": "text"},
         {"path": "quiz.name_label", "label": "Подпись имени", "type": "text"},
         {"path": "quiz.phone_label", "label": "Подпись телефона", "type": "text"},
         {"path": "quiz.submit_label", "label": "Кнопка отправки", "type": "text"},
         {"path": "quiz.success_title", "label": "Заголовок после отправки", "type": "text"},
         {"path": "quiz.success_text", "label": "Текст после отправки", "type": "textarea", "rows": 2},
         {"path": "quiz.bg", "label": "Фоновая фотография", "type": "image"}
     ]},

    {"id":"local_seo","group":"SEO и код","title":"SEO-страницы городов","hint":"Отдельные индексируемые страницы Ростова-на-Дону, Батайска и Азова.","fields":[{"type":"info","text":"Страницы: /rostov-na-donu/ · /bataysk/ · /azov/. Для запроса «кухни на заказ Батайск» используется отдельная Title, Description и текст страницы."}]},

    {"id": "guide", "group": "Помощь", "title": "Инструкция для админов",
     "hint": "Подробный порядок работы с сайтом. Если сомневаетесь — сначала сохраните копию.",
     "fields": [
         {"type": "info", "text": "<b>1. Изменение текста</b>\nОткройте нужный раздел слева → измените поле → нажмите «Сохранить». До сохранения сайт не меняется."},
         {"type": "info", "text": "<b>2. Фото</b>\nВ поле картинки можно вставить ссылку, загрузить файл кнопкой «Файл» или выбрать уже загруженное через «Медиа». Лучше загружать JPG/WebP до 8 МБ."},
         {"type": "info", "text": "<b>3. Списки</b>\nРаботы, услуги, отзывы и этапы добавляются кнопкой «+ Добавить». Стрелки меняют порядок. Удаление просит подтверждение."},
         {"type": "info", "text": "<b>4. Заявки</b>\nВсе обращения с формы сайта находятся в разделе «Заявки». Новые отмечены золотой точкой. Откройте телефон клиента для звонка и после просмотра отметьте заявку прочитанной."},
         {"type": "info", "text": "<b>5. Сохранение</b>\nЕсли снизу появилась панель «Есть несохранённые изменения», нажмите «Сохранить». Перед перезаписью автоматически создаётся резервная копия."},
         {"type": "info", "text": "<b>6. Если что-то испортили</b>\nНе паникуйте. Нажмите «Отменить», если ещё не сохраняли. Если уже сохранили — откройте «История версий», подставьте нужную копию и сохраните её."},
         {"type": "info", "text": "<b>7. SEO</b>\nTitle и Description должны описывать реальные услуги и города. Не вставляйте огромные списки слов в видимый текст сайта — поисковику важнее полезный контент."},
         {"type": "info", "text": "<b>8. Что нельзя выдумывать</b>\nНе добавляйте от себя цены, сроки, гарантию, бесплатные услуги, материалы или города. Если факт неизвестен — сначала спросите Романа."},
         {"type": "info", "text": "<b>9. Проверка сайта</b>\nПосле крупных изменений нажмите «Открыть сайт», проверьте телефон, кнопки, фото и мобильную версию. На телефоне меню и форма должны оставаться удобными."},
         {"type": "info", "text": "<b>10. Правило перед публикацией</b>\nСначала проверить → потом сохранить → потом открыть сайт в новой вкладке → затем ещё раз проверить на телефоне."},
         {"type": "info", "text": "<b>11. GitHub</b>\nПосле сохранения CMS может автоматически отправлять снимок контента в репозиторий GitHub. Для этого на хостинге должен быть задан GITHUB_TOKEN с правом Contents: write. Сам токен в админке не хранится и посетителям не показывается."}
     ]},

    {"id":"legal_pages","group":"Контент","title":"Правовые страницы","hint":"Редактирование документов сайта. Заголовок — название страницы в браузере; текст — содержание документа. Сохраняйте изменения и проверяйте страницы /privacy, /personal-data-consent и /ip.","fields":[
        {"type":"info","text":"<b>Политика конфиденциальности</b> — объясняет посетителям, какие данные сайт обрабатывает, зачем и как с ними связаться."},
        {"path":"legal_pages.privacy.title","label":"Политика · заголовок","type":"text","hint":"Название документа в верхней части страницы."},
        {"path":"legal_pages.privacy.body","label":"Политика · полный текст","type":"textarea","rows":12,"hint":"Основной текст политики. Абзацы разделяйте пустой строкой."},
        {"type":"info","text":"<b>Согласие</b> — текст, с которым пользователь соглашается при отправке формы."},
        {"path":"legal_pages.consent.title","label":"Согласие · заголовок","type":"text"},
        {"path":"legal_pages.consent.body","label":"Согласие · полный текст","type":"textarea","rows":10,"hint":"Абзацы разделяйте пустой строкой."},
        {"type":"info","text":"<b>ИП руководителя</b> — сведения о предпринимателе и реквизитах."},
        {"path":"legal_pages.ip.title","label":"ИП · заголовок","type":"text"},
        {"path":"legal_pages.ip.body","label":"ИП · основной текст","type":"textarea","rows":10,"hint":"Абзацы разделяйте пустой строкой."}
    ]},

    {"id":"site_status","group":"Настройки сайта","title":"Режим обслуживания","hint":"Включайте только на время реальных технических работ. Админка останется доступна; посетители увидят отдельную страницу с сообщением и сроком обновления.","fields":[
        {"type":"info","text":"<b>Как работает</b> — переключатель ниже показывает посетителям аккуратную страницу обслуживания вместо главной. Не забудьте выключить режим после завершения работ."},
        {"path":"site_status.maintenance","label":"Публичный сайт на техработах","type":"check","chkLabel":"Включено: показывать страницу технических работ"},
        {"path":"site_status.title","label":"Заголовок страницы","type":"text","hint":"Например: «Сайт временно обновляется»."},
        {"path":"site_status.message","label":"Сообщение посетителям","type":"textarea","rows":5,"hint":"Напишите, что происходит и как связаться с мастерской, если клиенту нужно срочно обсудить заказ."},
        {"path":"site_status.eta","label":"Ориентировочное время возвращения","type":"text","hint":"Необязательно. Указывайте только если срок известен; иначе оставьте пустым."},
        {"path":"site_status.contact","label":"Контакт для срочной связи","type":"text","hint":"Например, телефон +7 (950) 846-53-97."}
    ]},
    {"id":"new_year","group":"Настройки сайта","title":"Новогодний стиль","hint":"Гирлянда под шапкой и снег на главном фото. Снимите галочку и сохраните изменения, чтобы вернуть обычный вид сайта.","fields":[
        {"path":"new_year.enabled","label":"Новогоднее оформление","type":"check","chkLabel":"Включить новогодний стиль"}
    ]},
    {"id":"site_notice","group":"Настройки сайта","title":"Сообщение «Возможны сбои»","hint":"Текстовое уведомление для планового обновления или временных неполадок. Можно написать любое сообщение. Оно появляется сверху сайта, только когда включено.","fields":[
        {"path":"site_notice.enabled","label":"Показывать уведомление","type":"check","chkLabel":"Включено"},
        {"path":"site_notice.title","label":"Короткий заголовок","type":"text","hint":"Например: «Возможны временные сбои»."},
        {"path":"site_notice.message","label":"Полный текст уведомления","type":"textarea","rows":5,"hint":"Можно указать, какие функции затронуты, что уже делается и что посетителю предпринять."}
    ]},

    {"id": "diagnostics", "group": "Инструменты", "title": "Диагностика",
     "hint": "Одна кнопка проверяет CMS, рендер, Storage, заявки и скорость ответа.",
     "fields": [{"type":"buttons","buttons":[{"act":"diagnostics","label":"Полная диагностика","cls":"btn-gold"}]},{"type":"info","text":"<div id=\"diagnosticsOut\" class=\"info\">Диагностика запускается вручную и ничего не меняет.</div>"}]},

    {"id": "tools", "group": "Инструменты", "title": "Инструменты и связь",
     "hint": "Проверка связей, бэкап контента, генерация текстов через AI.",
     "fields": [
         {"type": "buttons", "buttons": [
             {"act": "status", "label": "Проверить связи", "cls": "btn-gold"},
             {"act": "ai-seo", "label": "Сгенерировать SEO через AI", "cls": ""},
             {"act": "export", "label": "Скачать бэкап (JSON)", "cls": ""},
             {"act": "import", "label": "Загрузить бэкап", "cls": ""},
             {"act": "preview", "label": "Предпросмотр", "cls": ""},
             {"act": "open", "label": "Открыть сайт", "cls": ""},
             {"act": "reload", "label": "Отменить изменения", "cls": "btn-red"},
         ]},
         {"type": "info", "text": "<div id=\"toolsOut\" class=\"info\">Нажмите «Проверить связи», чтобы увидеть состояние базы, хранилища и AI.</div>"},
         {"type": "info", "text": "<b>Как сохраняется контент</b>\nТексты и фото лежат в Supabase, а не в файле mebel.py — поэтому деплой на хостинге их не сбрасывает.\nКаждое сохранение делает резервную копию (вкладка «История версий»).\nЕсли база изменилась из другого окна или с другого устройства — админка предупредит и не даст молча перезаписать."},
     ]},
    {"id": "history", "group": "Инструменты", "title": "История версий",
     "hint": "Резервные копии делаются автоматически при каждом сохранении (последние 40).",
     "fields": [
         {"type": "buttons", "buttons": [{"act": "history", "label": "Обновить список", "cls": "btn-gold"}]},
         {"type": "info", "text": "<div id=\"histOut\">Нажмите «Обновить список».</div>"},
     ]},
]

_SCHEMA_JSON = json.dumps(ADMIN_SCHEMA, ensure_ascii=False)


# ============================================================
#  АДМИНКА (HTML)
# ============================================================
ADMIN_LOGIN_HTML = "<!DOCTYPE html><html lang=\"ru\"><head><meta charset=\"UTF-8\"><link rel=\"icon\" type=\"image/jpeg\" sizes=\"256x256\" href=\"https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/logo/logo-256.jpg\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\"><title>Вход — Кухни Островский</title><style id=\"ostrovskyLoginUnified2026\">\n:root{color-scheme:dark}*{box-sizing:border-box}html,body{min-height:100%;margin:0}\nbody{min-height:100vh;display:grid;place-items:center;padding:22px;background:linear-gradient(145deg,#26312d,#1b2421 64%,#202825);color:#F1F2EC;font:15px/1.55 Manrope,system-ui,sans-serif}\nbody:before{content:\"\";position:fixed;inset:0;pointer-events:none;background:radial-gradient(ellipse at 82% 0%,rgba(85,155,152,.14),transparent 52%),radial-gradient(ellipse at 0% 70%,rgba(185,166,139,.06),transparent 55%)}\n.card{position:relative;width:min(100%,440px);padding:clamp(26px,5vw,42px);background:#293530;border:1px solid rgba(190,221,214,.18);border-radius:12px;box-shadow:0 24px 70px rgba(0,0,0,.28)}\nh1{margin:0 0 9px;color:#F1F2EC;font-size:27px;letter-spacing:-.04em;text-align:center}p.sub{margin:0 0 28px;color:#b7c3bc;text-align:center;font-size:13px}\nlabel{display:block;margin:0 0 8px;color:#c0ddd5;font-size:12px;font-weight:650;letter-spacing:.06em}\ninput{display:block;width:100%;min-height:50px;margin:0 0 18px;padding:13px 14px;background:#202b27;color:#F1F2EC;border:1px solid rgba(190,221,214,.2);border-radius:7px;font:inherit}\ninput:focus{outline:none;border-color:#78b6ad;box-shadow:0 0 0 3px rgba(24,24,27,.12)}\nbutton{width:100%;min-height:52px;padding:13px 18px;background:#6eaaa1;color:#17221e;border:1px solid #6eaaa1;border-radius:7px;font:inherit;font-weight:650;font-size:14px;line-height:1.2;cursor:pointer;transition:background .2s,border-color .2s,transform .2s}\nbutton:hover{background:#8ac0b7;border-color:#8ac0b7;transform:translateY(-1px)}\n.err{margin:0 0 16px;padding:11px 13px;background:rgba(175,63,63,.16);border:1px solid rgba(230,110,110,.3);border-radius:7px;color:#ffb5b5;text-align:center}.hint{margin-top:17px;color:#93a49c;font-size:11.5px;text-align:center;line-height:1.5}\n@media(max-width:420px){.card{padding:25px 20px}h1{font-size:24px}}\n</style></head><body class=\"admin-login\">\n<form class=\"card\" method=\"POST\" action=\"/admin/login\">\n<h1>Кухни Островский</h1><p class=\"sub\">Панель управления сайтом</p>__ERROR__\n<label>Логин</label><input type=\"text\" name=\"login\" required autofocus autocomplete=\"username\">\n<label>Пароль</label><input type=\"password\" name=\"password\" required autocomplete=\"current-password\">\n<label>Код 2FA (если включён)</label><input type=\"text\" name=\"code\" inputmode=\"numeric\" maxlength=\"6\" autocomplete=\"one-time-code\">\n<button>Войти</button>\n<div class=\"hint\">Логин и пароль задаются переменными ADMIN_LOGIN и ADMIN_PASSWORD на хостинге.</div>\n</form></body></html>"

ADMIN_HTML = '<!DOCTYPE html><html lang="ru"><head><meta charset="UTF-8"><link rel="icon" type="image/jpeg" sizes="256x256" href="https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/logo/logo-256.jpg"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Админка — Кухни Островский</title><style>\n*{margin:0;padding:0;box-sizing:border-box}\n:root{--g:#b8b2a9;--gs:#e8e3da;--gd:#8f8a82;--bd:rgba(160,155,148,.14);--mut:#a2988a}\nhtml{scroll-behavior:smooth}\nbody{font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;background:#0c0a07;color:#f3ede2;line-height:1.55;min-height:100vh;overflow-x:hidden}\nhtml{min-height:100%;overflow-y:auto;-webkit-overflow-scrolling:touch;touch-action:pan-y}body{touch-action:pan-y;overscroll-behavior-y:auto;-webkit-overflow-scrolling:touch}main,.main,.content,.workspace,.editor,.section-content{touch-action:pan-y;min-width:0}textarea,input,select{touch-action:pan-y}nav.side{overscroll-behavior:contain;-webkit-overflow-scrolling:touch;touch-action:pan-y}\nbody::before{content:"";position:fixed;inset:0;z-index:-2;background:radial-gradient(1100px 620px at 88% -14%,rgba(160,155,148,.13),transparent 60%),radial-gradient(900px 560px at -10% 30%,rgba(160,155,148,.07),transparent 58%),radial-gradient(1200px 700px at 50% 120%,rgba(163,124,63,.13),transparent 62%),linear-gradient(180deg,#0e0c08,#0a0806 55%,#0c0a07)}\nbody::after{content:"";position:fixed;inset:0;z-index:-1;pointer-events:none;opacity:.45;background-image:radial-gradient(rgba(255,255,255,.04) 1px,transparent 1px);background-size:3px 3px}\n@keyframes fadeUp{from{opacity:0;transform:translate3d(0,14px,0)}to{opacity:1;transform:none}}\n@keyframes softPulse{0%,100%{box-shadow:0 0 0 0 rgba(160,155,148,.45)}50%{box-shadow:0 0 0 6px rgba(160,155,148,0)}}\n@keyframes skel{0%{background-position:-200% 0}100%{background-position:200% 0}}\nheader{position:sticky;top:0;z-index:30;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;padding:11px 20px;background:rgba(12,10,7,.86);backdrop-filter:blur(14px);border-bottom:1px solid var(--bd)}\n.brand{font-family:Georgia,serif;font-size:19px;color:var(--gs);display:flex;align-items:center;gap:11px}\n.brand .mark{width:26px;height:26px;border-radius:50%;background:linear-gradient(140deg,#e7d2a7,#c69f5a);box-shadow:inset 0 1px 0 rgba(255,255,255,.45),0 5px 16px -7px rgba(0,0,0,.9);animation:softPulse 5s ease-in-out infinite;flex-shrink:0}\n.brand span{font-size:11px;opacity:.6;font-family:system-ui;letter-spacing:1.4px;text-transform:uppercase}\n.actions{display:flex;gap:8px;flex-wrap:wrap;align-items:center}\n.btn{padding:9px 15px;border-radius:6px;border:1px solid rgba(160,155,148,.18);background:rgba(255,255,255,.03);color:#f3ede2;font-size:13px;font-weight:500;cursor:pointer;text-decoration:none;font-family:inherit;display:inline-flex;align-items:center;gap:6px;transition:background .35s cubic-bezier(.16,1,.3,1),border-color .35s,color .35s,transform .35s cubic-bezier(.16,1,.3,1),box-shadow .35s}\n.btn:hover{border-color:rgba(160,155,148,.5);background:rgba(160,155,148,.08);transform:translateY(-1px)}\n.btn:active{transform:translateY(0)}\n.btn:disabled{opacity:.5;cursor:default;transform:none}\n@media(hover:hover) and (pointer:fine){.overview-card,.dash,.lead-card,.item,.info,.diag-row,.field,.preview-frame{transition:transform .32s cubic-bezier(.16,1,.3,1),box-shadow .32s,border-color .32s,background .32s}.overview-card:hover,.dash:hover,.lead-card:hover,.item:hover{transform:translateY(-2px);box-shadow:0 18px 45px -32px #000;border-color:rgba(160,155,148,.24)}.btn:hover{transform:translateY(-1px) translateZ(0)}}\n.btn-gold{background:linear-gradient(180deg,#d8b677,#c9a260);color:#14100a;border-color:rgba(255,255,255,.14);box-shadow:inset 0 1px 0 rgba(255,255,255,.3),0 8px 20px -14px rgba(0,0,0,.85)}\n.btn-gold:hover{background:linear-gradient(180deg,#e0bf82,#d0aa68);box-shadow:inset 0 1px 0 rgba(255,255,255,.36),0 12px 24px -15px rgba(0,0,0,.9)}\n.btn-red{background:rgba(220,70,70,.09);border-color:rgba(220,70,70,.28);color:#ff9d9d}\n.btn-red:hover{background:rgba(220,70,70,.16);border-color:rgba(220,70,70,.45)}\n/* Soft dimensional controls: restrained highlights, depth and tactile press feedback. */\n.btn{position:relative;transition:transform .18s ease,box-shadow .18s ease,background .18s ease;border-radius:11px;box-shadow:inset 0 1px 0 rgba(255,255,255,.07),0 3px 0 rgba(0,0,0,.2),0 8px 18px -14px rgba(0,0,0,.85)}\n.btn:hover{transform:translateY(-2px);box-shadow:inset 0 1px 0 rgba(255,255,255,.1),0 4px 0 rgba(0,0,0,.2),0 12px 24px -15px rgba(0,0,0,.9)}\n.btn:active{transform:translateY(1px);box-shadow:inset 0 2px 5px rgba(0,0,0,.2),0 1px 0 rgba(0,0,0,.18)}\n.btn-gold{box-shadow:inset 0 1px 0 rgba(255,255,255,.35),0 3px 0 #98743e,0 10px 22px -14px rgba(0,0,0,.85)}\n.btn-gold:hover{box-shadow:inset 0 1px 0 rgba(255,255,255,.42),0 4px 0 #98743e,0 13px 25px -14px rgba(0,0,0,.9)}\n.consult-inline-link{color:var(--gold-soft);text-decoration:underline;text-decoration-color:rgba(160,155,148,.45);text-underline-offset:4px;font-weight:700;transition:color .2s ease}\n.consult-inline-link:hover{color:#fff}\n.lead-delete{border-color:rgba(255,115,115,.28)!important;color:#ffb1b1!important;background:linear-gradient(180deg,rgba(150,38,38,.24),rgba(90,18,18,.18))!important}\n.lead-delete:hover{background:linear-gradient(180deg,rgba(180,48,48,.34),rgba(100,18,18,.25))!important}\n\n.btn.pulse{animation:softPulse 2s ease-in-out infinite}\n.layout{display:flex;gap:10px;min-height:calc(100vh - 56px);align-items:flex-start}\nnav.side{width:254px;flex-shrink:0;position:sticky;top:56px;max-height:calc(100vh - 56px);overflow-y:auto;padding:12px 0 40px;background:rgba(0,0,0,.26);border-right:1px solid var(--bd);scrollbar-width:thin}\nnav.side::-webkit-scrollbar{width:8px}\nnav.side::-webkit-scrollbar-thumb{background:rgba(160,155,148,.16);border-radius:4px}\n.side-search{position:relative;margin:0 14px 12px;animation:fadeUp .5s cubic-bezier(.16,1,.3,1) both}\n.side-search input{width:100%;padding:10px 12px 10px 33px;background:rgba(0,0,0,.4);border:1px solid var(--bd);border-radius:8px;color:#fff;font-size:13px;font-family:inherit;transition:border-color .35s,box-shadow .35s,background .35s}\n.side-search input:focus{outline:none;border-color:rgba(160,155,148,.5);box-shadow:0 0 0 3px rgba(160,155,148,.09);background:rgba(0,0,0,.55)}\n\nnav.side a.changed{box-shadow:inset 0 0 0 1px rgba(160,155,148,.18);margin:2px 8px;border-radius:8px;padding-left:18px}\nnav.side a.changed:after{content:"ВНИМАНИЕ";font-size:8px;letter-spacing:.7px;color:#ecd09c;opacity:.85;animation:adminAttention 1.8s infinite}\n.side-search .ic{position:absolute;left:11px;top:50%;transform:translateY(-50%);color:var(--g);opacity:.75;font-size:14px;pointer-events:none}\nnav.side a{position:relative;display:flex;align-items:center;gap:9px;padding:10px 18px;color:var(--mut);font-size:13.5px;cursor:pointer;border-left:2px solid transparent;transition:color .35s,background .35s,padding-left .35s,border-color .35s}\nnav.side a:hover{color:#fff;background:rgba(255,255,255,.035);padding-left:22px}\nnav.side a.active{color:var(--gs);border-left-color:var(--g);background:linear-gradient(90deg,rgba(160,155,148,.13),transparent)}\n/* Боковая панель — современная карточка в стиле референса */\nnav.side{margin:10px 0 10px 10px;width:236px;top:66px;max-height:calc(100vh - 76px);border:1px solid rgba(150,177,205,.13);border-radius:18px;background:linear-gradient(180deg,rgba(20,39,58,.97),rgba(10,24,38,.98));box-shadow:0 24px 70px -35px #000,inset 0 1px 0 rgba(255,255,255,.04);padding:10px 7px 16px}\nnav.side .nav-group{padding:14px 12px 7px;color:#718297;letter-spacing:1.7px}\nnav.side a{margin:2px 0;padding:9px 10px;border-left:0;border-radius:11px;color:#8290a0;gap:9px}\nnav.side a:hover{padding-left:13px;background:rgba(255,255,255,.045);color:#dbe3eb}\nnav.side a.active{padding-left:10px;color:#f0eadf;border-left:0;background:linear-gradient(135deg,rgba(160,155,148,.15),rgba(255,255,255,.055));box-shadow:inset 0 1px 0 rgba(255,255,255,.06),0 8px 22px -16px #000}\nnav.side a.changed{margin:2px 0;padding-left:10px}\nnav.side a.changed:hover{padding-left:13px}\nnav.side .nav-ico{background:rgba(255,255,255,.025);border-color:rgba(255,255,255,.045);color:#73869a}\nnav.side::-webkit-scrollbar-thumb{background:rgba(170,191,214,.16)}\n\nnav.side a .cap{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}\nnav.side a .dot{width:6px;height:6px;border-radius:50%;background:var(--g);opacity:0;transform:scale(.4);transition:opacity .35s,transform .35s;flex-shrink:0}\nnav.side a .nav-ico{width:23px;height:23px;display:grid;place-items:center;border-radius:8px;color:#718093;background:rgba(255,255,255,.025);border:1px solid rgba(255,255,255,.035);font-size:12px;font-weight:700;transition:color .35s,background .35s,border-color .35s,transform .35s;flex-shrink:0}nav.side a:hover .nav-ico,nav.side a.active .nav-ico{color:var(--gs);background:rgba(160,155,148,.08);border-color:rgba(160,155,148,.16);transform:translateY(-1px)}\nnav.side a.changed .dot{opacity:1;transform:none;box-shadow:0 0 10px rgba(160,155,148,.85)}\n.nav-group{padding:14px 18px 6px;font-size:10.5px;letter-spacing:2px;text-transform:uppercase;color:#6f6659;font-weight:700}\nmain{flex:1;min-width:0;max-width:1080px;padding:24px clamp(16px,3vw,30px) 150px;animation:fadeUp .5s cubic-bezier(.16,1,.3,1)}\n.page-head{display:flex;align-items:flex-start;justify-content:space-between;gap:18px;margin-bottom:18px}.eyebrow-admin{display:inline-flex;align-items:center;gap:7px;color:#738193;font-size:10px;letter-spacing:2px;font-weight:800}.live-pill{display:inline-flex;align-items:center;gap:8px;padding:8px 11px;border:1px solid rgba(160,155,148,.12);background:rgba(255,255,255,.025);border-radius:999px;color:#9e9588;font-size:11px}.live-pill i{width:7px;height:7px;border-radius:50%;background:#7bd69c;box-shadow:0 0 0 0 rgba(123,214,156,.5);animation:softPulse 2s infinite}.empty-leads{display:flex;flex-direction:column;gap:5px;align-items:center;justify-content:center;min-height:180px;text-align:center}.empty-leads strong{font-size:16px;color:#eee4d5}.empty-leads span{font-size:12px;color:#776f63}\nh2{font-family:Georgia,serif;font-size:24px;color:#fff;margin-bottom:6px}\np.hint{color:var(--mut);font-size:13px;margin-bottom:18px}\n.field{margin-bottom:15px;position:relative;animation:fadeUp .5s cubic-bezier(.16,1,.3,1) both;animation-delay:var(--d,0s)}\n.field>label{display:flex;align-items:center;gap:8px;color:var(--gs);font-size:11px;letter-spacing:1.2px;text-transform:uppercase;margin-bottom:6px;font-weight:600}\n.field input,.field textarea,.field select{width:100%;padding:10px 13px;background:rgba(0,0,0,.38);border:1px solid rgba(255,255,255,.1);border-radius:8px;color:#fff;font-size:14px;font-family:inherit;transition:border-color .35s,box-shadow .35s,background .35s}\n.field textarea{resize:vertical;min-height:64px;line-height:1.55}\n.field input:focus,.field textarea:focus,.field select:focus{outline:none;border-color:rgba(160,155,148,.55);box-shadow:0 0 0 3px rgba(160,155,148,.09);background:rgba(0,0,0,.5)}\n.field .mono{font-family:ui-monospace,Consolas,monospace;font-size:12.5px}\n.changed-field{animation:fieldFlash .8s ease both}.char-count{position:absolute;right:2px;bottom:3px;color:#6f6659;font-size:10px;pointer-events:none}@keyframes fieldFlash{0%{box-shadow:0 0 0 0 rgba(160,155,148,0)}35%{box-shadow:0 0 0 3px rgba(160,155,148,.12)}100%{box-shadow:none}}\n.fhint{color:#6f6659;font-size:11.5px;margin-top:5px}\n.img-row{display:flex;gap:6px;align-items:stretch}\n.img-row input{flex:1}\n.prev{margin-top:8px}.prev img{max-width:190px;border-radius:8px;display:block;border:1px solid rgba(255,255,255,.1);animation:fadeUp .5s cubic-bezier(.16,1,.3,1) both}\n.color-row{display:flex;gap:8px;align-items:center}.color-row input[type=color]{width:52px;height:40px;padding:2px;cursor:pointer}\n.chk{display:flex;align-items:center;gap:9px;font-size:14px;color:#d8cfbe;cursor:pointer}\n.chk input{width:18px;height:18px;accent-color:#b8b2a9;cursor:pointer}\n.ai{padding:2px 8px;font-size:12px;border-radius:6px;background:rgba(160,155,148,.12);border-color:rgba(160,155,148,.35);color:var(--gs)}\n.mini{padding:5px 10px;font-size:12px;border-radius:6px}\n.item{background:rgba(255,255,255,.028);border:1px solid rgba(255,255,255,.075);border-radius:11px;padding:15px;margin-bottom:12px;animation:fadeUp .5s cubic-bezier(.16,1,.3,1) both;animation-delay:var(--d,0s);transition:border-color .4s,background .4s,transform .4s cubic-bezier(.16,1,.3,1)}\n.item:hover{border-color:rgba(160,155,148,.2);background:rgba(255,255,255,.04)}\n.item-head{display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;gap:8px;flex-wrap:wrap}\n.item-head strong{color:var(--gs);font-size:13px;word-break:break-word}\n.item-tools{display:flex;gap:6px}\n.list-head{display:flex;justify-content:space-between;align-items:baseline;margin:24px 0 10px;border-top:1px solid var(--bd);padding-top:14px}\n.list-head strong{color:#fff;font-family:Georgia,serif;font-size:17px}\n.list-head .muted{color:#6f6659;font-size:12px}\n.info{background:rgba(160,155,148,.06);border:1px solid rgba(160,155,148,.2);border-radius:10px;padding:14px 16px;font-size:13px;color:#e0d6c4;margin-bottom:14px;white-space:pre-wrap;animation:fadeUp .5s cubic-bezier(.16,1,.3,1) both}\n.info b{color:var(--gs)}\n.status{font-size:11.5px;padding:4px 10px;border-radius:6px;display:inline-block;font-weight:600}\n.status.ok{background:rgba(80,200,120,.14);color:#7ee0a0;border:1px solid rgba(80,200,120,.35)}\n.status.bad{background:rgba(220,60,60,.14);color:#ff9a9a;border:1px solid rgba(220,60,60,.35)}\n.status.saving{background:rgba(160,155,148,.18);color:var(--gs);border:1px solid rgba(160,155,148,.45)}\n.toast{position:fixed;bottom:22px;left:50%;transform:translate(-50%,150%);background:linear-gradient(180deg,#e0bf82,#cfa968);color:#14100a;padding:12px 22px;border-radius:8px;font-weight:600;font-size:13.5px;z-index:9999;transition:transform .4s cubic-bezier(.16,1,.3,1);max-width:92vw;text-align:center;box-shadow:0 18px 40px -18px rgba(0,0,0,.9)}\n.toast.show{transform:translate(-50%,0)}\n.toast.err{background:linear-gradient(180deg,#ff9a9a,#e0574a);color:#fff}\n.modal{position:fixed;inset:0;background:rgba(6,5,3,.86);display:none;align-items:center;justify-content:center;z-index:9000;padding:18px}\n.modal.open{display:flex;animation:fadeUp .35s ease both}\n.modal-card{background:#15120d;border:1px solid rgba(160,155,148,.2);border-radius:14px;width:min(920px,100%);max-height:86vh;display:flex;flex-direction:column;box-shadow:0 40px 90px -40px rgba(0,0,0,.95)}\n.modal-head{display:flex;justify-content:space-between;align-items:center;padding:14px 18px;border-bottom:1px solid var(--bd)}\n.media-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(130px,1fr));gap:10px;padding:16px;overflow-y:auto}\n.media-grid button{padding:0;border:1px solid rgba(255,255,255,.1);border-radius:9px;overflow:hidden;background:#0b0907;cursor:pointer;transition:transform .4s cubic-bezier(.16,1,.3,1),border-color .4s}\n.media-grid button:hover{transform:translateY(-3px);border-color:rgba(160,155,148,.45)}\n.media-grid img{width:100%;height:110px;object-fit:cover;display:block}\n.media-grid .nm{font-size:10.5px;color:var(--mut);padding:5px;word-break:break-all}\n.savebar{position:fixed;left:50%;bottom:-100px;transform:translateX(-50%);display:flex;align-items:center;gap:10px;padding:10px 14px;background:rgba(20,16,11,.94);border:1px solid rgba(160,155,148,.22);border-radius:11px;box-shadow:0 26px 60px -26px rgba(0,0,0,.95);z-index:8000;transition:bottom .5s cubic-bezier(.16,1,.3,1);max-width:94vw;flex-wrap:wrap;justify-content:center}\n.savebar.show{bottom:18px}\n.savebar .bt{font-size:13px;color:var(--gs)}\n.skel{height:16px;border-radius:6px;background:linear-gradient(90deg,rgba(255,255,255,.05),rgba(255,255,255,.12),rgba(255,255,255,.05));background-size:200% 100%;animation:skel 1.3s linear infinite;margin-bottom:12px}\n.skel.w40{width:40%}.skel.w70{width:70%}.skel.big{height:42px}\n.srctab{color:#6f6659;font-size:11px}\nmark.hit{background:rgba(160,155,148,.25);color:#fff;border-radius:3px;padding:0 2px}\n.lead-toolbar{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 12px}.lead-search{flex:1;min-width:180px;padding:10px 12px;border-radius:9px;border:1px solid rgba(255,255,255,.1);background:rgba(0,0,0,.35);color:#fff}.lead-filter{padding:10px 12px;border-radius:9px;border:1px solid rgba(255,255,255,.1);background:#111;color:#eee}.lead-card.unread{border-color:rgba(160,155,148,.34);box-shadow:0 14px 34px -28px rgba(160,155,148,.5)}.lead-name{font-size:16px;font-weight:700;color:#f6f4f0}.lead-phone{color:#ecd09c;text-decoration:none;font-weight:600}.lead-date{font-size:11px;color:#776f63}.lead-msg{margin-top:10px;color:#c7beaf;white-space:pre-wrap}.lead-actions{display:flex;gap:7px;flex-wrap:wrap;margin-top:12px}.preview-frame{width:100%;height:72vh;border:1px solid rgba(160,155,148,.16);background:#080706;border-radius:14px}.device-switch{display:flex;gap:7px;flex-wrap:wrap}.device-switch .active{background:rgba(160,155,148,.16);color:#fff;border-color:rgba(160,155,148,.4)}\n@media(max-width:820px){\n .layout{flex-direction:column}\n nav.side{width:100%;max-height:none;position:static;display:flex;flex-wrap:wrap;gap:6px;padding:8px;border-right:none;border-bottom:1px solid var(--bd);overflow:visible}\n nav.side a{white-space:nowrap;border-left:none;border-bottom:2px solid transparent;padding:8px 12px;border-radius:6px;background:rgba(255,255,255,.03)}\n nav.side a:hover{padding-left:12px}\n nav.side a.active{border-left:none;border-bottom-color:var(--g);background:rgba(160,155,148,.12)}\n nav.side a .dot{display:none}\n .side-search{width:100%;margin:0 0 8px;order:-1}\n .nav-group{display:none}\n main{padding:16px 14px 130px;max-width:none}\n .savebar{left:12px;right:12px;transform:none;max-width:none}\n .savebar.show{bottom:12px}\n}\n</style>\n<style id="ostAdminStructure2026">\n.noticePulse{position:relative;border-color:rgba(160,155,148,.38)!important;box-shadow:0 0 0 1px rgba(160,155,148,.05) inset,0 10px 35px -24px #000}\n.noticePulse:after{content:"";position:absolute;right:10px;top:10px;width:7px;height:7px;border-radius:50%;background:#e5bd70;box-shadow:0 0 0 0 rgba(229,189,112,.55);animation:adminAttention 1.8s infinite}\n@keyframes adminAttention{0%,65%,100%{box-shadow:0 0 0 0 rgba(229,189,112,0)}35%{box-shadow:0 0 0 7px rgba(229,189,112,.0)}}\n.dashboard{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin:0 0 22px}\n.dash{position:relative;overflow:hidden;border:1px solid rgba(160,155,148,.12);background:linear-gradient(145deg,rgba(255,255,255,.045),rgba(255,255,255,.018));border-radius:16px;padding:16px;box-shadow:0 20px 45px -38px #000}\n.dash b{display:block;font:600 25px/1 Georgia,serif;color:#fff}.dash span{display:block;margin-top:5px;color:#8f8577;font-size:11px}\n.lead-card,.audit-row{border:1px solid rgba(160,155,148,.12);background:linear-gradient(145deg,rgba(255,255,255,.035),rgba(255,255,255,.018));border-radius:15px;padding:15px;margin-bottom:10px;transition:.25s}\n.lead-card.unread{border-color:rgba(160,155,148,.38);box-shadow:0 0 0 1px rgba(160,155,148,.04) inset}\n.lead-top{display:flex;justify-content:space-between;gap:12px;align-items:flex-start}.lead-name{font-weight:700;color:#fff}.lead-date{font-size:11px;color:#756d61}\n.lead-phone{display:inline-flex;margin-top:8px;color:#ecd09c;font-weight:700;text-decoration:none}.lead-msg{margin-top:10px;color:#c7bdaf;font-size:13px;white-space:pre-wrap}.lead-actions{display:flex;gap:7px;margin-top:12px;flex-wrap:wrap}.lead-manage{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-top:12px}.lead-note-edit{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:8px;margin-top:8px}.lead-note-edit input{min-width:0;min-height:36px;border:1px solid rgba(160,155,148,.12);border-radius:9px;background:#111216;color:#e8dfd1;padding:8px 10px}.lead-note-edit input:focus{outline:none;border-color:rgba(160,155,148,.4)}.lead-manage select,.lead-manage input{min-height:38px;border:1px solid rgba(160,155,148,.12);border-radius:9px;background:#111216;color:#e8dfd1;padding:8px 10px}.lead-photo-link{margin-top:10px;font-size:12px}.lead-photo-link a{color:#ecd09c;text-decoration:none}@media(max-width:620px){.lead-manage,.lead-note-edit{grid-template-columns:1fr}}\n.audit-row{display:grid;grid-template-columns:145px 180px 1fr;gap:12px;color:#c7bdaf;font-size:12px}.audit-row b{color:#ecd09c}\n@media(max-width:700px){.dashboard{grid-template-columns:1fr 1fr}.audit-row{grid-template-columns:1fr}.lead-top{display:block}}\n@media(max-width:480px){.dashboard{grid-template-columns:1fr}}\n.side-head{display:flex;align-items:center;gap:8px;padding:7px 8px 12px;color:#8e9baa;font-size:10px;letter-spacing:1.5px}.side-collapse{width:29px;height:29px;border-radius:8px;border:1px solid rgba(255,255,255,.08);background:rgba(255,255,255,.035);color:#9aa8b7;cursor:pointer}.overview-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin:10px 0 20px}.overview-card{border:1px solid rgba(160,155,148,.12);border-radius:16px;padding:18px;background:linear-gradient(145deg,rgba(255,255,255,.045),rgba(255,255,255,.015));box-shadow:0 20px 50px -38px #000;animation:fadeUp .45s cubic-bezier(.16,1,.3,1) both}.overview-card span{display:block;color:#7e8997;font-size:10px;text-transform:uppercase;letter-spacing:1.4px}.overview-card b{display:block;margin-top:8px;color:#f5ecdf;font:600 23px/1 Georgia,serif}.overview-card small{display:block;margin-top:7px;color:#756e64;font-size:11px}.side-collapsed nav.side{width:68px}.side-collapsed nav.side .cap,.side-collapsed nav.side .nav-group,.side-collapsed nav.side .side-head b,.side-collapsed nav.side .side-search input{display:none}.side-collapsed nav.side a{justify-content:center}@media(max-width:820px){.overview-grid{grid-template-columns:1fr 1fr}}\n/* ====== Новая полировка CMS: единая визуальная система, без «кирпичей» ====== */\n.lead-meta-line{margin-top:8px;color:#9fb0bf;font-size:11px;line-height:1.55}.lead-files-admin{display:flex;gap:8px;flex-wrap:wrap;margin-top:9px}.lead-file-link{color:#ecd09c;font-size:11px}.lead-manage select{min-width:0}\n\n/* Functional layout retained; visual tokens are owned by ostrovskyAdminUnified2026. */\n.diag-head{display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;color:#f3eadc}\n.diag-head span{font-size:11px;color:#b7c3bc}\n.diag-row{display:flex;align-items:center;gap:10px;padding:9px 0;border-bottom:1px solid rgba(255,255,255,.055)}\n.diag-row>b{width:22px;height:22px;border-radius:50%;display:grid;place-items:center;font-size:12px}\n.diag-row.ok>b{background:rgba(100,190,130,.12);color:#8ee0a6}\n.diag-row.bad>b{background:rgba(255,190,80,.12);color:#ffd27c}\n.diag-row span{display:grid;gap:2px}.diag-row small{color:#93a49c;font-size:11px}.diag-spin{opacity:.75}\n.saveBtn.pulse{box-shadow:0 0 0 4px rgba(24,24,27,.1),0 10px 35px -18px rgba(24,24,27,.4)}\n@media(max-width:820px){.page-head{padding-bottom:14px}.field,.overview-card,.info,.item,.lead-card,.audit-row{border-radius:12px}}\n@media(prefers-reduced-motion:reduce){.admin-shell .btn{transition:none!important}}\n</style><style id="ostrovskyAdminUnified2026">\n:root{color-scheme:dark;--g:#78b6ad;--gs:#c0ddd5;--gd:#438a83;--bd:rgba(190,221,214,.16);--mut:#aebbb5}\nhtml,body.admin-shell{background:#202825!important;color:#F1F2EC!important;font-family:Manrope,system-ui,sans-serif!important}body.admin-shell{background:linear-gradient(145deg,#242e2a,#1b2421 62%,#202825)!important}\nbody.admin-shell:before{background:radial-gradient(900px 520px at 84% -10%,rgba(85,155,152,.12),transparent 60%),radial-gradient(760px 480px at 0% 40%,rgba(185,166,139,.055),transparent 65%)!important}body.admin-shell:after{opacity:.16!important}\n.admin-shell header{background:rgba(29,39,35,.94)!important;border-color:var(--bd)!important;color:#F1F2EC!important;backdrop-filter:blur(16px)!important}.admin-shell .brand{color:var(--gs)!important}.admin-shell .brand .mark{background:linear-gradient(145deg,#9acbc1,#4e9188)!important;box-shadow:none!important;animation:none!important}\n.admin-shell nav.side{background:#222e29!important;border:1px solid var(--bd)!important;border-radius:12px!important;box-shadow:none!important}.admin-shell nav.side a{color:#b4c0b9!important;border-radius:7px!important}.admin-shell nav.side a.active{background:rgba(24,24,27,.12)!important;color:#e5f1ec!important;border-left-color:var(--g)!important}.admin-shell nav.side a:hover{background:rgba(255,255,255,.045)!important;color:#fff!important}\n.admin-shell .field,.admin-shell .overview-card,.admin-shell .info,.admin-shell .item,.admin-shell .lead-card,.admin-shell .audit-row,.admin-shell .dash,.admin-shell .preview-frame,.admin-shell .diag-row,.admin-shell .card,.admin-shell .box,.admin-shell .panel,.admin-shell .widget,.admin-shell .stat,.admin-shell .tile,.admin-shell .modal-card,.admin-shell .table-wrap,.admin-shell .editor-card,.admin-shell .section-card,.admin-shell .lead-detail,.admin-shell .lead-row{background:#293530!important;color:#F1F2EC!important;border:1px solid var(--bd)!important;border-radius:11px!important;box-shadow:0 10px 28px rgba(0,0,0,.14)!important;backdrop-filter:none!important}\n.admin-shell input,.admin-shell textarea,.admin-shell select,.admin-shell .side-search input,.admin-shell .lead-search,.admin-shell .lead-filter{background:#202b27!important;color:#F1F2EC!important;border:1px solid rgba(190,221,214,.2)!important;border-radius:7px!important;box-shadow:none!important;color-scheme:dark}.admin-shell input::placeholder,.admin-shell textarea::placeholder{color:#93a49c!important}.admin-shell input:focus,.admin-shell textarea:focus,.admin-shell select:focus{outline:none!important;border-color:#78b6ad!important;box-shadow:0 0 0 3px rgba(24,24,27,.12)!important}\n.admin-shell label,.admin-shell .hint,.admin-shell .muted,.admin-shell .eyebrow-admin{color:#b7c3bc!important}.admin-shell .btn,.admin-shell button{border-radius:7px!important;text-transform:none!important;letter-spacing:.01em!important;box-shadow:none!important}.admin-shell .btn-gold,.admin-shell .btn-primary{background:#6eaaa1!important;color:#17221e!important;border:1px solid #6eaaa1!important}.admin-shell .btn-gold:hover,.admin-shell .btn-primary:hover{background:#8ac0b7!important;border-color:#8ac0b7!important}.admin-shell .btn-red{background:rgba(175,63,63,.16)!important;color:#ffb5b5!important;border-color:rgba(230,110,110,.3)!important}\n.admin-shell table{color:#e8eee8!important;border-collapse:collapse!important}.admin-shell th{background:#24312c!important;color:#c5d5cd!important}.admin-shell td{border-color:rgba(190,221,214,.12)!important}.admin-shell a{color:#a7d2c8!important}.admin-shell .status,.admin-shell .live-pill{color:#b9ddd3!important}\n@media(max-width:900px){.admin-shell nav.side{background:#222e29!important}.admin-shell .layout{gap:8px!important}}\n</style>\n\n<style id="adminModern2027">\n:root{\n  --g:#24405C!important;--gs:#24405C!important;--gd:#16293D!important;--bd:#E9E5DD!important;\n  --mut:#6C7278!important;--bg:#F6F5F2!important;--panel:#fff!important;--txt:#15181D!important;\n  --text:#15181D!important;--line:#E9E5DD!important;--r:14px;\n  --am-accent:#24405C;--am-accent-deep:#16293D;--am-line:#E9E5DD;--am-muted:#6C7278;\n  --am-ink:#15181D;--am-canvas:#F6F5F2;--am-paper:#fff;--am-tint:#F0EDE7;\n  --am-sans:\'Manrope\',system-ui,-apple-system,\'Segoe UI\',Roboto,sans-serif;\n}\nhtml,body.admin-shell{background:#F6F5F2!important;color:#15181D!important;\n  font-family:\'Manrope\',system-ui,-apple-system,\'Segoe UI\',Roboto,sans-serif!important;\n  -webkit-font-smoothing:antialiased}\nbody.admin-shell *{text-shadow:none!important}\n.admin-shell header{position:sticky!important;top:0!important;z-index:60!important;\n  background:rgba(255,255,255,.96)!important;color:#15181D!important;border:0!important;\n  border-bottom:1px solid #E9E5DD!important;backdrop-filter:blur(14px)!important;\n  padding:0 clamp(12px,2vw,24px)!important;min-height:62px!important;display:flex!important;\n  align-items:center!important;justify-content:space-between!important;gap:12px!important;flex-wrap:wrap!important;\n  box-shadow:0 1px 0 rgba(20,23,28,.03)!important}\n.admin-shell .brand{color:#15181D!important;font-family:var(--am-sans)!important;font-weight:800!important;\n  font-size:16px!important;letter-spacing:-.02em!important;gap:10px!important;display:flex!important;align-items:center!important}\n.admin-shell .brand .mark{display:none!important}\n.admin-shell .brand span{color:#9AA0A6!important;opacity:1!important;font-size:10px!important;\n  font-weight:700!important;letter-spacing:.14em!important;text-transform:uppercase!important}\n.admin-shell .status{background:#F0EDE7!important;color:#6C7278!important;border:1px solid #E9E5DD!important;\n  border-radius:999px!important;padding:4px 10px!important;font-size:11px!important;font-weight:700!important;\n  letter-spacing:.04em!important;text-transform:none!important}\n.admin-shell .status.ok{background:#EAF3EC!important;color:#2F6B41!important;border-color:#CDE3D3!important}\n.admin-shell .status.bad{background:#FCEDEB!important;color:#A23A30!important;border-color:#F3D3CE!important}\n.admin-shell .actions{gap:8px!important;display:flex!important;align-items:center!important;flex-wrap:wrap!important}\n.admin-shell .btn{background:#fff!important;color:#15181D!important;border:1px solid #D7D2C7!important;\n  border-radius:999px!important;padding:9px 16px!important;min-height:38px!important;font-size:13px!important;\n  font-weight:700!important;font-family:var(--am-sans)!important;letter-spacing:0!important;text-transform:none!important;\n  box-shadow:none!important;display:inline-flex!important;align-items:center!important;justify-content:center!important;\n  gap:7px!important;cursor:pointer!important;transition:background .2s,border-color .2s,color .2s!important}\n.admin-shell .btn:hover{background:#F7F6F3!important;border-color:#15181D!important;transform:none!important}\n.admin-shell .btn-gold{background:#24405C!important;border-color:#24405C!important;color:#fff!important}\n.admin-shell .btn-gold:hover{background:#16293D!important;border-color:#16293D!important;color:#fff!important}\n.admin-shell .btn-red{background:#fff!important;border-color:#F0CFC9!important;color:#A23A30!important}\n.admin-shell .btn-red:hover{background:#FCEDEB!important;border-color:#D8998F!important;color:#8C2F26!important}\n.admin-shell .btn.mini{padding:6px 12px!important;min-height:32px!important;font-size:12px!important}\n.admin-shell .layout{display:grid!important;grid-template-columns:264px minmax(0,1fr)!important;\n  gap:0!important;align-items:start!important;min-height:calc(100dvh - 62px)!important}\n.admin-shell .side{position:sticky!important;top:62px!important;height:calc(100dvh - 62px)!important;\n  overflow:auto!important;background:#fff!important;border:0!important;border-right:1px solid #E9E5DD!important;\n  border-radius:0!important;padding:16px 12px 60px!important;margin:0!important;width:auto!important;\n  max-width:264px!important;display:block!important;box-shadow:none!important;flex-direction:column!important}\n.admin-shell .side *{color:#15181D!important}\n.admin-shell .side a,.admin-shell .side button,.admin-shell .side .navitem{display:flex!important;\n  align-items:center!important;gap:9px!important;width:100%!important;text-align:left!important;\n  padding:9px 12px!important;margin:0 0 2px!important;border:0!important;border-radius:10px!important;\n  background:none!important;color:#3D4045!important;font-family:var(--am-sans)!important;\n  font-size:13.5px!important;font-weight:600!important;letter-spacing:0!important;text-transform:none!important;\n  cursor:pointer!important;white-space:normal!important;line-height:1.35!important;min-height:0!important}\n.admin-shell .side a:hover,.admin-shell .side button:hover{background:#F7F6F3!important;color:#15181D!important}\n.admin-shell .side :is(.active,[aria-current=page],.on){background:#EAF0F5!important;color:#16293D!important;font-weight:800!important}\n.admin-shell .side::-webkit-scrollbar{width:6px}\n.admin-shell .side::-webkit-scrollbar-thumb{background:#E1DDD4!important;border-radius:3px}\n.admin-shell #main{background:transparent!important;padding:clamp(16px,2.2vw,30px) clamp(14px,2.4vw,32px) 120px!important;\n  min-width:0!important;overflow-x:visible!important;color:#15181D!important}\n.admin-shell #main h2,.admin-shell #main h3,.admin-shell #main h4{color:#15181D!important;\n  font-family:var(--am-sans)!important;letter-spacing:-.028em!important;background:none!important}\n.admin-shell #main h2{font-size:clamp(20px,2.2vw,27px)!important;font-weight:800!important;margin:0 0 10px!important}\n.admin-shell #main h3{font-size:16px!important;font-weight:800!important;margin:0 0 8px!important}\n.admin-shell .hint,.admin-shell .sub,.admin-shell small{color:#6C7278!important;font-size:12.5px!important;line-height:1.6!important}\n.admin-shell .page-head{display:flex!important;align-items:flex-start!important;justify-content:space-between!important;\n  gap:16px!important;flex-wrap:wrap!important;margin:0 0 18px!important;padding:0!important;border:0!important}\n.admin-shell .eyebrow-admin{color:#24405C!important;font-size:10px!important;font-weight:800!important;\n  letter-spacing:.16em!important;text-transform:uppercase!important;display:block!important;margin:0 0 6px!important}\n.admin-shell .live-pill{background:#EAF3EC!important;color:#2F6B41!important;border:1px solid #CDE3D3!important;\n  border-radius:999px!important;padding:6px 12px!important;font-size:11.5px!important;font-weight:700!important;\n  display:inline-flex!important;align-items:center!important;gap:7px!important}\n.admin-shell .live-pill i{background:#3E8E56!important;width:6px!important;height:6px!important;border-radius:50%!important;display:block!important}\n.admin-shell .dashboard{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;\n  gap:10px!important;margin:0 0 16px!important}\n.admin-shell .dash{background:#fff!important;border:1px solid #E9E5DD!important;border-radius:16px!important;\n  padding:16px 18px!important;box-shadow:none!important;overflow:visible!important}\n.admin-shell .dash:hover{transform:none!important;box-shadow:none!important;border-color:#D7D2C7!important}\n.admin-shell .dash b{display:block!important;font-family:var(--am-sans)!important;font-size:26px!important;\n  font-weight:800!important;line-height:1!important;letter-spacing:-.03em!important;color:#15181D!important}\n.admin-shell .dash span{display:block!important;margin-top:5px!important;color:#6C7278!important;\n  font-size:11.5px!important;font-weight:600!important}\n.admin-shell .lead-toolbar{display:flex!important;gap:8px!important;flex-wrap:wrap!important;\n  align-items:center!important;margin:0 0 14px!important}\n.admin-shell .lead-search{flex:1 1 240px!important;min-width:0!important;max-width:none!important;\n  min-height:40px!important;padding:9px 14px!important;border-radius:999px!important;\n  border:1px solid #D7D2C7!important;background:#fff!important;color:#15181D!important;\n  font-family:var(--am-sans)!important;font-size:13.5px!important;box-shadow:none!important}\n.admin-shell .lead-search::placeholder{color:#9AA0A6!important}\n.admin-shell .lead-filter{flex:0 0 auto!important;min-height:40px!important;padding:8px 34px 8px 14px!important;\n  border-radius:999px!important;border:1px solid #D7D2C7!important;background:#fff!important;\n  color:#15181D!important;font-family:var(--am-sans)!important;font-size:13.5px!important;font-weight:600!important;\n  appearance:none!important;-webkit-appearance:none!important;\n  background-image:url("data:image/svg+xml;charset=utf-8,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' width=\'12\' height=\'8\'%3E%3Cpath d=\'M1 1.5l5 5 5-5\' fill=\'none\' stroke=\'%236C7278\' stroke-width=\'1.8\' stroke-linecap=\'round\'/%3E%3C/svg%3E")!important;\n  background-repeat:no-repeat!important;background-position:right 13px center!important}\n.admin-shell :is(.lead-search,.lead-filter):focus{outline:none!important;border-color:#24405C!important;\n  box-shadow:0 0 0 3px rgba(36,64,92,.13)!important}\n\n/* ---- карточка заявки ---- */\n.admin-shell .lead-card{background:#fff!important;border:1px solid #E9E5DD!important;border-radius:18px!important;\n  padding:0!important;margin:0 0 12px!important;overflow:hidden!important;box-shadow:none!important;\n  display:block!important;transition:border-color .2s!important}\n.admin-shell .lead-card.unread{border-color:#B9C9D8!important;box-shadow:0 0 0 1px #DEE6EE inset!important}\n.admin-shell .lead-card:hover{transform:none!important;box-shadow:none!important;border-color:#D7D2C7!important}\n.admin-shell .lead-head{display:flex!important;align-items:flex-start!important;justify-content:space-between!important;\n  gap:14px!important;flex-wrap:wrap!important;padding:16px 18px 14px!important;border-bottom:1px solid #F0EDE7!important}\n.admin-shell .lead-ident{min-width:0!important;display:grid!important;gap:3px!important}\n.admin-shell .lead-name{font-family:var(--am-sans)!important;font-size:17px!important;font-weight:800!important;\n  letter-spacing:-.02em!important;color:#15181D!important;line-height:1.25!important}\n.admin-shell .lead-phone{font-family:var(--am-sans)!important;font-size:14px!important;font-weight:700!important;\n  color:#24405C!important;text-decoration:none!important;letter-spacing:.01em!important}\n.admin-shell .lead-phone:hover{text-decoration:underline!important}\n.admin-shell .lead-phone.muted{color:#9AA0A6!important;font-weight:600!important}\n.admin-shell .lead-side{display:flex!important;align-items:center!important;gap:10px!important;flex-wrap:wrap!important}\n.admin-shell .lead-badge{font-size:10.5px!important;font-weight:800!important;letter-spacing:.1em!important;\n  text-transform:uppercase!important;padding:4px 10px!important;border-radius:999px!important}\n.admin-shell .lead-badge.new{background:#EAF0F5!important;color:#16293D!important;border:1px solid #CFDCE7!important}\n.admin-shell .lead-badge.read{background:#F4F4F2!important;color:#8B9096!important;border:1px solid #E9E5DD!important}\n.admin-shell .lead-date{color:#8B9096!important;font-size:12px!important;font-weight:600!important;\n  white-space:nowrap!important;font-variant-numeric:tabular-nums!important}\n.admin-shell .lead-message{padding:14px 18px 0!important}\n.admin-shell .lead-message>span{display:block!important;color:#9AA0A6!important;font-size:10px!important;\n  font-weight:800!important;letter-spacing:.14em!important;text-transform:uppercase!important;margin:0 0 5px!important}\n.admin-shell .lead-message p{margin:0!important;color:#2B3037!important;font-size:13.5px!important;\n  line-height:1.65!important;white-space:pre-wrap!important;word-break:break-word!important}\n.admin-shell .lead-grid{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;\n  gap:1px!important;background:#F0EDE7!important;border-top:1px solid #F0EDE7!important;margin:14px 0 0!important}\n.admin-shell .lead-cell{background:#fff!important;padding:11px 18px!important;min-width:0!important;display:grid!important;gap:3px!important}\n.admin-shell .lead-cell>span{color:#9AA0A6!important;font-size:9.5px!important;font-weight:800!important;\n  letter-spacing:.13em!important;text-transform:uppercase!important;line-height:1.4!important}\n.admin-shell .lead-cell>b{color:#15181D!important;font-size:13px!important;font-weight:700!important;\n  line-height:1.45!important;word-break:break-word!important}\n.admin-shell .lead-cell.ip b{font-family:ui-monospace,SFMono-Regular,Menlo,monospace!important;\n  font-size:12.5px!important;letter-spacing:.02em!important;color:#24405C!important}\n.admin-shell .lead-cell.wide{grid-column:1 / -1!important}\n.admin-shell .lead-cell.wide b{font-size:11.5px!important;font-weight:600!important;color:#6C7278!important;\n  line-height:1.5!important}\n.admin-shell .lead-tech{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;\n  gap:1px!important;background:#F0EDE7!important;border-top:1px solid #F0EDE7!important;margin:1px 0 0!important}\n.admin-shell .lead-files-admin{padding:12px 18px 0!important;display:flex!important;flex-wrap:wrap!important;gap:8px!important}\n.admin-shell .lead-file-link{display:inline-flex!important;align-items:center!important;gap:6px!important;\n  padding:7px 12px!important;border-radius:999px!important;background:#F7F6F3!important;border:1px solid #E9E5DD!important;\n  color:#24405C!important;font-size:12px!important;font-weight:700!important;text-decoration:none!important}\n.admin-shell .lead-file-link:hover{border-color:#24405C!important}\n.admin-shell .lead-foot{display:flex!important;align-items:center!important;justify-content:space-between!important;\n  gap:10px!important;flex-wrap:wrap!important;padding:14px 18px!important;border-top:1px solid #F0EDE7!important;\n  background:#FDFCFA!important}\n.admin-shell .lead-done{color:#6C7278!important;font-size:12.5px!important;font-weight:700!important;\n  display:inline-flex!important;align-items:center!important;gap:6px!important}\n.admin-shell .lead-done::before{content:\'✓\';color:#3E8E56!important;font-weight:800!important}\n.admin-shell :is(.empty-leads,.info){background:#fff!important;border:1px solid #E9E5DD!important;\n  border-radius:16px!important;padding:24px!important;text-align:center!important;color:#6C7278!important}\n.admin-shell :is(.empty-leads,.info) strong{display:block!important;color:#15181D!important;\n  font-size:14.5px!important;font-weight:800!important;margin-bottom:4px!important}\n.admin-shell :is(.empty-leads,.info) span{font-size:13px!important;line-height:1.6!important;color:#6C7278!important}\n\n/* ---- прочие панели админки ---- */\n.admin-shell :is(.field,.item,.box,.group,.card,.panel,.widget,.stat,.tile,.table-wrap,\n  .editor-card,.section-card,.preview-frame,.diag-row){background:#fff!important;border:1px solid #E9E5DD!important;\n  border-radius:16px!important;box-shadow:none!important;color:#15181D!important}\n.admin-shell .field{padding:14px 16px!important;margin:0 0 12px!important;display:grid!important;gap:7px!important}\n.admin-shell .field>label{color:#6C7278!important;font-family:var(--am-sans)!important;font-size:11px!important;\n  font-weight:800!important;letter-spacing:.1em!important;text-transform:uppercase!important;margin:0!important;\n  display:flex!important;align-items:center!important;gap:6px!important}\n.admin-shell .item{padding:14px 16px!important;margin:0 0 10px!important}\n.admin-shell .item:hover{transform:none!important;box-shadow:none!important;border-color:#D7D2C7!important}\n.admin-shell table{width:100%!important;border-collapse:separate!important;border-spacing:0!important;\n  background:#fff!important;border:1px solid #E9E5DD!important;border-radius:14px!important;overflow:hidden!important;\n  font-size:13px!important;color:#15181D!important}\n.admin-shell th{background:#F7F6F3!important;color:#6C7278!important;font-size:10px!important;\n  font-weight:800!important;letter-spacing:.12em!important;text-transform:uppercase!important;\n  padding:10px 14px!important;text-align:left!important;border-bottom:1px solid #E9E5DD!important;white-space:nowrap!important}\n.admin-shell td{padding:10px 14px!important;border-bottom:1px solid #F3F0EA!important;color:#2B3037!important;\n  vertical-align:top!important;background:#fff!important}\n.admin-shell tr:last-child td{border-bottom:0!important}\n.admin-shell :is(input,textarea,select){border:1px solid #D7D2C7!important;border-radius:10px!important;\n  background:#fff!important;color:#15181D!important;font-family:var(--am-sans)!important;\n  font-size:13.5px!important;min-height:38px!important;padding:9px 12px!important;box-shadow:none!important}\n.admin-shell :is(input,textarea,select):focus{outline:none!important;border-color:#24405C!important;\n  box-shadow:0 0 0 3px rgba(36,64,92,.13)!important}\n.admin-shell .toast{background:#15181D!important;color:#fff!important;border:0!important;border-radius:999px!important;\n  padding:11px 20px!important;font-size:13px!important;font-weight:600!important;box-shadow:0 18px 40px -20px rgba(0,0,0,.6)!important}\n.admin-shell .toast.err{background:#A23A30!important}\n.admin-shell .savebar{background:rgba(255,255,255,.97)!important;border:1px solid #E9E5DD!important;\n  border-radius:999px!important;box-shadow:0 20px 50px -22px rgba(20,23,28,.5)!important;\n  padding:10px 14px!important;gap:8px!important;display:flex!important;align-items:center!important}\n.admin-shell .savebar .bt{color:#6C7278!important;font-size:12.5px!important;font-weight:700!important}\n.admin-shell .modal{background:rgba(16,19,24,.55)!important;backdrop-filter:blur(6px)!important}\n.admin-shell .modal-card{background:#fff!important;border:1px solid #E9E5DD!important;border-radius:20px!important;\n  color:#15181D!important;box-shadow:0 40px 90px -40px rgba(0,0,0,.55)!important}\n.admin-shell .modal-head{border-bottom:1px solid #E9E5DD!important;color:#15181D!important;padding:14px 18px!important}\n.admin-shell .skel{background:#EDEAE3!important;border-radius:10px!important}\n\n@media(max-width:1100px){\n  .admin-shell .layout{grid-template-columns:minmax(0,1fr)!important}\n  .admin-shell .side{position:static!important;height:auto!important;max-width:none!important;\n    border-right:0!important;border-bottom:1px solid #E9E5DD!important;display:flex!important;\n    flex-wrap:nowrap!important;gap:6px!important;overflow-x:auto!important;padding:10px 12px!important;top:auto!important}\n  .admin-shell .side a,.admin-shell .side button,.admin-shell .side .navitem{width:auto!important;\n    white-space:nowrap!important;font-size:12.5px!important;padding:8px 12px!important;margin:0!important;flex:0 0 auto!important}\n  .admin-shell .lead-grid,.admin-shell .lead-tech{grid-template-columns:repeat(2,minmax(0,1fr))!important}\n}\n@media(max-width:720px){\n  .admin-shell header{padding:10px 12px!important;gap:8px!important}\n  .admin-shell .brand{font-size:14px!important}\n  .admin-shell .brand span{display:none!important}\n  .admin-shell .actions{gap:6px!important}\n  .admin-shell .btn{padding:8px 12px!important;font-size:12px!important;min-height:34px!important}\n  .admin-shell #main{padding:14px 12px 110px!important}\n  .admin-shell .dashboard{grid-template-columns:1fr 1fr!important;gap:8px!important}\n  .admin-shell .dash{padding:13px 14px!important;border-radius:14px!important}\n  .admin-shell .dash b{font-size:22px!important}\n  .admin-shell .lead-grid,.admin-shell .lead-tech{grid-template-columns:minmax(0,1fr)!important}\n  .admin-shell .lead-head{padding:14px 14px 12px!important}\n  .admin-shell .lead-grid .lead-cell,.admin-shell .lead-tech .lead-cell{padding:10px 14px!important}\n  .admin-shell .lead-message,.admin-shell .lead-files-admin{padding-left:14px!important;padding-right:14px!important}\n  .admin-shell .lead-foot{padding:12px 14px!important;flex-direction:column-reverse!important;align-items:stretch!important}\n  .admin-shell .lead-foot .btn{width:100%!important}\n  .admin-shell .lead-search{flex:1 1 100%!important}\n  .admin-shell .lead-filter{flex:1 1 100%!important}\n  .admin-shell .savebar{left:10px!important;right:10px!important;bottom:10px!important;border-radius:16px!important;\n    justify-content:stretch!important;flex-wrap:wrap!important}\n}\n</style>\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap" rel="stylesheet"></head><body class="admin-shell">\n<header>\n<div class="brand"><span class="mark"></span>Кухни Островский<span>CMS</span><span class="status" id="status">Загрузка…</span><span class="status" id="revInfo" style="background:rgba(255,255,255,.05);color:#a2988a;border:1px solid rgba(255,255,255,.08)">rev —</span></div>\n<div class="actions">\n<a class="btn" href="/" target="_blank" rel="noopener">Открыть сайт</a>\n<button class="btn" id="reloadBtn" title="Вернуть данные из базы (отменить изменения)">↻ Отменить</button>\n<button class="btn btn-gold" id="saveBtn" title="Ctrl+S — сохранить на сайт">Сохранить</button>\n<a class="btn btn-red" href="/admin/logout">Выйти</a>\n</div>\n</header>\n<div class="layout"><nav class="side" id="side"></nav><main id="main"><div class="skel w40 big"></div><div class="skel w70"></div><div class="skel"></div><div class="skel w40"></div></main></div>\n<div class="savebar" id="savebar"><span class="bt">Есть несохранённые изменения</span><button class="btn btn-gold" id="barSave">Сохранить</button><button class="btn" id="barUndo">Отменить</button></div>\n<div class="toast" id="toast"></div>\n<div class="modal" id="modal"><div class="modal-card"><div class="modal-head"><strong>Медиатека (Supabase Storage)</strong><button class="btn mini" id="mClose">Закрыть</button></div><div class="media-grid" id="mediaGrid"></div></div></div>\n<input type="file" id="importFile" accept="application/json,.json" hidden>\n<script>\ndocument.addEventListener(\'input\',function(e){\n  if(e.target&&e.target.id===\'search\'){\n    SEARCH=e.target.value;\n    var pos=e.target.selectionStart;\n    render();\n    var n=q(\'#search\');if(n){n.focus();try{n.setSelectionRange(pos,pos)}catch(x){}}\n  }\n});\ndocument.addEventListener(\'keydown\',function(e){\n  if(e.key===\'/\'&&!/input|textarea|select/i.test((e.target.tagName||\'\'))){var n=q(\'#search\');if(n){e.preventDefault();n.focus()}}\n});\ndocument.addEventListener(\'click\',function(e){\n  var b=e.target.closest&&e.target.closest(\'#barSave,#barUndo\');\n  if(b){ if(b.id===\'barSave\')save(); else {var r=q(\'#reloadBtn\');if(r)r.click();} }\n});\nvar SCHEMA=__SCHEMA__, DATA=__FALLBACK_DATA__, ORIG=JSON.parse(JSON.stringify(__FALLBACK_DATA__)), TAB=(__SCHEMA__[0]||{}).id, dirty=false, mediaTarget=null, REV=(DATA._meta&&DATA._meta.rev)||0, SERVER_AT=(DATA._meta&&DATA._meta.at)||\'\', SEARCH=\'\';\n\nfunction q(s){return document.querySelector(s)}\nfunction qa(s){return Array.prototype.slice.call(document.querySelectorAll(s))}\nfunction esc(s){return String(s==null?\'\':s).replace(/&/g,\'&amp;\').replace(/</g,\'&lt;\').replace(/>/g,\'&gt;\').replace(/"/g,\'&quot;\')}\nfunction getPath(o,p){if(!p)return o;return p.split(\'.\').reduce(function(a,k){if(a==null)return undefined;if(Array.isArray(a))return a[parseInt(k,10)];return a[k]},o)}\nfunction setPath(o,p,v){var a=p.split(\'.\'),c=o;for(var i=0;i<a.length-1;i++){var k=a[i],n=a[i+1];if(c[k]==null)c[k]=/^\\d+$/.test(n)?[]:{};c=c[k]}c[a[a.length-1]]=v}\nfunction toast(m,bad){var t=q(\'#toast\');t.textContent=m;t.classList.toggle(\'err\',!!bad);t.classList.add(\'show\');clearTimeout(t._h);t._h=setTimeout(function(){t.classList.remove(\'show\')},3000)}\nfunction setStatus(txt,cls){var el=q(\'#status\');el.className=\'status \'+(cls||\'ok\');el.textContent=txt}\nfunction setDirty(v){dirty=v;document.title=(v?\'* \':\'\')+\'Админка — Кухни Островский\';var sb=q(\'#saveBtn\');if(sb)sb.classList.toggle(\'pulse\',v);updateBar();var act=q(\'nav.side a.active\');if(act)act.classList.toggle(\'changed\',tabChanged(SCHEMA.filter(function(t){return t.id===TAB})[0]||{}))}\nfunction api(url,requestOptions){\n  var requestConfig={credentials:\'same-origin\',cache:\'no-store\'};\n  if(requestOptions&&typeof requestOptions===\'object\'){Object.keys(requestOptions).forEach(function(k){requestConfig[k]=requestOptions[k]})}\n  var controller=typeof AbortController!==\'undefined\'?new AbortController():null;\n  var requestTimer=controller?setTimeout(function(){try{controller.abort()}catch(e){}},10000):null;\n  if(controller)requestConfig.signal=controller.signal;\n  return fetch(url,requestConfig).then(function(r){\n    if(requestTimer)clearTimeout(requestTimer);\n    if(r.status===401){location.href=\'/admin/login\';throw new Error(\'Нужно войти\')}\n    return r.text().then(function(raw){var j={};try{j=JSON.parse(raw||\'{}\')}catch(e){throw new Error(\'Сервер вернул некорректный ответ (\'+r.status+\')\')};if(!r.ok)throw new Error(j.error||j.message||(\'HTTP \'+r.status));return j});\n  }).catch(function(e){if(requestTimer)clearTimeout(requestTimer);if(e&&e.name===\'AbortError\')throw new Error(\'Сервер админки не ответил за 10 секунд\');throw e});\n}\n// Журнал клиентских ошибок: не перехватывает пароли/поля формы, передаёт только текст ошибки и URL страницы.\n(function(){var last=\'\';function report(kind,msg,src,line){var item={kind:String(kind||\'error\').slice(0,40),message:String(msg||\'\').slice(0,700),source:String(src||location.pathname).slice(0,300),line:Number(line)||0,at:new Date().toISOString()};var sig=item.kind+\'|\'+item.message+\'|\'+item.source+\'|\'+item.line;if(sig===last)return;last=sig;try{fetch(\'/admin/api/error-log\',{method:\'POST\',credentials:\'same-origin\',headers:{\'Content-Type\':\'application/json\'},body:JSON.stringify(item),keepalive:true}).catch(function(){})}catch(e){}}if(location.pathname.indexOf(\'/admin\')===0){window.addEventListener(\'error\',function(e){report(\'javascript\',e.message,e.filename,e.lineno)});window.addEventListener(\'unhandledrejection\',function(e){var r=e.reason;report(\'promise\',r&&r.message?r.message:String(r||\'Unhandled rejection\'),location.pathname,0)})}})();\nfunction normColor(v){v=String(v||\'\').trim();return /^#[0-9a-f]{6}$/i.test(v)?v:\'#000000\'}\n\nfunction stagger(html){\n  var n=0;\n  return html.replace(/class="field"/g,function(){return \'style="--d:\'+((n++)*0.018).toFixed(3)+\'s" class="field"\'})\n             .replace(/class="item"/g,function(){return \'style="--d:\'+((n++)*0.02).toFixed(3)+\'s" class="item"\'});\n}\nfunction pathDiff(p){\n  if(!ORIG)return false;\n  var a=getPath(ORIG,p),b=getPath(DATA,p);\n  return JSON.stringify(a===undefined?null:a)!==JSON.stringify(b===undefined?null:b);\n}\nfunction tabChanged(t){\n  if(!ORIG)return false;\n  var hit=false;\n  (t.fields||[]).forEach(function(f){if(!hit&&f.path&&f.type!==\'info\'&&f.type!==\'buttons\'&&pathDiff(f.path))hit=true});\n  (t.lists||[]).forEach(function(l){if(!hit&&pathDiff(l.path))hit=true});\n  return hit;\n}\nfunction searchHTML(){\n  var needle=SEARCH.trim().toLowerCase(),hits=[],MAX=90;\n  SCHEMA.forEach(function(t){\n    (t.fields||[]).forEach(function(f){\n      if(hits.length>=MAX||f.type===\'info\'||f.type===\'buttons\')return;\n      if(((f.label||\'\')+\' \'+(f.path||\'\')+\' \'+(t.title||\'\')).toLowerCase().indexOf(needle)>=0)hits.push({f:f,base:\'\',where:t.title});\n    });\n    (t.lists||[]).forEach(function(l){\n      var arr=getPath(DATA,l.path);\n      if(!Array.isArray(arr))return;\n      (l.fields||[]).forEach(function(f){\n        if(hits.length>=MAX)return;\n        if(((f.label||\'\')+\' \'+(l.label||\'\')+\' \'+(t.title||\'\')).toLowerCase().indexOf(needle)<0)return;\n        arr.forEach(function(it,i){ if(hits.length<MAX)hits.push({f:f,base:l.path+\'.\'+i,where:t.title+\' · \'+(i+1)+\' · \'+(it.title||it.name||\'\')}); });\n      });\n    });\n  });\n  var h=\'<h2>Поиск: \'+esc(SEARCH)+\'</h2><p class="hint">Найдено полей: \'+hits.length+(hits.length>=MAX?\' (показаны первые \'+MAX+\', уточните запрос)\':\'\')+\' · <a href="#" id="clearSearch" style="color:#e8e3da">сбросить поиск</a></p>\';\n  hits.forEach(function(x){\n    var f={};for(var k in x.f)f[k]=x.f[k];\n    f.label=\'<span class="srctab">\'+esc(x.where)+\'</span> \'+esc(f.label||f.path||\'\');\n    h+=fieldHTML(f,x.base,true);\n  });\n  return h;\n}\nvar LEADS_CACHE=[];\nfunction renderLeads(){\n  q(\'#main\').innerHTML=\'<div class="page-head"><div><span class="eyebrow-admin">ВХОДЯЩИЕ · CRM</span><h2>Заявки</h2><p class="hint">Каждая заявка целиком: контакты, параметры проекта, IP для сверки города и действия.</p></div><div class="live-pill"><i></i> Форма онлайн</div></div>\'\n   +\'<div class="dashboard">\'\n   +\'<div class="dash"><b id="leadTotal">0</b><span>всего заявок</span></div>\'\n   +\'<div class="dash"><b id="leadUnread">0</b><span>не прочитано</span></div>\'\n   +\'<div class="dash"><b id="leadToday">0</b><span>за сегодня</span></div>\'\n   +\'</div>\'\n   +\'<div class="lead-toolbar">\'\n   +\'<input id="leadSearch" class="lead-search" placeholder="Поиск: имя, телефон, город, текст заявки…">\'\n   +\'<select id="leadFilter" class="lead-filter"><option value="all">Все заявки</option><option value="new">Только новые</option><option value="read">Прочитанные</option></select>\'\n   +\'<button class="btn btn-gold" id="refreshLeads">Обновить</button>\'\n   +\'<button class="btn" id="exportLeads">Экспорт CSV</button>\'\n   +\'<button class="btn" id="readAllLeads">Отметить все прочитанными</button>\'\n   +\'</div>\'\n   +\'<div id="leadsOut"><div class="empty-leads info"><strong>Загружаем список…</strong><span>Если заявок нет — появится надпись об этом.</span></div></div>\';\n  q(\'#refreshLeads\').onclick=loadLeads;\n  q(\'#readAllLeads\').onclick=function(){api(\'/admin/api/leads/read\',{method:\'POST\',headers:{\'Content-Type\':\'application/json\'},body:\'{}\'}).then(function(){toast(\'Все заявки отмечены прочитанными\');loadLeads()})};\n  q(\'#exportLeads\').onclick=function(){location.href=\'/admin/api/leads/export\'};\n  q(\'#leadSearch\').oninput=renderLeadList;\n  q(\'#leadFilter\').onchange=renderLeadList;\n  loadLeads();\n}\nvar LEAD_LABELS=[[\'Город\',\'city\'],[\'Тип мебели\',\'furniture_type\'],[\'Стиль\',\'style\'],[\'Цвет\',\'color\'],[\'Форма\',\'shape\'],[\'Секций\',\'sections_count\'],[\'Техника\',\'appliances\'],[\'Фасад\',\'facade\'],[\'Столешница\',\'countertop\'],[\'Ручки\',\'handle\'],[\'Дополнительно\',\'additional\'],[\'Способ связи\',\'contact_method\']];\nfunction leadEmpty(v){return v===null||v===undefined||String(v).trim()===\'\'}\nfunction leadValue(it,key){var v=it[key];if(Array.isArray(v))return v.join(\', \');return String(v==null?\'\':v).trim()}\nfunction renderLeadFacts(it){\n  var out=\'\';\n  LEAD_LABELS.forEach(function(pair){\n    var v=leadValue(it,pair[1]);\n    if(!v)return;\n    out+=\'<div class="lead-cell"><span>\'+esc(pair[0])+\'</span><b>\'+esc(v)+\'</b></div>\';\n  });\n  return out;\n}\nfunction renderLeadList(){\n  var out=q(\'#leadsOut\');if(!out)return;\n  var needle=String((q(\'#leadSearch\')||{}).value||\'\').toLowerCase().trim();\n  var filter=(q(\'#leadFilter\')||{}).value||\'all\';\n  var items=LEADS_CACHE.filter(function(it){\n    if(filter===\'new\'&&it.read)return false;\n    if(filter===\'read\'&&!it.read)return false;\n    if(!needle)return true;\n    var hay=[it.name,it.phone,it.message,it.city,it.furniture_type,it.style,it.color,it.shape,it.additional,it.ip,it.page].join(\' \').toLowerCase();\n    return hay.indexOf(needle)>=0;\n  });\n  if(!items.length){\n    out.innerHTML=\'<div class="info empty-leads"><strong>\'+(LEADS_CACHE.length?\'Ничего не найдено\':\'Пока заявок нет\')+\'</strong><span>\'+(LEADS_CACHE.length?\'Измените поиск или фильтр.\':\'Когда посетитель заполнит форму, заявка появится здесь.\')+\'</span></div>\';\n    return;\n  }\n  out.innerHTML=items.map(function(it){\n    var name=esc(it.name||\'Без имени\'),phone=esc(it.phone||\'\'),digits=String(it.phone||\'\').replace(/[^0-9+]/g,\'\');\n    var dt=esc(String(it.at||\'\').replace(\'T\',\' \'));\n    var facts=renderLeadFacts(it);\n    var msg=String(it.message||\'\').trim();\n    var files=(it.attachments||[]).map(function(u,i){return \'<a class="lead-file-link" href="\'+esc(u)+\'" target="_blank" rel="noopener">Вложение \'+(i+1)+\' ↗</a>\'}).join(\'\');\n    var ip=String(it.ip||\'\').trim();\n    var ua=String(it.ua||\'\').trim();\n    var consent=it.personal_data_consent?\'Да\':\'Нет\';\n    return \'<article class="lead-card\'+(it.read?\'\':\' unread\')+\'" data-lead="\'+esc(it.id)+\'">\'\n      +\'<header class="lead-head"><div class="lead-ident"><div class="lead-name">\'+name+\'</div>\'\n        +(phone?\'<a class="lead-phone" href="tel:\'+esc(digits)+\'">\'+phone+\'</a>\':\'<span class="lead-phone muted">телефон не указан</span>\')\n      +\'</div><div class="lead-side">\'+(it.read?\'<span class="lead-badge read">прочитано</span>\':\'<span class="lead-badge new">новая</span>\')\n      +\'<time class="lead-date">\'+dt+\'</time></div></header>\'\n      +(msg?\'<div class="lead-message"><span>Сообщение клиента</span><p>\'+esc(msg)+\'</p></div>\':\'\')\n      +(facts?\'<div class="lead-grid">\'+facts+\'</div>\':\'\')\n      +\'<div class="lead-tech">\'\n        +\'<div class="lead-cell ip"><span>IP-адрес</span><b>\'+(ip?esc(ip):\'нет данных\')+\'</b></div>\'\n        +\'<div class="lead-cell"><span>Страница заявки</span><b>\'+(it.page?esc(it.page):\'—\')+\'</b></div>\'\n        +\'<div class="lead-cell"><span>Согласие на обработку ПД</span><b>\'+consent+\'</b></div>\'\n        +(ua?\'<div class="lead-cell wide"><span>Браузер</span><b>\'+esc(ua)+\'</b></div>\':\'\')\n      +\'</div>\'\n      +(files?\'<div class="lead-files-admin">\'+files+\'</div>\':\'\')\n      +\'<footer class="lead-foot">\'\n        +(it.read?\'<span class="lead-done">Заявка прочитана</span>\':\'<button class="btn lead-mark" data-lead-read="\'+esc(it.id)+\'">Пометить прочитанным</button>\')\n        +\'<button class="btn btn-red lead-del" data-delete-lead="\'+esc(it.id)+\'">Удалить заявку</button>\'\n      +\'</footer></article>\';\n  }).join(\'\');\n  qa(\'[data-lead-read]\').forEach(function(b){\n    b.onclick=function(){\n      b.disabled=true;b.textContent=\'Сохраняем…\';\n      api(\'/admin/api/leads/read\',{method:\'POST\',headers:{\'Content-Type\':\'application/json\'},body:JSON.stringify({id:b.dataset.leadRead})})\n        .then(function(){loadLeads()})\n        .catch(function(e){toast(\'Не удалось отметить: \'+e.message,true);b.disabled=false;b.textContent=\'Пометить прочитанным\'});\n    }\n  });\n  qa(\'[data-delete-lead]\').forEach(function(b){\n    b.onclick=function(){\n      var id=b.dataset.deleteLead;\n      if(!id||!confirm(\'Удалить эту заявку навсегда?\'))return;\n      b.disabled=true;b.textContent=\'Удаляем…\';\n      api(\'/admin/api/leads/delete\',{method:\'POST\',headers:{\'Content-Type\':\'application/json\'},body:JSON.stringify({id:id})})\n        .then(function(){LEADS_CACHE=LEADS_CACHE.filter(function(x){return String(x.id)!==String(id)});toast(\'Заявка удалена\');loadLeads()})\n        .catch(function(e){toast(\'Не удалось удалить: \'+e.message,true);b.disabled=false;b.textContent=\'Удалить заявку\'});\n    }\n  });\n}\n\nfunction loadLeads(){\n  api(\'/admin/api/leads\').then(function(j){window.LEAD_RESPONSIBLES=Array.isArray(j.responsibles)?j.responsibles:[];LEADS_CACHE=Array.isArray(j.items)?j.items:[];var today=new Date().toISOString().slice(0,10);var total=q(\'#leadTotal\'),un=q(\'#leadUnread\'),td=q(\'#leadToday\');if(total)total.textContent=LEADS_CACHE.length;if(un)un.textContent=j.unread||0;if(td)td.textContent=LEADS_CACHE.filter(function(x){return String(x.at||\'\').slice(0,10)===today}).length;var badge=q(\'#leadBadge\');if(badge){badge.textContent=j.unread||0;badge.style.display=(j.unread||0)?\'inline-flex\':\'none\'}renderLeadList();}).catch(function(e){var out=q(\'#leadsOut\');if(out)out.innerHTML=\'<div class="info status bad">Не удалось загрузить заявки: \'+esc(e.message)+\'</div>\'});\n}\nfunction renderAudit(){\n  q(\'#main\').innerHTML=\'<h2>Журнал действий</h2><p class="hint">Кто и когда сохранял изменения в админке. Последние 300 записей.</p><div class="actions" style="margin-bottom:16px"><button class="btn btn-gold" id="refreshAudit">Обновить журнал</button></div><div id="auditOut"><div class="skel big"></div></div>\';\n  q(\'#refreshAudit\').onclick=loadAudit;loadAudit();\n}\nfunction loadAudit(){\n  api(\'/admin/api/audit\').then(function(j){\n    var out=q(\'#auditOut\'),items=Array.isArray(j.items)?j.items:[];\n    if(!items.length){out.innerHTML=\'<div class="info">Журнал пока пуст. Первая запись появится после сохранения.</div>\';return}\n    out.innerHTML=items.map(function(x){return \'<div class="audit-row"><b>\'+esc(x.at||\'\')+\'</b><span>\'+esc(x.action||\'\')+\'</span><span>\'+esc(x.who||\'администратор\')+(x.details?\' · \'+esc(x.details):\'\')+\'</span></div>\'}).join(\'\');\n  }).catch(function(e){q(\'#auditOut\').innerHTML=\'<div class="info">\'+esc(e.message)+\'</div>\'});\n}\nfunction refreshLeadBadge(){\n  api(\'/admin/api/leads\').then(function(j){var b=q(\'#leadBadge\');if(!b)return;b.textContent=j.unread||0;b.style.display=(j.unread||0)?\'inline-flex\':\'none\'}).catch(function(){});\n}\n\nfunction renderOverview(){q(\'#main\').innerHTML=\'<div class="page-head"><div><span class="eyebrow-admin">ЦЕНТР УПРАВЛЕНИЯ</span><h2>Обзор</h2><p class="hint">Сайт, заявки, версия, сохранение и GitHub.</p></div><div class="live-pill"><i></i> Система</div></div><div class="overview-grid"><article class="overview-card"><span>Сайт</span><b id="ovSite">…</b><small>сервер / база</small></article><article class="overview-card"><span>Заявки</span><b id="ovLeads">…</b><small>новые / всего</small></article><article class="overview-card"><span>Версия</span><b>rev \'+REV+\'</b><small>последняя публикация</small></article><article class="overview-card"><span>Сохранение</span><b>\'+(dirty?\'ВНИМАНИЕ\':\'ГОТОВО\')+\'</b><small>\'+(dirty?\'есть изменения\':\'всё сохранено\')+\'</small></article><article class="overview-card"><span>GitHub</span><b id="ovGit">…</b><small>mebel.py</small></article><article class="overview-card"><span>Анимации</span><b>\'+(((DATA.animations||{}).safe_mode)?\'SAFE\':\'FULL\')+\'</b><small>режим плавности</small></article></div><div class="actions"><button class="btn btn-gold" id="ovOpen">Открыть сайт</button><button class="btn" id="ovPreview">Предпросмотр</button><button class="btn" id="ovCheck">Проверить</button><button class="btn" id="ovDiag">Диагностика</button><button class="btn" id="ovLead">Заявки</button></div><div id="ovOut" class="info">Проверяем…</div>\';q(\'#ovOpen\').onclick=function(){window.open(\'/\',\'_blank\')};q(\'#ovPreview\').onclick=function(){window.open(\'/?preview=1\',\'_blank\')};q(\'#ovCheck\').onclick=function(){showStatus()};q(\'#ovDiag\').onclick=function(){TAB=\'diagnostics\';render()};q(\'#ovLead\').onclick=function(){TAB=\'leads\';render()};api(\'/admin/api/status\').then(function(j){q(\'#ovSite\').textContent=j.db_read?\'Онлайн\':\'Ошибка\';q(\'#ovGit\').textContent=j.github&&j.github.configured?(j.github.last_ok===false?\'Ошибка\':\'Подключён\'):\'Не настроен\';q(\'#ovOut\').innerHTML=\'<b>Готово.</b> Supabase: \'+(j.db_read?\'OK\':\'ошибка\')+\' · Storage: \'+(j.storage?\'OK\':(\'ошибка — \'+(j.storage_reason||\'причина не получена\')))+\' · GitHub: \'+(j.github&&j.github.configured?\'подключён\':\'не настроен\')}).catch(function(e){q(\'#ovOut\').textContent=e.message});api(\'/admin/api/leads\').then(function(j){q(\'#ovLeads\').textContent=(j.unread||0)+\' / \'+((j.items||[]).length)}).catch(function(){})}\nfunction renderEmployees(){q(\'#main\').innerHTML=\'<h2>Сотрудники и роли</h2><p class="hint">Только руководитель создаёт логины, пароли и права.</p><button class="btn btn-gold" id="leader2fa">Настроить 2FA руководителя</button><div class="item"><div class="field"><label>Логин</label><input id="eLogin"></div><div class="field"><label>Имя</label><input id="eName"></div><div class="field"><label>Роль</label><select id="eRole"><option value="manager">Менеджер</option><option value="designer">Дизайнер</option></select></div><div class="field"><label>Пароль</label><input id="ePass" type="password"></div><button class="btn btn-gold" id="eCreate">Создать сотрудника</button></div><div id="eList"></div>\';api(\'/admin/api/employees\').then(function(j){q(\'#eList\').innerHTML=(j.items||[]).map(function(e){return \'<div class="item"><b>\'+esc(e.name||e.login)+\'</b> · \'+esc(e.role_title||e.role)+\' · \'+(e.disabled?\'отключён\':\'активен\')+\'<div class="hint">Логин: \'+esc(e.login)+\' · 2FA: \'+(e.twofa_enabled?\'включён\':\'выключен\')+\'</div><button class="btn mini" data-e2fa="\'+esc(e.id)+\'">Выдать 2FA</button><button class="btn mini btn-red" data-ed="\'+esc(e.id)+\'">\'+(e.disabled?\'Включить\':\'Отключить\')+\'</button></div>\'}).join(\'\');qa(\'[data-e2fa]\').forEach(function(b){b.onclick=function(){api(\'/admin/api/employees\',{method:\'POST\',headers:{\'Content-Type\':\'application/json\'},body:JSON.stringify({action:\'setup_2fa\',id:b.dataset.e2fa})}).then(function(x){alert(\'Секрет 2FA: \'+x.secret)})}});qa(\'[data-ed]\').forEach(function(b){b.onclick=function(){api(\'/admin/api/employees\',{method:\'POST\',headers:{\'Content-Type\':\'application/json\'},body:JSON.stringify({action:\'update\',id:b.dataset.ed,disabled:b.textContent.indexOf(\'Отключить\')>=0})}).then(renderEmployees)}});});q(\'#leader2fa\').onclick=function(){api(\'/admin/api/2fa\').then(function(x){var code=prompt(\'Секрет 2FA руководителя: \'+x.secret+\'\\nВведите код из приложения, чтобы включить 2FA:\');if(code)api(\'/admin/api/2fa\',{method:\'POST\',headers:{\'Content-Type\':\'application/json\'},body:JSON.stringify({action:\'toggle\',enabled:true,code:code})}).then(function(){toast(\'2FA включён\')})})};q(\'#eCreate\').onclick=function(){api(\'/admin/api/employees\',{method:\'POST\',headers:{\'Content-Type\':\'application/json\'},body:JSON.stringify({action:\'create\',login:q(\'#eLogin\').value,name:q(\'#eName\').value,role:q(\'#eRole\').value,password:q(\'#ePass\').value,permissions:[\'content_edit\',\'leads_manage\']})}).then(function(x){if(x.ok){toast(\'Сотрудник создан\');renderEmployees()}else toast(x.error||\'Ошибка\',true)})}}\nfunction renderPeople(){q(\'#main\').innerHTML=\'<div class="page-head"><div><span class="eyebrow-admin">АНАЛИТИКА ПОСЕЩЕНИЙ</span><h2>Люди</h2><p class="hint">Анонимные браузерные посетители и просмотренные страницы. Сайт не устанавливает личность человека и не собирает IP-адреса; один человек с разных браузеров/устройств может отображаться отдельно.</p></div><button class="btn btn-gold" id="peopleRefresh">Обновить</button></div><div class="overview-grid"><article class="overview-card"><span>Уникальные браузеры</span><b id="peopleUnique">…</b></article><article class="overview-card"><span>Просмотры страниц</span><b id="peopleViews">…</b></article><article class="overview-card"><span>За последние 24 часа</span><b id="peopleRecent">…</b></article></div><div id="peopleOut" class="info">Загружаем историю посещений…</div>\';function load(){api(\'/admin/api/people\').then(function(j){q(\'#peopleUnique\').textContent=j.unique||0;q(\'#peopleViews\').textContent=j.views||0;q(\'#peopleRecent\').textContent=j.recent||0;var a=j.items||[];q(\'#peopleOut\').innerHTML=a.length?a.map(function(v){return \'<article class="item"><div class="item-head"><strong>Посетитель \'+esc(v.visitor||\'—\')+\'</strong><span class="status">\'+esc(v.last_seen||\'\')+\'</span></div><div class="hint">Последняя страница: <b>\'+esc(v.path||\'/\')+\'</b> · Просмотров: \'+esc(v.views||1)+\'</div><div class="hint">Первое посещение: \'+esc(v.first_seen||\'—\')+\' · Источник: \'+esc(v.referrer||\'прямой переход\')+\'</div></article>\'}).join(\'\'):\'Пока нет записей. Новые посещения начнут отображаться после включения этой версии на сервере.\'}).catch(function(e){q(\'#peopleOut\').textContent=\'Не удалось загрузить аналитику: \'+e.message})}q(\'#peopleRefresh\').onclick=load;load()}\nfunction render(){\n  var groups={},order=[];\n  SCHEMA.forEach(function(t){if(!groups[t.group]){groups[t.group]=[];order.push(t.group)}groups[t.group].push(t)});\n  var nav=\'<div class="side-head"><button class="side-collapse" id="sideCollapse">☰</button><b>CMS</b></div><div class="side-search"><span class="ic">⌕</span><input id="search" type="search" placeholder="Поиск по всем полям…" value="\'+esc(SEARCH)+\'"></div>\';\n  nav+=\'<div class="nav-group">Рабочее</div><a data-tab="overview" class="\'+(TAB===\'overview\'?\'active\':\'\')+\'"><span class="nav-ico">⌂</span><span class="cap">Обзор</span></a>\';\n  nav+=\'<a data-tab="leads" class="\'+(TAB===\'leads\'?\'active\':\'\')+\'"><span class="nav-ico">◉</span><span class="cap">Заявки</span><span id="leadBadge" class="status" style="display:none;padding:2px 7px;margin-left:auto;background:rgba(160,155,148,.15);color:#ecd09c;border:1px solid rgba(160,155,148,.25)">0</span></a>\';\n  nav+=\'<a data-tab="audit" class="\'+(TAB===\'audit\'?\'active\':\'\')+\'"><span class="nav-ico">◌</span><span class="cap">Журнал действий</span></a>\';\n  nav+=\'<a data-tab="people" class="\'+(TAB===\'people\'?\'active\':\'\')+\'"><span class="nav-ico">♧</span><span class="cap">Люди</span></a>\'; \n   nav+=\'<a data-tab="employees" class="\'+(TAB===\'employees\'?\'active\':\'\')+\'"><span class="nav-ico">♙</span><span class="cap">Сотрудники</span></a>\';\n  order.forEach(function(g){\n    nav+=\'<div class="nav-group">\'+esc(g)+\'</div>\';\n    groups[g].forEach(function(t){\n      if([\'overview\',\'leads\',\'audit\',\'employees\',\'people\'].indexOf(t.id)>=0)return;\n      var cls=(t.id===TAB?\' active\':\'\')+(tabChanged(t)?\' changed\':\'\');\n      var icons={seo:\'⌁\',code:\'</>\',design:\'✦\',animations:\'✦\',brand:\'◈\',hero:\'⌂\',stats:\'◫\',about:\'◎\',consult:\'◌\',works:\'▧\',reviews:\'☆\',services:\'✣\',process:\'↝\',guarantees:\'◇\',cities:\'⌖\',cta:\'↗\',contacts:\'⌂\',footer:\'▤\',cookie:\'◍\',lead_settings:\'✉\',guide:\'?\',media:\'▦\',history:\'↶\'};\n      nav+=\'<a data-tab="\'+t.id+\'" class="\'+(cls.trim()||\'\')+\'"><span class="nav-ico">\'+(icons[t.id]||\'•\')+\'</span><span class="cap">\'+esc(t.title)+\'</span></a>\';\n    });\n  });\n  q(\'#side\').innerHTML=nav;\n  if(SEARCH.trim()){\n    q(\'#main\').innerHTML=stagger(searchHTML());\n    bind();\n    var cs=q(\'#clearSearch\');\n    if(cs)cs.addEventListener(\'click\',function(e){e.preventDefault();SEARCH=\'\';render()});\n    updateBar();refreshLeadBadge();\n    return;\n  }\n  if(TAB===\'overview\'){renderOverview();updateBar();refreshLeadBadge();return}\n  if(TAB===\'leads\'){renderLeads();updateBar();refreshLeadBadge();return}\n  if(TAB===\'audit\'){renderAudit();updateBar();refreshLeadBadge();return}\n  if(TAB===\'people\'){renderPeople();updateBar();refreshLeadBadge();return}\n   if(TAB===\'employees\'){renderEmployees();updateBar();refreshLeadBadge();return}\n  var tab=SCHEMA.filter(function(t){return t.id===TAB})[0]||SCHEMA[0];\n  var h=\'<div class="page-head"><div><span class="eyebrow-admin">РАЗДЕЛ НАСТРОЕК</span><h2>\'+esc(tab.title)+\'</h2>\'+(tab.hint?\'<p class="hint">\'+tab.hint+\'</p>\':\'\')+\'</div></div>\'; \n  (tab.fields||[]).forEach(function(f){h+=fieldHTML(f,\'\')});\n  (tab.lists||[]).forEach(function(l){h+=listHTML(l)});\n  q(\'#main\').innerHTML=stagger(h);\n  bind();\n  var act=q(\'nav.side a.active\');\n  if(act&&act.scrollIntoView)try{act.scrollIntoView({block:\'nearest\'})}catch(e){}\n  updateBar();\n  if(!document.querySelector(\'.field:focus\'))window.scrollTo(0,0);\n}\nfunction updateBar(){\n  var b=q(\'#savebar\');if(b)b.classList.toggle(\'show\',dirty);\n  var s2=q(\'#status\');\n  if(s2&&dirty&&!s2.classList.contains(\'saving\')){s2.className=\'status saving\';s2.textContent=\'Есть изменения\'}\n  var ri=q(\'#revInfo\');if(ri)ri.textContent=\'rev \'+REV+(SERVER_AT?(\' · \'+SERVER_AT.slice(5,16).replace(\'T\',\' \')):\'\');\n}\n\nfunction aiBtn(p,task){return \'<button class="btn mini ai" data-ai="\'+task+\'" data-ai-path="\'+p+\'" title="Сгенерировать через AI">AI</button>\'}\n\nfunction fieldHTML(f,base,rawLabel){\n  var p=f.path?(base?base+\'.\'+f.path:f.path):base;\n  if(f.type===\'info\')return \'<div class="info">\'+(f.text||\'\')+\'</div>\';\n  var LBL=rawLabel?String(f.label||\'\'):esc(f.label);\n  if(f.type===\'buttons\'){\n    var b=\'<div class="actions" style="margin-bottom:14px">\';\n    (f.buttons||[]).forEach(function(x){b+=\'<button class="btn \'+(x.cls||\'\')+\'" data-act="\'+x.act+\'">\'+esc(x.label)+\'</button>\'});\n    return b+\'</div>\';\n  }\n  var v=getPath(DATA,p),inp; if(f.type===\'select\' && v && typeof v===\'object\'){v=(typeof v.value===\'string\'||typeof v.value===\'number\')?String(v.value):(typeof v.label===\'string\'?v.label:((f.options&&f.options[0]&&typeof f.options[0]===\'object\')?String(f.options[0].value||\'\'):\'\'))}\n  if(f.type===\'image\'){\n    return \'<div class="field"><label>\'+LBL+\'</label><div class="img-row">\'\n      +\'<input type="text" data-path="\'+p+\'" value="\'+esc(v)+\'" placeholder="https://... или загрузите файл">\'\n      +\'<label class="btn mini" title="Загрузить файл">Файл<input type="file" accept="image/*" data-upload="\'+p+\'" hidden></label>\'\n      +\'<button class="btn mini" data-media="\'+p+\'" title="Выбрать из медиатеки">Медиа</button></div>\'\n      +\'<div class="prev" data-prev="\'+p+\'">\'+(v?\'<img src="\'+esc(v)+\'" loading="lazy">\':\'\')+\'</div>\'\n      +(f.hint?\'<div class="fhint">\'+f.hint+\'</div>\':\'\')+\'</div>\';\n  }\n  if(f.type===\'textarea\')inp=\'<textarea data-path="\'+p+\'" rows="\'+(f.rows||3)+\'"\'+(f.mono?\' class="mono"\':\'\')+\' placeholder="\'+esc(f.placeholder||\'\')+\'">\'+esc(v)+\'</textarea>\'+(p.endsWith(\'.icon\')?\'<div class="fhint">Иконка SVG хранится отдельно. Если поле пустое — на сайте используется аккуратная базовая иконка.</div>\':\'\');\n  else if(f.type===\'check\')inp=\'<label class="chk"><input type="checkbox" data-path="\'+p+\'"\'+(v?\' checked\':\'\')+\'> \'+(f.chkLabel||\'включено\')+\'</label>\';\n  else if(f.type===\'select\')inp=\'<select data-path="\'+p+\'">\'+(f.options||[]).map(function(o){var ov=(o&&typeof o===\'object\')?String(o.value==null?\'\':o.value):String(o==null?\'\':o), ol=(o&&typeof o===\'object\')?String(o.label==null?ov:o.label):String(o==null?\'\':o);return \'<option value="\'+esc(ov)+\'"\'+(String(v)===ov?\' selected\':\'\')+\'>\'+esc(ol)+\'</option>\'}).join(\'\')+\'</select>\';\n  else if(f.type===\'color\')inp=\'<div class="color-row"><input type="color" data-path="\'+p+\'" value="\'+esc(normColor(v))+\'"><input type="text" data-path="\'+p+\'" value="\'+esc(v)+\'"></div>\';\n  else inp=\'<input type="text" data-path="\'+p+\'" value="\'+esc(v)+\'" placeholder="\'+esc(f.placeholder||\'\')+\'">\';\n  return \'<div class="field" data-field-wrap="\'+p+\'">\'+(f.label?\'<label>\'+f.label+(f.ai?aiBtn(p,f.ai):\'\')+\'</label>\':\'\')+inp+(f.type===\'textarea\'?\'<div class="char-count" data-char-for="\'+p+\'">\'+String(v||\'\').length+\'</div>\':\'\')+(f.hint?\'<div class="fhint">\'+f.hint+\'</div>\':\'\')+\'</div>\';\n}\n\nfunction listHTML(l){\n  var arr=getPath(DATA,l.path); if(!Array.isArray(arr))arr=[];\n  var h=\'<div class="list-head"><strong>\'+esc(l.label)+\' (\'+arr.length+\')</strong><span class="muted">стрелки — порядок</span></div>\';\n  arr.forEach(function(item,i){\n    var t=l.titleField?String(getPath(item,l.titleField)||\'\'):\'\';\n    h+=\'<div class="item" draggable="true" data-drag-path="\'+esc(l.path)+\'" data-drag-index="\'+i+\'"><div class="item-head"><strong><span class="drag-handle">⠿</span>#\'+(i+1)+(t?\' · \'+esc(t):\'\')+\'</strong><div class="item-tools">\'\n      +\'<button class="btn mini" data-mv="\'+l.path+\'" data-i="\'+i+\'" data-d="-1">&#8593;</button>\'\n      +\'<button class="btn mini" data-mv="\'+l.path+\'" data-i="\'+i+\'" data-d="1">&#8595;</button>\'\n      +\'<button class="btn btn-red mini" data-del="\'+l.path+\'" data-i="\'+i+\'">Удалить</button></div></div>\';\n    (l.item||[]).forEach(function(f){h+=fieldHTML(f,l.path+\'.\'+i)});\n    h+=\'</div>\';\n  });\n  var tpl=typeof l.tpl===\'string\'?l.tpl:JSON.stringify(l.tpl||{});\n  h+=\'<button class="btn" data-add="\'+l.path+\'" data-tpl="\'+esc(tpl)+\'">+ Добавить</button>\';\n  return h;\n}\n\nfunction bind(){\n  qa(\'[data-path]\').forEach(function(el){\n    el.addEventListener(el.tagName===\'SELECT\'||el.type===\'checkbox\'?\'change\':\'input\',function(){\n      var p=el.dataset.path;\n      var val=(el.type===\'checkbox\')?!!el.checked:el.value;\n      setPath(DATA,p,val); setDirty(true);\n      var fw=q(\'[data-field-wrap="\'+p+\'"]\');if(fw)fw.classList.add(\'changed-field\');\n      var cc=q(\'[data-char-for="\'+p+\'"]\');if(cc)cc.textContent=String(val||\'\').length;\n      qa(\'[data-path="\'+p+\'"]\').forEach(function(o){if(o!==el){if(o.type===\'checkbox\')o.checked=!!val;else o.value=val}});\n      var pv=q(\'[data-prev="\'+p+\'"]\'); if(pv)pv.innerHTML=val?\'<img src="\'+esc(val)+\'" loading="lazy">\':\'\';\n    });\n  });\n  qa(\'[data-upload]\').forEach(function(inp){inp.addEventListener(\'change\',function(){upload(inp)})});\n  qa(\'[data-media]\').forEach(function(b){b.addEventListener(\'click\',function(){openMedia(b.dataset.media)})});\n  qa(\'[data-ai]\').forEach(function(b){b.addEventListener(\'click\',function(){runAI(b)})});\n  qa(\'[data-del]\').forEach(function(b){b.addEventListener(\'click\',function(){delItem(b.dataset.del,+b.dataset.i)})});\n  qa(\'[data-mv]\').forEach(function(b){b.addEventListener(\'click\',function(){moveItem(b.dataset.mv,+b.dataset.i,+b.dataset.d)})});\n  qa(\'[data-add]\').forEach(function(b){b.addEventListener(\'click\',function(){addItem(b.dataset.add,b.dataset.tpl)})});\n  qa(\'[data-act]\').forEach(function(b){b.addEventListener(\'click\',function(){doAction(b.dataset.act)})});\n  /* Drag & Drop фотографий: можно бросить файл прямо на поле загрузки. */\n  qa(\'[data-upload]\').forEach(function(inp){\n    var wrap=inp.closest(\'.field\'); if(!wrap)return;\n    [\'dragenter\',\'dragover\'].forEach(function(ev){wrap.addEventListener(ev,function(e){e.preventDefault();wrap.classList.add(\'drop-ready\')})});\n    [\'dragleave\',\'drop\'].forEach(function(ev){wrap.addEventListener(ev,function(e){e.preventDefault();if(ev===\'dragleave\'&&e.relatedTarget&&wrap.contains(e.relatedTarget))return;wrap.classList.remove(\'drop-ready\')})});\n    wrap.addEventListener(\'drop\',function(e){var files=e.dataTransfer&&e.dataTransfer.files;if(!files||!files.length)return;try{var dt=new DataTransfer();dt.items.add(files[0]);inp.files=dt.files;inp.dispatchEvent(new Event(\'change\',{bubbles:true}))}catch(err){toast(\'Не удалось принять файл. Нажмите «Файл».\',true)}});\n  });\n\n  qa(\'[data-drag-path]\').forEach(function(el){el.addEventListener(\'dragstart\',function(e){e.dataTransfer.setData(\'text/plain\',el.dataset.dragPath+\'|\'+el.dataset.dragIndex)});el.addEventListener(\'dragover\',function(e){e.preventDefault();el.classList.add(\'drag-over\')});el.addEventListener(\'dragleave\',function(){el.classList.remove(\'drag-over\')});el.addEventListener(\'drop\',function(e){e.preventDefault();el.classList.remove(\'drag-over\');var a=e.dataTransfer.getData(\'text/plain\').split(\'|\'),arr=getPath(DATA,a[0]),from=+a[1],to=+el.dataset.dragIndex;if(!arr||a[0]!==el.dataset.dragPath||from===to)return;var x=arr.splice(from,1)[0];arr.splice(to,0,x);setDirty(true);render()})});\n}\n\nfunction addItem(path,tpl){\n  var arr=getPath(DATA,path); if(!Array.isArray(arr)){arr=[];setPath(DATA,path,arr)}\n  var item; try{item=JSON.parse(tpl)}catch(e){item=tpl}\n  arr.push(item); setDirty(true); render();\n}\nfunction delItem(path,i){ if(!confirm(\'Удалить этот элемент?\'))return; getPath(DATA,path).splice(i,1); setDirty(true); render(); }\nfunction moveItem(path,i,d){ var arr=getPath(DATA,path),j=i+d; if(j<0||j>=arr.length)return; var x=arr[i];arr[i]=arr[j];arr[j]=x; setDirty(true); render(); }\nfunction refreshField(p,val){ qa(\'[data-path="\'+p+\'"]\').forEach(function(o){o.value=val}); var pv=q(\'[data-prev="\'+p+\'"]\'); if(pv)pv.innerHTML=val?\'<img src="\'+esc(val)+\'" loading="lazy">\':\'\'; }\n\nfunction upload(inp){\n  var p=inp.dataset.upload,f=inp.files[0];\n  if(!f)return;\n  if(f.size>8*1024*1024){toast(\'Файл больше 8 МБ\',true);return}\n  var fd=new FormData(); fd.append(\'file\',f);\n  toast(\'Загружаю...\');\n  fetch(\'/admin/api/upload\',{method:\'POST\',body:fd,credentials:\'same-origin\'})\n    .then(function(r){return r.json()})\n    .then(function(j){\n      if(j&&j.url){setPath(DATA,p,j.url);setDirty(true);refreshField(p,j.url);toast(j.storage?\'Загружено в Supabase Storage\':\'Загружено (data-URL)\')}\n      else toast(\'Не загрузилось: \'+((j&&j.error)||\'ошибка\'),true);\n    }).catch(function(e){toast(\'Ошибка: \'+e.message,true)});\n  inp.value=\'\';\n}\n\nfunction runAI(b){\n  var p=b.dataset.aiPath,task=b.dataset.ai,cur=String(getPath(DATA,p)||\'\');\n  b.disabled=true; var old=b.textContent; b.textContent=\'...\';\n  api(\'/admin/api/ai\',{method:\'POST\',headers:{\'Content-Type\':\'application/json\'},body:JSON.stringify({task:task,path:p,value:cur})})\n    .then(function(j){\n      if(j&&j.text){setPath(DATA,p,j.text);setDirty(true);refreshField(p,j.text);toast(\'AI (\'+j.provider+\'): готово\')}\n      else toast(\'AI: \'+((j&&j.error)||\'пустой ответ\'),true);\n    })\n    .catch(function(e){toast(\'AI ошибка: \'+e.message,true)})\n    .then(function(){b.disabled=false;b.textContent=old});\n}\n\nfunction openMedia(p){\n  mediaTarget=p;\n  q(\'#mediaGrid\').innerHTML=\'<p class="hint" style="padding:16px">Загружаю список...</p>\';\n  q(\'#modal\').classList.add(\'open\');\n  api(\'/admin/api/media\').then(function(j){\n    if(!j||!j.items||!j.items.length){q(\'#mediaGrid\').innerHTML=\'<p class="hint" style="padding:16px">В хранилище пока нет файлов. Загрузите первый кнопкой «Файл».</p>\';return}\n    q(\'#mediaGrid\').innerHTML=j.items.map(function(it){\n      return \'<button data-pick="\'+esc(it.url)+\'"><img src="\'+esc(it.url)+\'" loading="lazy"><div class="nm">\'+esc(it.name)+\'</div></button>\';\n    }).join(\'\');\n    qa(\'[data-pick]\').forEach(function(b){b.addEventListener(\'click\',function(){\n      setPath(DATA,mediaTarget,b.dataset.pick);setDirty(true);refreshField(mediaTarget,b.dataset.pick);\n      q(\'#modal\').classList.remove(\'open\');toast(\'Картинка выбрана\');\n    })});\n  }).catch(function(e){q(\'#mediaGrid\').innerHTML=\'<p class="hint" style="padding:16px">Ошибка: \'+esc(e.message)+\'</p>\'});\n}\n\nfunction out(html){var el=q(\'#toolsOut\'); if(el)el.innerHTML=html; else toast(\'Откройте вкладку «Инструменты»\')}\n\nfunction showStatus(){\n  out(\'Проверяю...\');\n  api(\'/admin/api/status\').then(function(j){\n    function row(ok,txt){return \'<div>\'+(ok?\'[OK]\':\'[--]\')+\' \'+txt+\'</div>\'}\n    out(\'<b>Состояние</b>\\n\'\n      +row(j.db_read,\'Чтение Supabase: \'+(j.db_read?\'OK\':\'ошибка\'))\n      +row(j.db_write!==false,\'Запись Supabase: \'+(j.db_write===false?\'была ошибка\':\'OK\'))\n      +row(j.storage,\'Хранилище картинок: \'+(j.storage?(\'бакет \'+j.bucket):\'недоступно: \'+(j.storage_reason||\'проверьте SUPABASE_SERVICE_KEY и права Storage\')))\n      +row(j.ai.yandex||j.ai.gigachat,\'AI: \'+(j.ai.yandex?\'YandexGPT готов\':\'YandexGPT нет ключа\')+\', \'+(j.ai.gigachat?\'GigaChat готов\':\'GigaChat нет ключа\'))\n      +\'\\n<b>Контент</b>\\n\'\n      +\'<div>Размер данных: \'+Math.round((j.size||0)/1024)+\' КБ · работ: \'+(j.counts.works||0)+\' · отзывов: \'+(j.counts.reviews||0)+\' · услуг: \'+(j.counts.services||0)+\'</div>\'\n      +\'<div>Домен: \'+esc(j.domain)+\' · адресов в sitemap: \'+j.sitemap_urls+\' · картинок в sitemap: \'+j.sitemap_images+\'</div>\'\n      +\'\\n<b>Версии</b>\\n<div>Версия в базе: rev \'+(j.rev||0)+(j.at?(\' · \'+esc(j.at)):\'\')+\' · резервных копий: \'+(j.backups||0)+\'</div>\');\n  }).catch(function(e){out(\'Ошибка проверки: \'+esc(e.message))});\n}\n\nfunction aiSeo(){\n  var tasks=[[\'seo.title\',\'seo_title\'],[\'seo.description\',\'seo_description\'],[\'seo.keywords\',\'seo_keywords\']];\n  out(\'Генерирую SEO... (10-30 секунд)\');\n  var i=0,done=[];\n  (function next(){\n    if(i>=tasks.length){out(\'<b>SEO обновлён</b>\\n\'+done.join(\'\\n\')+\'\\n\\nНе забудьте нажать «Сохранить».\');return}\n    var p=tasks[i][0],t=tasks[i][1];\n    api(\'/admin/api/ai\',{method:\'POST\',headers:{\'Content-Type\':\'application/json\'},body:JSON.stringify({task:t,path:p,value:String(getPath(DATA,p)||\'\')})})\n      .then(function(j){\n        if(j&&j.text){setPath(DATA,p,j.text);setDirty(true);done.push(\'+ \'+p+\': \'+esc(j.text.slice(0,90)))}\n        else done.push(\'- \'+p+\': ошибка \'+esc((j&&j.error)||\'\'));\n      }).catch(function(e){done.push(\'- \'+p+\': \'+esc(e.message))})\n      .then(function(){i++;next()});\n  })();\n}\n\nfunction runDiagnostics(){\n  var out=q(\'#diagnosticsOut\');\n  if(out)out.innerHTML=\'<span class="diag-spin">Проверяем…</span>\';\n  api(\'/admin/api/diagnostics\').then(function(j){\n    var a=(j.checks||[]).map(function(x){return \'<div class="diag-row \'+(x.ok?\'ok\':\'bad\')+\'"><b>\'+(x.ok?\'✓\':\'!\')+\'</b><span><strong>\'+esc(x.name)+\'</strong><small>\'+esc(x.detail)+\'</small></span></div>\'}).join(\'\');\n    if(out)out.innerHTML=\'<div class="diag-head"><b>\'+(j.ok?\'Система в порядке\':\'Найдены проблемы\')+\'</b><span>\'+esc(String(j.ms||0))+\' мс</span></div>\'+a+\'<div class="actions"><button class="btn" id="refreshErrorJournal">Обновить журнал ошибок</button><button class="btn" id="clearErrorJournal">Очистить журнал</button></div><div id="errorJournal" class="diag-list">Загружаем журнал…</div>\';\n    function journal(){api(\'/admin/api/error-log\').then(function(x){var box=q(\'#errorJournal\');if(!box)return;box.innerHTML=(x.items||[]).length?(x.items||[]).map(function(it){return \'<div class="diag-row bad"><b>!</b><span><strong>\'+esc(it.kind||\'ошибка\')+\' · \'+esc(it.received_at||it.at||\'\')+\'</strong><small>\'+esc(it.message||\'\')+\'<br>Источник: \'+esc(it.source||\'\')+(it.line?\' · строка \'+esc(it.line):\'\')+\'</small></span></div>\'}).join(\'\'):\'<div class="info">Ошибок в журнале нет.</div>\'}).catch(function(e){var box=q(\'#errorJournal\');if(box)box.textContent=\'Журнал недоступен: \'+e.message})}\n    var rb=q(\'#refreshErrorJournal\'),cb=q(\'#clearErrorJournal\');if(rb)rb.onclick=journal;if(cb)cb.onclick=function(){if(!confirm(\'Очистить журнал ошибок?\'))return;api(\'/admin/api/error-log/clear\',{method:\'POST\',headers:{\'Content-Type\':\'application/json\'},body:\'{}\'}).then(journal).catch(function(e){toast(e.message,true)})};journal();\n  }).catch(function(e){if(out)out.textContent=\'Диагностика недоступна: \'+e.message});\n}\n\nfunction openSitePreview(device){\n  var w=device===\'mobile\'?390:(device===\'tablet\'?768:\'100%\');\n  var h=\'<div class="page-head"><div><span class="eyebrow-admin">ПРЕДПРОСМОТР</span><h2>Проверка сайта</h2><p class="hint">Открывается текущая опубликованная версия сайта.</p></div><div class="device-switch"><button class="btn \'+(device===\'desktop\'?\'active\':\'\')+\'" data-preview-device="desktop">ПК</button><button class="btn \'+(device===\'tablet\'?\'active\':\'\')+\'" data-preview-device="tablet">Планшет</button><button class="btn \'+(device===\'mobile\'?\'active\':\'\')+\'" data-preview-device="mobile">Телефон</button><button class="btn btn-gold" data-preview-open>Открыть в новой вкладке</button></div></div><div style="display:flex;justify-content:center"><iframe class="preview-frame" style="max-width:\'+w+\'" src="/" title="Предпросмотр сайта"></iframe></div>\';\n  q(\'#main\').innerHTML=h;qa(\'[data-preview-device]\').forEach(function(b){b.onclick=function(){openSitePreview(b.dataset.previewDevice)}});q(\'[data-preview-open]\').onclick=function(){window.open(\'/\',\'_blank\')};updateBar();\n}\nfunction doAction(act){\n  if(act===\'preview\'){openSitePreview(\'desktop\');return}\n  if(act===\'open\'){window.open(\'/\',\'_blank\');return}\n  if(act===\'preview\'){window.open(\'/?preview=1\',\'_blank\');return}\n  if(act===\'preview-mobile\'){window.open(\'/?preview=mobile\',\'_blank\');return}\n  if(act===\'reload\'){if(!confirm(\'Отменить несохранённые изменения?\'))return;load();return}\n  if(act===\'export\'){location.href=\'/admin/api/export\';return}\n  if(act===\'import\'){q(\'#importFile\').click();return}\n  if(act===\'status\'){showStatus();return}\n  if(act===\'diagnostics\'){runDiagnostics();return}\n  if(act===\'history\'){loadBackups();return}\n  if(act===\'ai-seo\'){aiSeo();return}\n}\n\nfunction save(force){\n  if(window.__ostSaving)return;\n  if(!DATA){toast(\'Данные ещё не загрузились\',true);return}\n  window.__ostSaving=true; setStatus(force?\'Перезапись...\':\'Сохранение...\',\'saving\');\n  fetch(\'/admin/api/save\',{method:\'POST\',credentials:\'same-origin\',headers:{\'Content-Type\':\'application/json\'},\n    body:JSON.stringify({data:DATA,rev:REV,force:!!force})})\n    .then(function(r){return r.json()})\n    .then(function(j){\n      if(j&&j.ok){\n        REV=j.rev||REV+1; setDirty(false); clearDraft(); window.__ostSaving=false;\n        setStatus(\'Сохранено · rev \'+REV,\'ok\');\n        toast((j.warning?j.warning+\' \': \'\')+(j.verified?(\'Сохранено и проверено в базе (rev \'+REV+\')\'):(\'Сохранено (rev \'+REV+\')\'))+(j.github_sync===\'queued\'?\' · GitHub синхронизируется…\':\'\'),!!j.warning);\n      }else if(j&&j.conflict){ window.__ostSaving=false;\n        setStatus(\'Конфликт версий\',\'bad\');\n        var msg=\'В базе уже версия rev \'+j.server_rev+(j.server_at?(\' от \'+j.server_at):\'\')+\', а у вас открыт снимок rev \'+j.client_rev+\'.\\n\\n\'\n          +\'Такое бывает, если админка открыта в двух вкладках/окнах или на двух устройствах.\\n\\n\'\n          +\'OK — перезаписать базу тем, что сейчас в этой вкладке.\\n\'\n          +\'Отмена — загрузить свежие данные из базы (несохранённые правки этой вкладки пропадут).\';\n        if(confirm(msg)){save(true);}else{load();}\n      }else{ window.__ostSaving=false;\n        setStatus(\'Не сохранилось\',\'bad\');\n        toast(\'Ошибка записи: \'+((j&&(j.error||j.message))||\'проверьте SUPABASE_SERVICE_KEY на хостинге\'),true);\n      }\n    }).catch(function(e){window.__ostSaving=false;setStatus(\'Ошибка\',\'bad\');toast(\'Ошибка: \'+e.message,true)});\n}\n\ndocument.addEventListener(\'keydown\',function(e){\n  if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()===\'s\'){e.preventDefault();save(false)}\n});\n\n\nvar DRAFT_KEY=\'ostrovsky_admin_draft_v3\';\nfunction saveDraft(){if(!DATA||!dirty)return;try{localStorage.setItem(DRAFT_KEY,JSON.stringify({rev:REV,at:Date.now(),data:DATA}))}catch(e){}}\nfunction clearDraft(){try{localStorage.removeItem(DRAFT_KEY)}catch(e){}}\nfunction maybeRestoreDraft(){try{var x=JSON.parse(localStorage.getItem(DRAFT_KEY)||\'null\');if(!x||!x.data)return false;if(Date.now()-Number(x.at||0)>7*86400000){clearDraft();return false}if(confirm(\'Найден черновик админки от \'+new Date(x.at).toLocaleString()+\'. Восстановить его?\')){DATA=x.data;setDirty(true);toast(\'Черновик восстановлен\');return true}clearDraft()}catch(e){}return false}\nfunction load(){\n  api(\'/admin/api/data\').then(function(j){\n    if(!j||typeof j!==\'object\'){throw new Error(\'пустой ответ\')}\n    DATA=j; ORIG=JSON.parse(JSON.stringify(j)); REV=(j._meta&&j._meta.rev)||0; SERVER_AT=(j._meta&&j._meta.at)||\'\';\n    setDirty(false);render();setStatus(\'Готово · rev \'+REV,\'ok\'); maybeRestoreDraft();\n  }).catch(function(e){\n    setStatus(\'Ошибка загрузки\',\'bad\');\n    q(\'#main\').innerHTML=\'<div class="page-head"><div><h2>Не удалось загрузить данные CMS</h2><p class="hint">\'+esc(e.message)+\'</p><p class="hint">Редактор не должен бесконечно показывать загрузку. Можно повторить запрос или открыть локальный снимок только для просмотра.</p></div></div><div class="actions"><button class="btn btn-gold" id="retryAdminLoad">Повторить загрузку</button><button class="btn" id="openCachedEditor">Открыть редактор из снимка</button></div><div class="info">Если повторная загрузка не работает, проверьте вкладку «Диагностика»: время ответа Supabase, доступность таблицы site_content и состояние сети.</div>\';var retry=q(\'#retryAdminLoad\');if(retry)retry.onclick=load;var cached=q(\'#openCachedEditor\');if(cached)cached.onclick=function(){DATA=JSON.parse(JSON.stringify(__FALLBACK_DATA__));ORIG=JSON.parse(JSON.stringify(DATA));render();setStatus(\'Локальный снимок · изменения не сохранены в БД\',\'bad\');toast(\'Режим снимка: после правок нужна рабочая база\',true)};\n  });\n}\n\n/* тихо подтягиваем свежие данные, когда возвращаемся в окно */\nfunction checkRemote(){\n  if(dirty)return;\n  api(\'/admin/api/data\').then(function(j){\n    var r=(j&&j._meta&&j._meta.rev)||0;\n    if(r!==REV){\n      DATA=j;REV=r;SERVER_AT=(j._meta&&j._meta.at)||\'\';render();\n      setStatus(\'Обновлено из базы · rev \'+REV,\'ok\');\n      toast(\'Данные обновлены из базы (rev \'+REV+\')\');\n    }\n  }).catch(function(){});\n}\nwindow.addEventListener(\'focus\',checkRemote);\nif(window.setInterval){window.setInterval(saveDraft,1500);window.setInterval(function(){if(!dirty)checkRemote()},4000);}\ndocument.addEventListener(\'visibilitychange\',function(){if(!document.hidden)checkRemote();});\n\n/* история версий */\nfunction out2(html){var el=q(\'#histOut\'); if(el)el.innerHTML=html; else toast(\'Откройте вкладку «История версий»\')}\nfunction loadBackups(){\n  out2(\'Загружаю список...\');\n  api(\'/admin/api/history\').then(function(j){\n    if(!j||!j.items||!j.items.length){out2(\'Резервных копий пока нет — они появятся после первого сохранения.\');return}\n    var h=\'<b>Резервные копии: \'+j.items.length+\'</b>\\n\';\n    j.items.forEach(function(it){\n      var dt=String(it.at||\'\').replace(\'T\',\' \').slice(0,19);\n      var kb=it.size?(\' · \'+Math.round(it.size/1024)+\' КБ\'):\'\';\n      h+=\'<div style="display:flex;justify-content:space-between;gap:10px;align-items:center;border-bottom:1px solid rgba(160,155,148,.12);padding:6px 0">\'\n        +\'<span>\'+esc(it.name)+\'<span style="color:#6f6659"> · \'+esc(dt)+kb+\'</span></span>\'\n        +\'<span><button class="btn mini" data-restore="\'+esc(it.name)+\'">Подставить</button></span></div>\';\n    });\n    out2(h+\'\\n«Подставить» загрузит копию в редактор — затем нажмите «Сохранить».\');\n    qa(\'[data-restore]\').forEach(function(b){b.addEventListener(\'click\',function(){restore(b.dataset.restore)})});\n  }).catch(function(e){out2(\'Ошибка: \'+esc(e.message))});\n}\nfunction restore(name){\n  api(\'/admin/api/history?name=\'+encodeURIComponent(name)).then(function(j){\n    if(!j||typeof j!==\'object\'){toast(\'Копия пустая\',true);return}\n    if(!confirm(\'Подставить копию \'+name+\' в редактор? Несохранённые правки пропадут.\'))return;\n    DATA=j;REV=(j._meta&&j._meta.rev)||0;setDirty(true);render();\n    toast(\'Копия загружена — нажмите «Сохранить»\');\n  }).catch(function(e){toast(\'Ошибка: \'+e.message,true)});\n}\n\ndocument.addEventListener(\'click\',function(e){\n  if(e.target.closest&&e.target.closest(\'#sideCollapse\')){document.documentElement.classList.toggle(\'side-collapsed\');return}\n  var tab=e.target.closest(\'nav.side a[data-tab]\');\n  if(tab){TAB=tab.dataset.tab;render();return}\n  if(e.target.closest(\'#saveBtn\')){save();return}\n  if(e.target.closest(\'#reloadBtn\')){doAction(\'reload\');return}\n  if(e.target.closest(\'#mClose\')||e.target.id===\'modal\'){q(\'#modal\').classList.remove(\'open\');return}\n});\nq(\'#importFile\').addEventListener(\'change\',function(){\n  var f=this.files[0]; if(!f)return;\n  var r=new FileReader();\n  r.onload=function(){\n    try{\n      var obj=JSON.parse(r.result);\n      if(!obj||typeof obj!==\'object\')throw new Error(\'это не объект\');\n      DATA=obj;setDirty(true);render();toast(\'Бэкап загружен — нажмите «Сохранить»\');\n    }catch(err){toast(\'Не разобрал JSON: \'+err.message,true)}\n  };\n  r.readAsText(f,\'utf-8\');\n  this.value=\'\';\n});\ndocument.addEventListener(\'keydown\',function(e){\n  if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()===\'s\'){e.preventDefault();save()}\n  if(e.key===\'Escape\')q(\'#modal\').classList.remove(\'open\');\n});\nwindow.addEventListener(\'beforeunload\',function(e){if(dirty){e.preventDefault();e.returnValue=\'\'}});\nrender();setStatus(\'Подключение к CMS…\',\'saving\');\nload();\nsetInterval(refreshLeadBadge,15000);\n</script></body></html>'




ADMIN_HTML = ADMIN_HTML.replace("__SCHEMA__", _SCHEMA_JSON).replace("__FALLBACK_DATA__", json.dumps(DEFAULT_DATA, ensure_ascii=False))


# Единая визуальная система: публичный сайт, админка и правовые страницы.
PAGE = PAGE.replace("</head>", "<style id=\"ostrovsky-editorial-system-20261212\">/* OSTRÓVSKY — photo-led architectural design system. */\n:root{color-scheme:dark;--site-bg:#18181b;--site-bg-deep:#101013;--site-surface:#1f2024;--site-surface-raised:#26262a;--site-ink:#f6f4f0;--site-muted:#a8a29a;--site-accent:#a8a29a;--site-accent-deep:#8f8a82;--site-line:rgba(242,240,233,.17);--site-radius:10px;--site-font:'Manrope',Arial,sans-serif}\n*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:88px;background:var(--site-bg)}html,body{background:var(--site-bg)!important;color:var(--site-ink)!important}body{background-image:none!important;font-family:var(--site-font)!important}body:before{display:none!important}body:after{opacity:.035!important;pointer-events:none!important}\nbody,body *:not(svg):not(path):not(i):not(.icon){font-family:var(--site-font),Arial,sans-serif}h1,h2,h3,h4,h5,h6{color:var(--site-ink)!important;font-weight:600!important;letter-spacing:-.035em!important}p,li{color:var(--site-muted)}\n#header,header{background:rgba(31,37,33,.97)!important;color:var(--site-ink)!important;border-bottom:1px solid var(--site-line)!important;box-shadow:none!important;backdrop-filter:blur(12px)!important}#header a,header a,#menu a{color:#eceee7!important}#menu{background:#252d27!important}#header .header-messengers>a,.header-messengers>a{width:38px;height:38px;border-radius:50%!important;background:#303a33!important;border:1px solid var(--site-line)!important;display:inline-flex;align-items:center;justify-content:center}\n/* Photography is the canvas of every editorial section. */\nmain .panel{position:relative!important;isolation:isolate!important;overflow:hidden!important;background:#252b26!important;color:var(--site-ink)!important}main .panel>.bg{position:absolute!important;inset:0!important;z-index:-1!important;display:block!important;opacity:1!important;filter:saturate(.78) brightness(.66)!important;background-size:cover!important;background-position:center!important;background-repeat:no-repeat!important}main .panel>.bg:after{content:'';position:absolute;inset:0;background:linear-gradient(90deg,rgba(18,24,20,.78),rgba(18,24,20,.48) 52%,rgba(18,24,20,.70))!important}main .panel--center>.bg:after{background:linear-gradient(180deg,rgba(18,24,20,.60),rgba(18,24,20,.48) 48%,rgba(18,24,20,.72))!important}main .panel>.wrap{position:relative;z-index:1}main .panel .content{position:relative;z-index:1}main .panel--hero .hero-photo img{filter:saturate(.82) brightness(.72)!important}\n/* No blank colour slabs: sections without a CMS background receive real project photography. */\n.local-seo-panel>.bg,.local-seo-detail>.bg{display:block!important;position:absolute!important;inset:0!important;z-index:-1!important;background-size:cover!important;background-position:center!important;filter:saturate(.76) brightness(.58)!important}\n.gold-divider{opacity:.5!important} .sec-head{max-width:760px;margin-left:auto!important;margin-right:auto!important}.sec-head h2{max-width:760px;margin-left:auto!important;margin-right:auto!important}\n/* A restrained layout: clean edges, subtle rules, no glass-card pile. */\n.about-card,.stat,.svc,.step,.guar,.city,.rev-card,.contact-card,.contact-info,.contact-actions,.cta,.hero-proof,.project-quiz{background:rgba(31,39,33,.84)!important;border:1px solid rgba(242,240,233,.16)!important;border-radius:10px!important;box-shadow:0 12px 30px rgba(0,0,0,.13)!important;backdrop-filter:none!important} .svc,.step,.guar,.city{padding:26px 24px!important}.svc:hover,.step:hover,.guar:hover,.city:hover,.rev-card:hover{transform:none!important;box-shadow:0 14px 32px rgba(0,0,0,.18)!important;border-color:rgba(24,24,27,.38)!important}\n/* Circular icon language throughout the brand. */\n.brand-ava,.brand-ava-w,.avatar,.contact-icon,.contact-ico,.icon-box,.feature-icon,.service-icon,.process-icon,.c-ico,.guar .ico,.svc .ico,.step .ico,.header-messengers>a,.footer-contact-icons>a,.footer-social>a,.social-links>a{border-radius:50%!important;overflow:hidden} .c-ico,.guar .ico,.svc .ico,.step .ico{width:44px;height:44px;display:inline-flex;align-items:center;justify-content:center;background:rgba(24,24,27,.10)!important;border:1px solid rgba(24,24,27,.28)!important;box-shadow:none!important}\n/* Compact, crafted controls rather than oversized pills. */\n.btn,.quiz-next,.quiz-submit,.site-lead-form button{border-radius:7px!important;min-height:44px!important;box-shadow:none!important;font-weight:650!important;letter-spacing:0!important}.btn-solid,.quiz-next,.quiz-submit{background:#a8a29a!important;color:#202923!important;border:1px solid #a8a29a!important}.btn-line{background:rgba(29,36,31,.28)!important;color:#f6f4f0!important;border:1px solid rgba(242,240,233,.32)!important}.btn-line:hover{background:rgba(242,240,233,.08)!important}\n/* Quiz is fully dark; all fields retain contrast and the honeypot stays invisible. */\n#quiz{background:#252b26!important}#quiz .project-quiz{max-width:760px!important;margin:34px auto 0!important;padding:clamp(24px,4vw,40px)!important;background:rgba(31,39,33,.94)!important;border:1px solid rgba(242,240,233,.19)!important;border-radius:12px!important;box-shadow:0 18px 48px rgba(0,0,0,.2)!important}#quiz .quiz-progress{height:3px!important;background:rgba(242,240,233,.17)!important;border-radius:3px!important}#quiz .quiz-progress span{background:#a8a29a!important}#quiz .quiz-step-label,#quiz .quiz-field>label,#quiz .quiz-field>span,#quiz .quiz-field legend,#quiz .quiz-consent{color:#eceee7!important}#quiz .quiz-field select,#quiz .quiz-field input:not([type=radio]):not([type=checkbox]),#quiz .quiz-field textarea{width:100%!important;min-height:48px!important;padding:12px 15px!important;background:#252e28!important;color:#f6f4f0!important;border:1px solid rgba(242,240,233,.22)!important;border-radius:7px!important;box-shadow:none!important;color-scheme:dark!important}#quiz .quiz-field select:focus,#quiz .quiz-field input:focus,#quiz .quiz-field textarea:focus{outline:none!important;border-color:#a8a29a!important;box-shadow:0 0 0 3px rgba(24,24,27,.12)!important}#quiz .quiz-field input::placeholder,#quiz .quiz-field textarea::placeholder{color:#9da79f!important}#quiz .quiz-options{gap:9px!important}#quiz .quiz-options label{padding:0!important;background:transparent!important;border:0!important}#quiz .quiz-options label span{min-height:52px!important;display:flex!important;align-items:center!important;padding:13px 16px!important;background:#252e28!important;color:#e5e9e2!important;border:1px solid rgba(242,240,233,.17)!important;border-radius:7px!important;box-shadow:none!important}#quiz .quiz-options input:checked+span{background:#344139!important;color:#fff!important;border-color:#a8a29a!important;box-shadow:inset 3px 0 #a8a29a!important}#quiz input[type=checkbox]{accent-color:#a8a29a!important}#quiz .quiz-honeypot{display:none!important;visibility:hidden!important;position:absolute!important;left:-10000px!important;width:1px!important;height:1px!important;overflow:hidden!important}#quiz .quiz-controls{border-top:1px solid rgba(242,240,233,.12)!important;padding-top:20px!important}#quiz .quiz-messengers a{border-radius:7px!important;background:#303a33!important;color:#edf0e9!important;border:1px solid rgba(242,240,233,.14)!important;box-shadow:none!important}#quiz .quiz-messengers a img{border-radius:50%!important}\n/* Footer remains photographic and visually connected to the rest of the site. */\nfooter{position:relative!important;isolation:isolate!important;overflow:hidden!important;background:#202721!important}footer:before{content:'';position:absolute;inset:0;z-index:0;background:linear-gradient(90deg,rgba(20,26,22,.94),rgba(20,26,22,.82));pointer-events:none}footer>*{position:relative;z-index:1}.footer-contact-icons>a,.footer-social>a,.social-links>a{background:#303a33!important;border:1px solid rgba(242,240,233,.16)!important}\n@media(max-width:760px){main .panel>.bg:after{background:linear-gradient(180deg,rgba(18,24,20,.58),rgba(18,24,20,.76))!important}.svc,.step,.guar,.city{padding:21px 18px!important}#quiz .project-quiz{padding:22px 16px!important;margin:22px 0!important}#quiz .quiz-options{grid-template-columns:1fr!important}.btn-row{gap:9px!important}.btn{min-height:42px!important}}\n@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto!important}*,*:before,*:after{animation-duration:.01ms!important;transition-duration:.01ms!important}}</style></head>", 1)
PAGE = PAGE.replace("</body>", """<script id="ostrovsky-photo-coverage-20261212">
(function () {
  function photos() {
    var gallery = Array.prototype.slice.call(document.querySelectorAll('#works .car-slide img'))
      .map(function (img) { return img.currentSrc || img.src; }).filter(Boolean);
    var hero = document.querySelector('.hero-photo img');
    if (hero && (hero.currentSrc || hero.src)) gallery.unshift(hero.currentSrc || hero.src);
    if (!gallery.length) return;

    var panels = Array.prototype.slice.call(document.querySelectorAll('main .panel:not(.panel--hero), main .local-seo-detail'));
    panels.forEach(function (panel, index) {
      var bg = panel.querySelector(':scope > .bg');
      if (!bg) {
        bg = document.createElement('div');
        bg.className = 'bg';
        bg.setAttribute('aria-hidden', 'true');
        panel.insertBefore(bg, panel.firstChild);
      }
      var inline = bg.getAttribute('style') || '';
      var computed = window.getComputedStyle(bg).backgroundImage || '';
      var hasImage = inline.indexOf('url(') !== -1 || computed.indexOf('url(') !== -1;
      if (!hasImage) {
        var src = gallery[index % gallery.length].split('"').join('%22');
        bg.style.backgroundImage = 'url("' + src + '")';
        bg.dataset.photoFallback = 'works-gallery';
      }
    });

    var footer = document.querySelector('footer');
    if (footer && !footer.dataset.photoReady) {
      var footerSrc = gallery[Math.min(2, gallery.length - 1)].split('"').join('%22');
      footer.style.backgroundImage = 'linear-gradient(90deg,rgba(20,26,22,.93),rgba(20,26,22,.82)),url("' + footerSrc + '")';
      footer.style.backgroundSize = 'cover';
      footer.style.backgroundPosition = 'center';
      footer.dataset.photoReady = '1';
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', photos, { once: true });
  } else {
    photos();
  }
  window.addEventListener('load', photos, { once: true });
})();
</script></body>""", 1)

ADMIN_LOGIN_HTML = ADMIN_LOGIN_HTML.replace("</head>", "<style id=\"ostrovsky-admin-login-20261212\">\n.admin-login{background:linear-gradient(145deg,#29332e,#202824 62%,#252e29)!important}\n.admin-login .card{border-radius:28px!important;background:rgba(39,51,45,.94)!important;border:1px solid rgba(196,220,210,.2)!important;box-shadow:0 30px 90px rgba(0,0,0,.28)!important}\n.admin-login input{border-radius:14px!important;background:#202b27!important}\n.admin-login button{border-radius:999px!important;background:#83b9ad!important;color:#1d2b26!important}\n</style></head>", 1)
ADMIN_LOGIN_HTML = ADMIN_LOGIN_HTML.replace("</head>", "<style id=\\\"ostrovsky-login-final-20261212\\\">html,body{background:#1f2024!important;color:#f1efe8!important}.admin-login{background:linear-gradient(145deg,#28322c,#1f2024)!important}.admin-login .card{background:#2b342e!important;border:1px solid rgba(241,239,232,.15)!important;border-radius:12px!important;box-shadow:0 18px 44px rgba(0,0,0,.2)!important}.admin-login input{background:#222b25!important;color:#f1efe8!important;border:1px solid rgba(241,239,232,.2)!important;border-radius:7px!important}.admin-login button{border-radius:7px!important;background:#a8a29a!important;color:#202923!important}</style></head>",1)
ADMIN_HTML = ADMIN_HTML.replace("</head>", "<style id=\\\"ostrovsky-admin-final-20261212\\\">:root{color-scheme:dark;--g:#a8a29a;--gs:#c0d0c6;--gd:#8f8a82;--bd:rgba(241,239,232,.15);--mut:#b8c0b7}body{background:#1f2024!important;color:#f1efe8!important}body:before{background:linear-gradient(145deg,#28322c,#1f2024 64%,#252d27)!important}button,.btn,.btn-gold,.btn-primary,.btn-secondary,.btn-danger,.btn-small,.tab,select,input,textarea{border-radius:7px!important}button,.btn,.btn-gold,.btn-primary{background:#a8a29a!important;color:#202923!important;border-color:#a8a29a!important;box-shadow:none!important}button:hover,.btn:hover{background:#c0d0c6!important;transform:none!important}input,textarea,select{background:#28322c!important;color:#f1efe8!important;border:1px solid rgba(241,239,232,.2)!important;min-height:42px}input:focus,textarea:focus,select:focus{outline:none!important;border-color:#a8a29a!important;box-shadow:0 0 0 3px rgba(24,24,27,.12)!important}input::placeholder,textarea::placeholder{color:#9ca79e!important}.card,.panel,.box,.section,.editor,.workspace,.modal,.modal-content,.login-card,.stat-card,.item-card,.content-card{border-radius:10px!important;border:1px solid rgba(241,239,232,.12)!important;box-shadow:0 12px 32px rgba(0,0,0,.15)!important}nav.side a,.sidebar a,.tab{border-radius:7px!important}nav.side a.active,.sidebar a.active,.tab.active{background:rgba(24,24,27,.14)!important;color:#c0d0c6!important}table{border-collapse:separate!important;border-spacing:0 5px!important}td{background:rgba(255,255,255,.025)!important}td:first-child{border-radius:6px 0 0 6px!important}td:last-child{border-radius:0 6px 6px 0!important}.badge,.tag,.status,.chip{border-radius:999px!important}img.icon,img.avatar,.avatar,.user-avatar,.nav-icon,.menu-icon{border-radius:50%!important}svg{stroke-linecap:round;stroke-linejoin:round}</style></head>",1)

ADMIN_HTML = ADMIN_HTML.replace("</head>", """<style id=\"ostrovsky-admin-refined-20261212\">
/* Unified Ostrovsky admin — warm neutral surfaces, rounded controls */
:root{color-scheme:dark;--g:#83b9ad;--gs:#b7d5ca;--gd:#5c9388;--bd:rgba(196,220,210,.16);--mut:#aeb8b0}
body{background:#202824!important;color:#f2f1e9!important}
body::before{background:radial-gradient(900px 600px at 90% 0%,rgba(24,24,27,.12),transparent 60%),radial-gradient(800px 560px at 0% 50%,rgba(190,176,145,.07),transparent 60%),linear-gradient(145deg,#29332e,#202824 58%,#252e29)!important}
button,.btn,.btn-gold,.btn-primary,.btn-secondary,.btn-danger,.btn-small,.tab,select,input,textarea{border-radius:13px!important}
button,.btn,.btn-gold,.btn-primary{background:#83b9ad!important;color:#1d2b26!important;border-color:#83b9ad!important;font-weight:700!important;box-shadow:none!important}
button:hover,.btn:hover{background:#a0cabe!important;transform:translateY(-1px)}
input,textarea,select{background:#29342f!important;color:#f2f1e9!important;border:1px solid rgba(196,220,210,.2)!important;min-height:42px}
input:focus,textarea:focus,select:focus{outline:none!important;border-color:#83b9ad!important;box-shadow:0 0 0 3px rgba(24,24,27,.14)!important}
input::placeholder,textarea::placeholder{color:#9eaaa2!important}
.card,.panel,.box,.section,.editor,.workspace,.modal,.modal-content,.login-card,.stat-card,.item-card,.content-card{border-radius:20px!important;border:1px solid rgba(196,220,210,.12)!important;box-shadow:0 18px 48px rgba(0,0,0,.14)!important}
nav.side a,.sidebar a,.tab{border-radius:12px!important}
nav.side a.active,.sidebar a.active,.tab.active{background:rgba(24,24,27,.16)!important;color:#b9ddd2!important}
table{border-collapse:separate!important;border-spacing:0 7px!important}
th{color:#b8c5bd!important}
td{background:rgba(255,255,255,.035)!important}
td:first-child{border-radius:12px 0 0 12px!important}td:last-child{border-radius:0 12px 12px 0!important}
.badge,.tag,.status,.chip{border-radius:999px!important}
img.icon,img.avatar,.avatar,.user-avatar,.nav-icon,.menu-icon{border-radius:50%!important}
svg{stroke-linecap:round;stroke-linejoin:round}
@media(max-width:700px){.card,.panel,.box,.section,.editor,.workspace{border-radius:16px!important}}
</style></head>""", 1)

# Final admin palette pass is intentionally last to override legacy template CSS.
ADMIN_LOGIN_HTML = ADMIN_LOGIN_HTML.replace("</head>", "<style id=\\\"ostrovsky-login-last-20261212\\\">html,body{background:#1f2024!important;color:#f1efe8!important}.admin-login{background:linear-gradient(145deg,#28322c,#1f2024)!important}.admin-login .card{background:#2b342e!important;border:1px solid rgba(241,239,232,.15)!important;border-radius:12px!important;box-shadow:0 18px 44px rgba(0,0,0,.2)!important}.admin-login input{background:#222b25!important;color:#f1efe8!important;border:1px solid rgba(241,239,232,.2)!important;border-radius:7px!important}.admin-login button{border-radius:7px!important;background:#a8a29a!important;color:#202923!important}</style></head>",1)
ADMIN_HTML = ADMIN_HTML.replace("</head>", "<style id=\\\"ostrovsky-admin-last-20261212\\\">:root{color-scheme:dark;--g:#a8a29a;--gs:#c0d0c6;--gd:#8f8a82;--bd:rgba(241,239,232,.15);--mut:#b8c0b7}body{background:#1f2024!important;color:#f1efe8!important}body:before{background:linear-gradient(145deg,#28322c,#1f2024 64%,#252d27)!important}button,.btn,.btn-gold,.btn-primary,.btn-secondary,.btn-danger,.btn-small,.tab,select,input,textarea{border-radius:7px!important}button,.btn,.btn-gold,.btn-primary{background:#a8a29a!important;color:#202923!important;border-color:#a8a29a!important;box-shadow:none!important}button:hover,.btn:hover{background:#c0d0c6!important;transform:none!important}input,textarea,select{background:#28322c!important;color:#f1efe8!important;border:1px solid rgba(241,239,232,.2)!important;min-height:42px}input:focus,textarea:focus,select:focus{outline:none!important;border-color:#a8a29a!important;box-shadow:0 0 0 3px rgba(24,24,27,.12)!important}input::placeholder,textarea::placeholder{color:#9ca79e!important}.card,.panel,.box,.section,.editor,.workspace,.modal,.modal-content,.login-card,.stat-card,.item-card,.content-card{border-radius:10px!important;border:1px solid rgba(241,239,232,.12)!important;box-shadow:0 12px 32px rgba(0,0,0,.15)!important}nav.side a,.sidebar a,.tab{border-radius:7px!important}nav.side a.active,.sidebar a.active,.tab.active{background:rgba(24,24,27,.14)!important;color:#c0d0c6!important}table{border-collapse:separate!important;border-spacing:0 5px!important}td{background:rgba(255,255,255,.025)!important}td:first-child{border-radius:6px 0 0 6px!important}td:last-child{border-radius:0 6px 6px 0!important}.badge,.tag,.status,.chip{border-radius:999px!important}img.icon,img.avatar,.avatar,.user-avatar,.nav-icon,.menu-icon{border-radius:50%!important}svg{stroke-linecap:round;stroke-linejoin:round}</style></head>",1)

STATIC_EXT = {".html", ".htm", ".txt", ".xml", ".svg", ".png", ".jpg", ".jpeg", ".webp", ".gif", ".ico",
              ".css", ".js", ".json", ".webmanifest", ".woff", ".woff2", ".pdf", ".mp4"}
STATIC_BLOCK = {"page.html", "mebel.py", "requirements.txt", "Dockerfile", "robots.txt", "sitemap.xml", ".leads.json", ".audit.json", "leads.json", "audit.json"}
MIME = {".html": "text/html; charset=utf-8", ".htm": "text/html; charset=utf-8", ".txt": "text/plain; charset=utf-8",
        ".xml": "application/xml; charset=utf-8", ".svg": "image/svg+xml", ".png": "image/png",
        ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp", ".gif": "image/gif",
        ".ico": "image/x-icon", ".css": "text/css; charset=utf-8", ".js": "application/javascript; charset=utf-8",
        ".json": "application/json; charset=utf-8", ".webmanifest": "application/manifest+json; charset=utf-8",
        ".woff": "font/woff", ".woff2": "font/woff2", ".pdf": "application/pdf", ".mp4": "video/mp4"}


# ============================================================
#  HTTP
# ============================================================
def _parse_multipart_files(body, boundary):
    """Разбирает multipart и возвращает список (имя, bytes, content-type)."""
    out=[]
    if not body or not boundary:return out
    for p in body.split(b"--"+boundary):
        if b"Content-Disposition" not in p:continue
        head,_,data=p.partition(b"\r\n\r\n")
        if not data:continue
        data=data.rstrip(b"\r\n")
        if data.endswith(b"--"):data=data[:-2].rstrip(b"\r\n")
        m=re.search(rb'filename="([^"]*)"',head)
        if not m:continue
        name=m.group(1).decode("utf-8","ignore")
        cm=re.search(rb'Content-Type:\s*([^\r\n]+)',head,re.I)
        mime=cm.group(1).decode("ascii","ignore").strip().lower() if cm else ""
        if data:out.append((name,data,mime))
    return out

def _parse_multipart(body, boundary):
    files=_parse_multipart_files(body,boundary)
    return (files[0][0],files[0][1]) if files else (None,None)


def _admin_user(h): return _session_identity(h._tok())
def _employee_public(e): return {"id":e.get("id"),"login":e.get("login"),"name":e.get("name"),"role":e.get("role"),"role_title":EMPLOYEE_ROLES.get(e.get("role"),"Сотрудник"),"permissions":e.get("permissions") or [],"disabled":bool(e.get("disabled")),"twofa_enabled":bool(e.get("twofa_enabled"))}
def _set_lead(lead_id,changes):
    with _leads_lock:
        items=_load_leads()
        for it in items:
            if str(it.get("id"))==str(lead_id):
                for k in ("status","responsible","priority","source","city","furniture_type","notes","style","color","shape","sections_count","appliances","facade","countertop","handle","additional","repeat_client","client_no_answer"):
                    if k in changes:it[k]=changes[k]
                _save_leads(items);return it
    return None

def _delete_lead(lead_id):
    """Permanently remove one lead from private storage."""
    with _leads_lock:
        items=_load_leads()
        kept=[it for it in items if str(it.get("id")) != str(lead_id)]
        if len(kept)==len(items):
            return False
        if not _save_leads(kept):
            return None
    return True

def _error_log_read():
    try:
        path=os.path.join(ROOT,ERROR_LOG_FILE)
        with open(path,"r",encoding="utf-8") as f: data=json.load(f)
        return data if isinstance(data,list) else []
    except Exception:
        return []


def _error_log_add(item):
    """Persistent bounded diagnostics journal; never stores request bodies or secrets."""
    try:
        path=os.path.join(ROOT,ERROR_LOG_FILE)
        rows=_error_log_read()
        clean={k:str(item.get(k,""))[:700] for k in ("kind","message","source","at")}
        try: clean["line"]=int(item.get("line") or 0)
        except Exception: clean["line"]=0
        clean["received_at"]=time.strftime("%Y-%m-%d %H:%M:%S")
        rows.append(clean);rows=rows[-ERROR_LOG_MAX:]
        tmp=path+".tmp"
        with open(tmp,"w",encoding="utf-8") as f:json.dump(rows,f,ensure_ascii=False)
        os.replace(tmp,path)
        return True
    except Exception as e:
        print("[error-journal] {}".format(e),flush=True);return False


VISITOR_LOG_PATH = os.path.join(ROOT, "visitor_log.json")
VISITOR_LOG_LOCK = threading.Lock()
def _visitor_log_read():
    try:
        with open(VISITOR_LOG_PATH, "r", encoding="utf-8") as f: data=json.load(f)
        return data if isinstance(data,list) else []
    except Exception: return []
def _visitor_log_visit(visitor_id, path, referrer):
    # Store only a random first-party browser identifier and page activity; never store raw IP or full user-agent.
    now=datetime.now(timezone.utc).isoformat(timespec="seconds")
    with VISITOR_LOG_LOCK:
        rows=_visitor_log_read(); item=next((x for x in rows if x.get("visitor_id")==visitor_id),None)
        if item is None:
            item={"visitor_id":visitor_id,"first_seen":now,"last_seen":now,"views":0,"path":"/","referrer":""}; rows.append(item)
        item["last_seen"]=now; item["path"]=(path or "/")[:180]; item["views"]=int(item.get("views") or 0)+1
        if referrer and not item.get("referrer"):
            from urllib.parse import urlsplit
            try:
                u=urlsplit(referrer); item["referrer"]=(u.netloc+u.path)[:180]
            except Exception: pass
        rows=sorted(rows,key=lambda x:str(x.get("last_seen","")),reverse=True)[:5000]
        try:
            tmp=VISITOR_LOG_PATH+".tmp"
            with open(tmp,"w",encoding="utf-8") as f: json.dump(rows,f,ensure_ascii=False)
            os.replace(tmp,VISITOR_LOG_PATH)
        except Exception: pass

# ---------------------------------------------------------------- оформление
# Новый дизайн живёт в отдельных файлах. Старые слои стилей с болотной и
# коричневой палитрой удаляются из шаблонов при старте, чтобы не спорить с ними.
def _theme_version():
    digest = hashlib.sha256()
    for asset in ("atelier.css", "admin.css", "admin.js"):
        try:
            with open(os.path.join(ROOT, asset), "rb") as stream:
                digest.update(stream.read())
        except OSError:
            return "studio-05"
    return digest.hexdigest()[:12]


THEME_VERSION = _theme_version()

_SITE_STYLE_IDS = (
    "beautyCSS",
    "ostLuxuryEnhancements",
    "ostNavPolish",
    "ostSoftVisualPolish",
    "ostrovskyEditorialPremium2026",
    "responsive-premium-polish",
    "ostrovsky-editorial-system-20261212",
)
_SITE_LEGACY_TOKENS = ("#a8a29a", "#8f8a82", "#829d91", "#1f2024", "#18181b", "#18181b")

_ADMIN_STYLE_IDS = ("ostrovsky-admin-refined-20261212", "ostrovskyAdminUnified2026")
_ADMIN_LEGACY_TOKENS = ("#a8a29a", "#8f8a82", "#83b9ad", "#5c9388", "#1f2024")

_STYLE_BLOCK_RE = re.compile(r"<style\b([^>]*)>(.*?)</style>", re.S)


def _drop_style_blocks(html, ids=(), tokens=()):
    """Удаляет из шаблона устаревшие слои CSS по id или по цветовым маркерам."""

    def replace_block(match):
        attrs, body = match.group(1), match.group(2)
        found = re.search(r'id="([^"]*)"', attrs)
        name = found.group(1) if found else ""
        if name and name in ids:
            return ""
        low = body.lower()
        if tokens and any(token in low for token in tokens):
            return ""
        return match.group(0)

    return _STYLE_BLOCK_RE.sub(replace_block, html)


PAGE = _drop_style_blocks(PAGE, ids=_SITE_STYLE_IDS, tokens=_SITE_LEGACY_TOKENS)
PAGE = PAGE.replace("behavior:'smooth'", "behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'")
ADMIN_HTML = _drop_style_blocks(ADMIN_HTML, ids=_ADMIN_STYLE_IDS, tokens=_ADMIN_LEGACY_TOKENS)
ADMIN_LOGIN_HTML = _drop_style_blocks(
    ADMIN_LOGIN_HTML, ids=_ADMIN_STYLE_IDS, tokens=_ADMIN_LEGACY_TOKENS)

_ADMIN_ASSETS = (
    '<link rel="stylesheet" href="/admin.css?v=' + THEME_VERSION + '">'
    '<script src="/admin.js?v=' + THEME_VERSION + '" defer></script>'
)
if "/admin.css" not in ADMIN_HTML:
    ADMIN_HTML = ADMIN_HTML.replace("</head>", _ADMIN_ASSETS + "</head>", 1)
if "/admin.css" not in ADMIN_LOGIN_HTML:
    ADMIN_LOGIN_HTML = ADMIN_LOGIN_HTML.replace(
        "</head>", '<link rel="stylesheet" href="/admin.css?v=' + THEME_VERSION + '"></head>', 1)


MAX_INLINE_CLASS = "max-inline"
MAX_URL_MARKER = "f9LHodD0c"


def _fix_max_links(html):
    """Любые старые ссылки на max.ru (в том числе из базы) ведут на актуальную."""
    if "max.ru" not in html:
        return html
    html = html.replace(MAX_URL, "\x00MAX_OK\x00")
    html = re.sub(r"https?://(?:www\.)?max\.ru[^\s\"'<>)]*", MAX_URL, html)
    return html.replace("\x00MAX_OK\x00", MAX_URL)


def _linkify_max(html):
    """Каждое упоминание MAX в тексте страницы превращает в ссылку на мессенджер.

    Существующие ссылки, атрибуты, стили и скрипты не затрагиваются,
    поэтому повторный вызов безопасен.
    """
    html = _fix_max_links(html)
    if "MAX" not in html:
        return html
    anchor = ('<a class="' + MAX_INLINE_CLASS + '" href="' + MAX_URL
              + '" target="_blank" rel="noopener noreferrer">MAX</a>')
    void = {"br", "img", "hr", "input", "meta", "link", "source", "area",
            "col", "embed", "wbr", "track", "base", "param"}
    skip = {"a", "script", "style", "title", "textarea"}
    chunks = re.split(r"(<[^>]*>)", html)
    stack = []
    for i, chunk in enumerate(chunks):
        if chunk.startswith("<"):
            m = re.match(r"<\s*(/)?\s*([a-zA-Z0-9:-]+)", chunk)
            if not m:
                continue
            closing, name = bool(m.group(1)), m.group(2).lower()
            if closing:
                for k in range(len(stack) - 1, -1, -1):
                    if stack[k] == name:
                        del stack[k:]
                        break
            elif name not in void:
                stack.append(name)
            continue
        if not stack or skip.intersection(stack):
            continue
        if "MAX" in chunk:
            chunks[i] = re.sub(r"\bMAX\b", anchor, chunk)
    return "".join(chunks)


# The same icons are used in navigation, forms and the footer, without remote thumbnails.
_CONTACT_PATHS = {
    "contact-phone-icon": "M5 3h4l2 5-3 2c1 3 3 5 6 6l2-3 5 2v4c0 1-1 2-2 2C10 20 4 14 3 5c0-1 1-2 2-2Z",
    "contact-vk-icon": "M2 6c1 7 5 12 11 12v-5c3 0 5 3 6 5h3c-1-3-3-5-5-6 2-2 3-3 4-6h-3c-1 3-3 5-5 5V6H9v2h1v7C7 14 6 10 5 6Z",
    "max-mark": "M4 20l1-4a9 9 0 1 1 4 4l-5 1Z M9 12a3.5 3.5 0 1 0 7 0 3.5 3.5 0 1 0-7 0",
}

def _studio_details(html):
    def icon(name):
        return ('<svg class="studio-icon ' + name + '" width="18" height="18" '
                'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" '
                'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
                '<path d="' + _CONTACT_PATHS[name] + '"/></svg>')

    def social(label, url, symbol, css):
        return (f'<a class="{css}" href="{url}" target="_blank" rel="noopener noreferrer" '
                f'aria-label="Написать в {label}">{icon(symbol)}<span>{label}</span></a>')

    vk = social("VK", VK_URL, "contact-vk-icon", "studio-vk")
    messenger = social("MAX", MAX_URL, "max-mark", "studio-max")
    links = '<div class="studio-links">' + vk + messenger + '</div>'
    html = re.sub(r'<img class="(?:contact-brand-icon )?(contact-phone-icon|contact-vk-icon|max-mark)"[^>]*>', lambda m:icon(m[1]), html)
    html = html.replace('<a class="max-link"', vk + '<a class="max-link"', 1)
    html = re.sub(r'(<ul class="menu" id="menu">.*?)</ul>',
                  lambda m:m[1]+'<li>'+links+'</li></ul>', html, count=1, flags=re.S)
    html = re.sub(r'(<div class="content consult">.*?</h2>)',
                  lambda m:m[1]+links, html, count=1, flags=re.S)
    html = re.sub(r'(<div class="content consult">(?:(?!</section>).)*?<p[^>]*>[^<]*<a [^>]+>MAX</a>)(?! или )',
                  lambda m:m[1]+f' или <a class="consult-inline-link" href="{VK_URL}" target="_blank" rel="noopener noreferrer">VK</a>',
                  html, count=1, flags=re.S)
    html = html.replace('<a class="c-action c-max"', social("VK", VK_URL, "contact-vk-icon", "c-action c-vk") + '<a class="c-action c-max"', 1)
    html = re.sub(r'(<div class="content cta">.*?<p[^>]*>.*?</p>\s*)(<a [^>]*href="tel:[^"]+"[^>]*>.*?</a>)',
                  lambda m:m[1]+'<div class="studio-links">'+m[2]+vk+messenger+'</div>', html, count=1, flags=re.S)
    html = html.replace('📞', '').replace('☎️', '')
    html = re.sub(r'(id="quiz">\s*)(<div class="bg" [^>]+></div>)(\s*<div class="wrap"><div class="content">\s*<div class="sec-head reveal">.*?</p></div>)',
                  lambda m: m[1]+m[3]+m[2].replace('class="bg"', 'class="quiz-photo" aria-hidden="true"'), html, count=1, flags=re.S)
    html = html.replace('<section class="panel panel--center panel--dark">', '<section class="panel panel--center panel--dark call-strip">')
    return html.replace('</body>', _STUDIO_SCRIPT + '</body>', 1)

_STUDIO_SCRIPT = """<script>
(function(){
  const hero=document.querySelector('.hero-photo');
  const cover=document.querySelector('.quiz-photo');
  const projects=Array.from(document.querySelectorAll('#carTrack img'));
  const used=new Set();
  for(const [selector,offset,style] of [
    ['#services .sec-head',2,'service-detail'],
    ['#process .sec-head',4,'process-detail'],
    ['.call-strip .content',6,'call-detail']
  ]){
    const slot=document.querySelector(selector);
    if(!slot || !projects.length)continue;
    const pool=projects.slice(offset).concat(projects.slice(0,offset));
    const detail=new Image();
    detail.className=style;
    detail.alt='';
    detail.loading='lazy';
    detail.decoding='async';
    const choose=()=>{
      const next=pool.find(img=>img.src && !used.has(img.src));
      if(!next){detail.remove();return}
      used.add(next.src);
      detail.src=next.src;
    };
    detail.onerror=choose;
    slot.appendChild(detail);
    choose();
  }
  function protectPhoto(node,src,offset){
    if(!node||!projects.length)return;
    const probe=new Image();
    let tried=0;
    probe.onerror=function(){
      if(tried>=projects.length){if(node===cover)node.hidden=true;return;}
      probe.src=projects[(offset+tried++)%projects.length].src;
    };
    probe.onload=function(){
      if(tried)node.style.setProperty('background-image','url('+JSON.stringify(probe.src)+')','important');
    };
    if(src)probe.src=src;else probe.onerror();
  }
  function background(node){
    if(!node)return '';
    const bg=getComputedStyle(node).backgroundImage;
    return bg.startsWith('url(')?bg.slice(4,-1).replace(/^"|"$/g,''):'';
  }
  protectPhoto(hero,background(hero),0);
  protectPhoto(cover,background(cover),2);
  document.querySelectorAll('.rev-ava').forEach(function(img){
    function fallback(){img.hidden=true;}
    if(img.complete&&!img.naturalWidth)fallback();else img.addEventListener('error',fallback);
  });
  document.querySelectorAll('#carTrack img').forEach(function(img){
    img.tabIndex=0;
    img.setAttribute('role','button');
    img.addEventListener('keydown',function(e){
      if(e.key==='Enter'||e.key===' '){e.preventDefault();img.click();}
    });
  });
  document.querySelectorAll('.rev-text').forEach(function(p,i){
    if(p.textContent.length<320)return;
    const more=document.createElement('button');
    more.type='button';
    more.className='review-toggle';
    p.id='review-body-'+i;
    more.setAttribute('aria-controls',p.id);
    function expand(open){
      p.classList.toggle('short-review',!open);
      more.setAttribute('aria-expanded',String(open));
      more.textContent=open?'Свернуть':'Читать полностью';
    }
    more.onclick=function(){
      const open=p.classList.contains('short-review');
      expand(open);
      if(!open && p.getBoundingClientRect().top<90)p.closest('.rev-card').scrollIntoView({block:'start',inline:'nearest'});
    };
    p.after(more);
    expand(false);
  });
  document.querySelectorAll('.car-track').forEach(function(track){
    const box=track.closest('.carousel');
    const dots=box.querySelector('.car-dots');
    const prev=box.querySelector('.car-prev'),next=box.querySelector('.car-next');
    if(!prev||!next)return;
    function update(){
      const last=track.scrollWidth-track.clientWidth;
      prev.disabled=track.scrollLeft<2;
      next.disabled=track.scrollLeft>=last-2;
      if(!dots)return;
      const first=track.firstElementChild;
      if(!first)return;
      const stride=first.nextElementSibling?first.nextElementSibling.offsetLeft-first.offsetLeft:track.clientWidth;
      const end=Math.ceil(Math.max(0,last-1)/Math.max(1,stride));
      const index=next.disabled?end:Math.round(track.scrollLeft/Math.max(1,stride));
      Array.from(dots.children).forEach(function(dot,i){
        dot.hidden=i>end||end===0;
        dot.classList.toggle('active',i===index);
        dot.setAttribute('aria-current',String(i===index));
      });
    }
    let pending=false;
    function schedule(){
      if(pending)return;
      pending=true;
      requestAnimationFrame(()=>{pending=false;update()});
    }
    track.addEventListener('scroll',schedule,{passive:true});
    if(window.ResizeObserver)new ResizeObserver(schedule).observe(track);
    else window.addEventListener('resize',schedule);
    window.addEventListener('load',update);
    update();
  });
})();
</script>"""


_MOTION_SCRIPT = """<script>
(function(){
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  if(reduced.matches || (window.__OST_ANIM && window.__OST_ANIM.enabled===false)
    || !window.IntersectionObserver || !Element.prototype.animate)return;
  const mobile=matchMedia('(pointer:coarse), (max-width: 850px)').matches;
  const observer=new IntersectionObserver(entries=>{
    let order=0;
    for(const entry of entries){
      if(!entry.isIntersecting)continue;
      const el=entry.target;
      observer.unobserve(el);
      if(reduced.matches)continue;
      if(mobile){
        el.animate([{opacity:.78},{opacity:1}],{duration:180,easing:'ease-out'});
        continue;
      }
      el.animate([{opacity:.42,transform:'translateY(12px)'},{opacity:1,transform:'translateY(0)'}],
        {duration:480,delay:Math.min(order++,4)*42,easing:'cubic-bezier(.2,.72,.24,1)',fill:'backwards'});
    }
  },{rootMargin:'0px 0px -3% 0px'});
  document.querySelectorAll(mobile?'.panel h2,.legal-card h1,.error-page h1':'.hero-layout,.panel h2,.panel h3,.panel .n,.city-name,.service-detail,.process-detail,.call-detail,.about-card .avatar,.quiz-photo,.car-slide img,.rev-head,.call-block,.stat-num,footer .flogo,.legal-section,.legal-profile,.legal-card h1,.error-page .card,main h1:not(#heroTitle)').forEach(el=>observer.observe(el));
})();
</script>"""


def _styled(html):
    html = html.replace('</body>', _MOTION_SCRIPT + '</body>', 1)
    html = re.sub(r'https://(?:www\.)?vk\.(?:com|ru)/mebel\.ostrovsky/?(?=["\'?#])', VK_URL, _linkify_max(html))
    if 'id="heroTitle"' in html:
        html = _studio_details(html)
    nav = ('<nav class="studio-nav" aria-label="Основные разделы">'
           '<a href="#works">Проекты</a><a href="#about">Мастерская</a>'
           '<a href="#services">Услуги</a><a href="#contacts">Контакты</a></nav>')
    html = html.replace('<button class="burger"', nav + '<button class="burger"', 1)
    link = '<link rel="stylesheet" href="/atelier.css?v=' + THEME_VERSION + '">'
    html = re.sub(r'(<div class="hero-photo"[^>]*>)\s*<img[^>]*>', r'\1', html, count=1)
    hero_css = ('<style id="hero-bg">#top .hero-photo{'
                'background-image:url("' + HERO_BG_URL.replace('"', '%22') + '") !important;'
                'background-size:cover;background-position:62% 52%;background-repeat:no-repeat;'
                'background-color:#eef0f6}</style>')
    if '</head>' in html:
        return html.replace('</head>', link + hero_css + '</head>', 1)
    return html.replace('<body', link + hero_css + '<body', 1)


def build_client_portal(lead):
    """Личный кабинет клиента: заявка целиком, без статусов и внутренней кухни."""
    rows = []
    plan = (
        ("Город", lead.get("city")),
        ("Тип мебели", lead.get("furniture_type")),
        ("Стиль", lead.get("style")),
        ("Цвет", lead.get("color")),
        ("Форма", lead.get("shape")),
        ("Секций", lead.get("sections_count")),
        ("Техника", lead.get("appliances")),
        ("Фасад", lead.get("facade")),
        ("Столешница", lead.get("countertop")),
        ("Ручки", lead.get("handle")),
        ("Дополнительно", lead.get("additional")),
    )
    for title, value in plan:
        text = str(value or "").strip()
        if text:
            rows.append(
                "<div class='row'><span>" + _escape(title) + "</span><b>"
                + _escape(text) + "</b></div>"
            )
    message = str(lead.get("message") or "").strip()
    message_html = (
        "<div class='note'><span>Ваше сообщение</span><p>" + _escape(message) + "</p></div>"
        if message else ""
    )
    photo_url = str(lead.get("photo_url") or "").strip()
    photo_html = (
        "<a class='link' href='" + _escape(photo_url) + "' target='_blank' rel='noopener'>"
        "Фото помещения ↗</a>" if photo_url else ""
    )
    created = str(lead.get("at") or "").replace("T", " ")[:16]
    phone = str((DEFAULT_DATA.get("brand") or {}).get("phone") or "+7 950 846-53-97")
    tel = re.sub(r"[^0-9+]", "", phone)
    return """<!doctype html>
<html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>Ваша заявка — Кухни Островский</title>
<style>
*{box-sizing:border-box}
body{margin:0;min-height:100vh;padding:28px 16px;display:grid;place-items:center;
background:#f5f5f3;color:#14151a;
font-family:"Manrope","Inter",-apple-system,"Segoe UI",Roboto,Arial,sans-serif;line-height:1.55;
-webkit-font-smoothing:antialiased}
.card{width:min(100%,620px);padding:clamp(22px,4vw,38px);background:#fff;
border:1px solid #e6e6e1;border-radius:22px;box-shadow:0 18px 44px -30px rgba(20,21,26,.35)}
.mark{display:grid;place-items:center;width:44px;height:44px;border-radius:13px;
background:#14151a;color:#fff;font-weight:800;font-size:17px;margin-bottom:18px}
h1{margin:0 0 6px;font-size:clamp(22px,4vw,28px);font-weight:800;letter-spacing:-.03em;line-height:1.15}
.lead{display:block;margin:0;font-size:13px;color:#9296a0}
.meta{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 0}
.chip{padding:5px 11px;border-radius:999px;background:#f5f5f3;border:1px solid #e6e6e1;
font-size:11.5px;font-weight:650;color:#3b3e45}
.rows{margin:22px 0 0;border-top:1px solid #e6e6e1}
.row{display:grid;grid-template-columns:1fr auto;gap:14px;padding:11px 0;border-bottom:1px solid #e6e6e1}
.row span{font-size:12px;color:#9296a0}
.row b{font-size:13.5px;font-weight:650;text-align:right;overflow-wrap:anywhere}
.note{margin:20px 0 0;padding:14px 16px;border-radius:14px;background:#f5f5f3;border:1px solid #e6e6e1}
.note span{display:block;margin-bottom:5px;font-size:9.5px;font-weight:780;letter-spacing:.14em;
text-transform:uppercase;color:#9296a0}
.note p{margin:0;font-size:13.5px;color:#3b3e45;white-space:pre-wrap}
.link{display:inline-block;margin:16px 0 0;font-size:13px;font-weight:650;color:#14151a;
text-decoration:underline;text-underline-offset:3px}
.cta{margin:24px 0 0;padding-top:20px;border-top:1px solid #e6e6e1}
.cta p{margin:0 0 12px;font-size:13px;color:#6d7178}
.cta a{display:inline-flex;align-items:center;justify-content:center;min-height:46px;padding:0 22px;
border-radius:999px;background:#14151a;color:#fff;font-size:13.5px;font-weight:700;text-decoration:none}
body.client-portal{background:#f9fafb;color:#24252b;padding:clamp(16px,5vw,64px)}
.client-portal .card{width:min(100%,620px);border:0;border-radius:20px;box-shadow:0 20px 70px #24252b14}
.client-portal .mark,.client-portal .cta a{background:#282833;color:white}
.client-portal .note,.client-portal .chip{background:#f1f3f6;color:#282833;border:none}
.client-portal .row span,.client-portal .note span{color:#575b63}
.client-portal h1{font-size:clamp(28px,5vw,42px);letter-spacing:-.04em}
.client-portal .row{grid-template-columns:1fr minmax(0,1.5fr);overflow-wrap:anywhere}
@media(max-width:500px){.client-portal .row{grid-template-columns:1fr;gap:4px}.client-portal .card{padding:20px}}
@media(prefers-reduced-motion:no-preference){
 @keyframes enterPortal{from{opacity:.5;transform:translateY(10px)}}
 .client-portal .card{animation:enterPortal .4s ease-out}
}
</style></head>
<body class="client-portal">
<div class="card">
  <div class="mark">О</div>
  <h1>Заявка принята</h1>
  <p class="lead">Кухни Островский · Ростов · Батайск · Азов</p>
  <div class="meta"><span class="chip">№ """ + _escape(str(lead.get("id") or "")) + """</span>""" + (
        "<span class='chip'>" + _escape(created) + "</span>" if created else ""
    ) + """</div>
  <div class="rows">""" + "".join(rows) + """</div>
  """ + message_html + photo_html + """
  <div class="cta">
    <p>Мастерская получила заявку и свяжется с вами в рабочее время, чтобы уточнить детали и договориться о замере.</p>
    <a href="tel:""" + _escape(tel) + """">Позвонить: """ + _escape(phone) + """</a>
  </div>
</div>
</body></html>"""


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "OstrovskyCMS/2.0"
    _head_only = False

    # ---------- служебное ----------
    def _tok(self):
        raw = self.headers.get("Cookie", "")
        if not raw:
            return None
        try:
            c = SimpleCookie()
            c.load(raw)
            m = c.get("admin_session")
            return m.value if m else None
        except Exception:
            return None

    def _admin(self):
        return _check_session(self._tok())

    def _ip(self):
        for h in ("X-Forwarded-For", "X-Real-IP", "CF-Connecting-IP", "True-Client-IP"):
            v = (self.headers.get(h) or "").strip()
            if v:
                ip = v.split(",")[0].strip()
                if ip:
                    return ip
        return self.client_address[0]

    def _is_https(self):
        return self.headers.get("X-Forwarded-Proto", "").lower() == "https"

    def _send(self, code, body, ctype="text/plain; charset=utf-8", cache="no-cache", gzip_ok=True):
        if ctype.startswith('text/html') and isinstance(body, str):
            # Админка и кабинет клиента подключают собственные файлы оформления.
            if not self.path.startswith(('/admin', '/client/')):
                body = _styled(body)
        # Do not inject global background or text overrides here. Each page owns
        # its surface treatment; the shared tokens live in PAGE and admin templates.
        if self.path.startswith(("/admin", "/client/", "/api/")):
            cache = "private, no-store"
        data = body.encode("utf-8") if isinstance(body, str) else body
        etag = 'W/"' + hashlib.sha256(data).hexdigest()[:20] + '"'
        if code == 200 and self.command in ("GET", "HEAD") and "no-store" not in cache and self.headers.get("If-None-Match") == etag:
            self.send_response(304)
            self.send_header("ETag", etag)
            self.send_header("Cache-Control", cache)
            if gzip_ok:
                self.send_header("Vary", "Accept-Encoding")
            self.end_headers()
            return
        ae = self.headers.get("Accept-Encoding", "") or ""
        extra = [("X-Frame-Options", "SAMEORIGIN"), ("X-Content-Type-Options", "nosniff"),
                 ("Referrer-Policy", "strict-origin-when-cross-origin")]
        visitor_cookie = getattr(self, "_visitor_cookie_header", None)
        if visitor_cookie: extra.append(("Set-Cookie", visitor_cookie))
        if self.path.startswith(("/admin", "/client/", "/api/")):
            extra.append(("X-Robots-Tag", "noindex, nofollow"))
        accepts_gzip = any(part.strip().split(";")[0].lower() == "gzip" and not any(p.strip().startswith("q=") and p.strip()[2:].strip() in ("0", "0.0", "0.00", "0.000") for p in part.split(";")[1:]) for part in ae.split(","))
        if gzip_ok and accepts_gzip and len(data) > 700:
            buf = io.BytesIO()
            with gzip.GzipFile(fileobj=buf, mode="wb", compresslevel=6) as gz:
                gz.write(data)
            data = buf.getvalue()
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Encoding", "gzip")
            self.send_header("Vary", "Accept-Encoding")
        else:
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            if gzip_ok:
                self.send_header("Vary", "Accept-Encoding")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", cache)
        self.send_header("ETag", etag)
        for k, v in extra:
            self.send_header(k, v)
        self.end_headers()
        if not self._head_only:
            try:
                self.wfile.write(data)
            except Exception:
                pass

    def _redir(self, loc, cookie=None):
        self.send_response(302)
        self.send_header("Location", loc)
        self.send_header("Cache-Control", "no-cache")
        if cookie:
            self.send_header("Set-Cookie", cookie)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def _json(self, obj, code=200):
        self._send(code, json.dumps(obj, ensure_ascii=False), "application/json; charset=utf-8")

    def _body(self):
        try:
            n = int(self.headers.get("Content-Length", "0") or 0)
        except Exception:
            n = 0
        if n <= 0 or n > MAX_UPLOAD * 4:
            return b""
        return self.rfile.read(n)

    def _cookie(self, token):
        c = "admin_session={}; Path=/; Max-Age={}; HttpOnly; SameSite=Lax".format(token, SESSION_TTL)
        if self._is_https():
            c += "; Secure"
        return c

    # ---------- маршруты ----------
    def handle_one_request(self):
        self._head_only = False
        self._visitor_cookie_header = None
        super().handle_one_request()

    def _dispatch(self, route):
        try:
            route()
        except (OSError, ValueError):
            self.close_connection = True
            self._json({"error":"Хранилище временно недоступно"}, 503)

    def do_HEAD(self):
        self._head_only = True
        self.do_GET()

    def do_GET(self):
        self._dispatch(self._get)

    def _get(self):
        path = self.path.split("?", 1)[0]
        # Anonymous visitor analytics: ignore admin/API, health checks, assets and client portal.
        if self._head_only or path == "/healthz" or (path.startswith("/admin") or path.startswith("/api/") or path.startswith("/client/") or path.startswith("/img")):
            pass
        elif not path.startswith(("/static/", "/assets/")) and not path.lower().endswith((".css", ".js", ".png", ".jpg", ".jpeg", ".webp", ".svg", ".ico", ".woff", ".woff2")):
            cookies=SimpleCookie(); cookies.load(self.headers.get("Cookie", "")); c=cookies.get("site_visitor")
            vid=c.value if c and re.fullmatch(r"[a-f0-9]{32}",c.value or "") else uuid.uuid4().hex
            if not c or c.value != vid:
                ck="site_visitor={}; Path=/; Max-Age=31536000; SameSite=Lax".format(vid)
                if self._is_https(): ck += "; Secure"
                self._visitor_cookie_header=ck
            _visitor_log_visit(vid,path,self.headers.get("Referer", ""))

        # Единый адрес: www -> основной домен. Админка/локальный хост не трогаем.
        host = (self.headers.get("Host") or "").split(":", 1)[0].lower()
        if host.startswith("www.") and path not in ("/admin", "/admin/login"):
            target_host = _host(load_data()).lower()
            if target_host and _punycode(host[4:]) == _punycode(target_host):
                loc = _domain_ascii(load_data()) + (self.path if self.path else "/")
                self.send_response(301)
                self.send_header("Location", loc)
                self.send_header("Cache-Control", "public, max-age=3600")
                self.send_header("Content-Length", "0")
                self.end_headers()
                return

        # Канонические URL: не оставляем дубли главной и городских страниц без завершающего слэша.
        if path == "/index.html":
            self.send_response(301)
            self.send_header("Location", _domain_ascii(load_data()) + "/" + (("?" + self.path.split("?", 1)[1]) if "?" in self.path else ""))
            self.send_header("Cache-Control", "public, max-age=3600")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return

        if path == "/img":
            self._route_img()
            return
        if path == "/healthz":
            self._send(200, "ok", "text/plain; charset=utf-8")
            return

        if path in ("/privacy", "/personal-data-consent", "/ip"):
            legal_html = _legal_page(path, load_data())
            self._send(200, legal_html, "text/html; charset=utf-8", "no-cache")
            return

        if path == "/admin/login":
            self._send(200, ADMIN_LOGIN_HTML.replace("__ERROR__", ""), "text/html; charset=utf-8")
            return
        if path.startswith("/client/"):
            token = path.split("/client/", 1)[1].strip("/")
            lead = next((x for x in _get_leads() if x.get("client_token") == token), None)
            if not lead:
                self._send(404, build_404(load_data()), "text/html; charset=utf-8")
                return
            self._send(200, build_client_portal(lead), "text/html; charset=utf-8", "no-cache")
            return

        if path == "/admin/logout":
            _drop_session(self._tok())
            self._redir("/admin/login", "admin_session=; Path=/; Max-Age=0; HttpOnly")
            return
        permission = {
            '/admin/api/leads':'leads_manage', '/admin/api/leads/export':'leads_manage',
            '/admin/api/history':'content_edit', '/admin/api/export':'content_edit',
            '/admin/api/people':'analytics_view', '/admin/api/audit':'employees_manage',
        }.get(path)
        if permission and not _can(_admin_user(self), permission):
            return self._json({'error':'нет прав'},403)
        if path == "/admin/api/data":
            if not self._admin():
                self._json({"error": "no auth"}, 401)
                return
            data = _prime_cache()
            self._json(data)
            return
        if path == "/admin/api/export":
            if not self._admin():
                self._json({"error": "no auth"}, 401)
                return
            blob = json.dumps(load_data(), ensure_ascii=False, indent=1).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Disposition",
                             'attachment; filename="mebel-backup-{}.json"'.format(date.today().isoformat()))
            self.send_header("Content-Length", str(len(blob)))
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            if not self._head_only:
                self.wfile.write(blob)
            return
        if path == "/admin/api/media":
            if not self._admin():
                self._json({"error": "no auth"}, 401)
                return
            self._json({"items": _storage_list(), "bucket": BUCKET})
            return
        if path == "/admin/api/people":
            if not self._admin(): self._json({"error":"no auth"},401); return
            rows=_visitor_log_read(); now=datetime.now(timezone.utc); recent=0
            for x in rows:
                try:
                    if (now-datetime.fromisoformat(str(x.get("last_seen","")).replace("Z","+00:00"))).total_seconds() <= 86400: recent+=1
                except Exception: pass
            self._json({"items":[{"visitor":"Посетитель "+str(i+1),"first_seen":x.get("first_seen"),"last_seen":x.get("last_seen"),"views":x.get("views",1),"path":x.get("path","/"),"referrer":x.get("referrer","")} for i,x in enumerate(rows)],"unique":len(rows),"views":sum(int(x.get("views") or 0) for x in rows),"recent":recent})
            return
        if path == "/admin/api/leads":
            if not self._admin():
                self._json({"error": "no auth"}, 401)
                return
            items = _get_leads()
            resp=[{"login":e.get("login"),"name":e.get("name") or e.get("login")} for e in _employees() if isinstance(e,dict) and not e.get("disabled")]
            self._json({"items":[{k:v for k,v in x.items() if k!="ip_hash"} for x in items],"unread":sum(1 for x in items if not x.get("read")),"responsibles":resp})
            return
        if path == "/admin/api/leads/export":
            if not self._admin():
                self._json({"error": "no auth"}, 401)
                return
            items = _get_leads()
            lines = ["id,date,name,phone,city,type,style,ip,message,page,read,ua"]
            for x in items:
                vals = [x.get("id",""),x.get("at",""),x.get("name",""),x.get("phone",""),x.get("city",""),x.get("furniture_type",""),x.get("style",""),x.get("ip",""),x.get("message",""),x.get("page",""),"1" if x.get("read") else "0",x.get("ua","")]
                lines.append(",".join('"'+str(v).replace('"','""')+'"' for v in vals))
            self._send(200, "\ufeff" + "\n".join(lines), "text/csv; charset=utf-8", "no-cache")
            return
        if path == "/admin/api/audit":
            if not self._admin():
                self._json({"error": "no auth"}, 401)
                return
            self._json({"items": _get_audit()})
            return
        if path == "/admin/api/history":
            if not self._admin():
                self._json({"error": "no auth"}, 401)
                return
            qs = parse_qs(self.path.split("?", 1)[1] if "?" in self.path else "")
            name = (qs.get("name") or [""])[0]
            if name:
                if not _backup_name(name):
                    self._json({"error": "плохое имя"}, 400)
                    return
                blob = _storage_get(BACKUP_BUCKET, name)
                if blob is None:
                    self._json({"error": "копия не найдена"}, 404)
                    return
                self._send(200, blob, "application/json; charset=utf-8", "no-cache")
                return
            items = _storage_list_bucket(BACKUP_BUCKET, 200)
            out = []
            for it in items:
                if not _backup_name(it.get("name", "")):
                    continue
                meta = it.get("metadata") if isinstance(it.get("metadata"), dict) else {}
                out.append({"name": it.get("name"), "size": meta.get("size"), "at": it.get("created_at")})
            self._json({"items": out, "bucket": BACKUP_BUCKET})
            return
        if path == "/admin/api/error-log":
            if not self._admin():
                self._json({"error":"no auth"},401);return
            rows=_error_log_read()
            self._json({"items":list(reversed(rows[-100:])),"total":len(rows)})
            return
        if path == "/admin/api/diagnostics":
            if not self._admin():
                self._json({"error": "no auth"}, 401)
                return
            started = time.perf_counter()
            checks = []
            try:
                d = load_data()
                checks.append({"name":"Контент","ok":isinstance(d, dict) and bool(d),"detail":"данные CMS загружены" if isinstance(d, dict) and d else "пустые данные"})
            except Exception as e:
                checks.append({"name":"Контент","ok":False,"detail":str(e)})
            try:
                body = render_site()
                checks.append({"name":"Рендер сайта","ok":bool(body and len(body)>500),"detail":"HTML {} КБ".format(round(len(body)/1024,1))})
            except Exception as e:
                checks.append({"name":"Рендер сайта","ok":False,"detail":str(e)})
            try:
                st = _storage_list()
                checks.append({"name":"Storage","ok":True,"detail":"{} файлов".format(len(st or []))})
            except Exception as e:
                checks.append({"name":"Storage","ok":False,"detail":str(e)})
            try:
                leads = _get_leads()
                checks.append({"name":"Заявки","ok":True,"detail":"{} всего / {} новых".format(len(leads),sum(1 for x in leads if not x.get("read")))})
            except Exception as e:
                checks.append({"name":"Заявки","ok":False,"detail":str(e)})
            try:
                db_started=time.perf_counter()
                db_data,db_ok=_fetch_from_supabase(timeout=3)
                db_ms=round((time.perf_counter()-db_started)*1000)
                checks.append({"name":"Supabase · чтение и задержка","ok":bool(db_ok),"detail":("ответ за {} мс".format(db_ms) if db_ok else "не удалось прочитать таблицу site_content за {} мс; проверьте ключи, RLS и доступность БД".format(db_ms))})
            except Exception as e:
                checks.append({"name":"Supabase · чтение и задержка","ok":False,"detail":str(e)[:300]})
            try:
                rows=_error_log_read()
                checks.append({"name":"Журнал ошибок","ok":True,"detail":"{} записей сохранено; последние 100 доступны в разделе диагностики".format(len(rows))})
            except Exception as e:
                checks.append({"name":"Журнал ошибок","ok":False,"detail":str(e)[:300]})
            elapsed = round((time.perf_counter()-started)*1000)
            checks.append({"name":"Скорость диагностики","ok":elapsed < 5000,"detail":"{} мс".format(elapsed)})
            self._json({"ok":all(x.get("ok") for x in checks),"checks":checks,"ms":elapsed,"error_count":len(_error_log_read())})
            return
        if path == "/admin/api/status":
            if not self._admin():
                self._json({"error": "no auth"}, 401)
                return
            self._json(self._status_payload())
            return
        if path == "/admin/api/employees":
            u=_admin_user(self)
            if not _can(u,"employees_manage"):self._json({"error":"нет прав"},403);return
            self._json({"items":[_employee_public(e) for e in _employees()]});return
        if path == "/admin/api/2fa":
            u=_admin_user(self)
            if not _can(u,"employees_manage"):self._json({"error":"нет прав"},403);return
            x=_ensure_leader_2fa();self._json({"leader_enabled":bool(x.get("leader_enabled")),"secret":x.get("leader_secret")});return
        if path == "/admin":
            if not self._admin():
                self._redir("/admin/login")
                return
            self._send(200, ADMIN_HTML, "text/html; charset=utf-8")
            return

        if path in ("/", "/index.html"):
            status=(load_data().get("site_status") or {})
            if status.get("maintenance"):
                self._send(503, _maintenance_page(status), "text/html; charset=utf-8", "no-cache")
                return
            html = render_site()
            if "cookiesAccepted=1" in (self.headers.get("Cookie") or ""):
                html = re.sub(r'<div class="cookie-bar" id="cookieBar">.*?</div>\s*', "", html, count=1, flags=re.S)
            self._send(200, html, "text/html; charset=utf-8", "no-cache")
            return
        city_slug = path.strip("/")
        if city_slug in ("rostov-na-donu", "bataysk", "azov"):
            if not path.endswith("/"):
                query = ("?" + self.path.split("?", 1)[1]) if "?" in self.path else ""
                self.send_response(301)
                self.send_header("Location", _domain_ascii(load_data()) + "/" + city_slug + "/" + query)
                self.send_header("Cache-Control", "public, max-age=3600")
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            html = render_city_page(city_slug)
            if html:
                self._send(200, html, "text/html; charset=utf-8", "no-cache")
                return
        if path == "/robots.txt":
            self._send(200, build_robots(load_data()), "text/plain; charset=utf-8", "public, max-age=3600")
            return
        if path == "/sitemap.xml":
            self._send(200, build_sitemap(load_data()), "application/xml; charset=utf-8", "public, max-age=3600")
            return
        if path == "/manifest.webmanifest":
            self._send(200, _rewrite_imported_asset_urls(build_manifest(load_data())), "application/manifest+json; charset=utf-8", "public, max-age=86400")
            return
        if path in ("/favicon.ico", "/favicon.svg", "/favicon-16x16.png", "/favicon-32x32.png",
                    "/apple-touch-icon.png", "/favicon-192x192.png"):
            self._route_favicon(path)
            return

        if path.startswith("/media/"):
            parts = path.split("/", 3)
            if len(parts) != 4 or urllib.parse.unquote(parts[2]) != BUCKET:
                self._send(404, "not found", "text/plain"); return
            name = urllib.parse.unquote(parts[3])
            if not name or ".." in name.split("/") or name.startswith("/"):
                self._send(404, "not found", "text/plain"); return
            asset = postgres_store.get_asset(BUCKET, name) if USE_POSTGRES else None
            if asset is None:
                self._send(404, "not found", "text/plain"); return
            self._send(200, asset[0], asset[1], "public, max-age=86400", gzip_ok=False)
            return
        if path.startswith("/lead-media/"):
            name=urllib.parse.unquote(path.split("/lead-media/",1)[1]).replace("..","")
            if not name or "/" in name or "\\" in name:
                self._send(404,"not found","text/plain; charset=utf-8");return
            fp=os.path.join(ROOT,"lead_media",name)
            if os.path.isfile(fp):
                ext=os.path.splitext(fp)[1].lower();self._send(200,open(fp,"rb").read(),MIME.get(ext,"application/octet-stream"),"private, max-age=3600",gzip_ok=False);return
        if self._serve_static(path):
            return
        self._send(404, build_404(load_data()), "text/html; charset=utf-8")

    def do_POST(self):
        self._dispatch(self._post)

    def _post(self):
        path = self.path.split("?", 1)[0]
        self.close_connection = True
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length < 0 or self.headers.get("Transfer-Encoding"):
                raise ValueError
        except ValueError:
            return self._json({"error":"Invalid length"},400)
        if length > MAX_UPLOAD * 4:
            return self._json({"error":"Payload too large"},413)
        if path.startswith('/admin'):
            origin = self.headers.get('Origin')
            if origin and origin not in {scheme + self.headers.get('Host','') for scheme in ('https://','http://')}:
                return self._json({'error':'Origin'},403)
        if path == "/admin/api/error-log/clear":
            if not _can(_admin_user(self),"content_edit"):
                self._json({"error":"нет прав"},403);return
            try:
                with open(os.path.join(ROOT,ERROR_LOG_FILE),"w",encoding="utf-8") as f:json.dump([],f)
                self._json({"ok":True});return
            except Exception as e:self._json({"error":"Не удалось очистить журнал: "+str(e)},500);return
        if path == "/admin/api/error-log":
            # The admin interface may report a small, sanitized error summary. Never accept stack dumps or form values.
            if not self._admin():
                self._json({"error":"no auth"},401);return
            try: item=json.loads(self._body().decode("utf-8") or "{}")
            except Exception: item={}
            if not isinstance(item,dict):item={}
            item["message"]=re.sub(r"(?i)(password|token|api[_-]?key|authorization)\s*[:=]\s*[^ ,;]+",r"\1=[REDACTED]",str(item.get("message") or ""))
            ok=_error_log_add(item)
            self._json({"ok":ok},200 if ok else 500);return

        if path == "/api/lead-upload":
            body=self._body()
            if not body or len(body)>MAX_UPLOAD*4:self._json({"error":"Файлы пустые или общий размер больше 32 МБ"},413);return
            ctype=self.headers.get("Content-Type",""); files=[]
            if "multipart/form-data" in ctype:
                m=re.search(r"boundary=([^;]+)",ctype)
                if m:files=_parse_multipart_files(body,m.group(1).strip().strip('"').encode())
            if not files:self._json({"error":"Нужны файлы"},400);return
            if len(files)>8:self._json({"error":"Можно прикрепить не более 8 файлов"},413);return
            urls=[]
            for fname,blob,declared in files:
                if len(blob)>MAX_UPLOAD:self._json({"error":"Один файл больше 8 МБ: "+fname},413);return
                mime=declared or ""
                if blob[:8]==b"\x89PNG\r\n\x1a\n":mime="image/png"
                elif blob[:2]==b"\xff\xd8":mime="image/jpeg"
                elif blob[:6] in (b"GIF87a",b"GIF89a"):mime="image/gif"
                elif blob[:4]==b"RIFF" and blob[8:12]==b"WEBP":mime="image/webp"
                elif blob[:4]==b"%PDF":mime="application/pdf"
                else:self._json({"error":"Разрешены JPG, PNG, WebP и PDF"},415);return
                if mime not in ("image/jpeg","image/png","image/gif","image/webp","application/pdf"):
                    self._json({"error":"Недопустимый тип файла: "+fname},415);return
                url=_lead_upload_fast(fname,blob,mime)
                if not url:self._json({"error":"Не удалось сохранить вложение"},503);return
                urls.append(url)
            self._json({"ok":True,"urls":urls,"url":urls[0] if urls else ""});return

        if path == "/api/lead":
            try:
                req = json.loads(self._body().decode("utf-8") or "{}")
            except Exception:
                self._json({"error": "Некорректные данные"}, 400)
                return
            if not isinstance(req, dict):
                self._json({"error": "Некорректные данные"}, 400)
                return
            if str(req.get("website") or "").strip():
                self._json({"ok": True})
                return
            surname = re.sub(r"\s+", " ", str(req.get("surname") or "").strip())[:80]
            first_name = re.sub(r"\s+", " ", str(req.get("name") or "").strip())[:80]
            name = (surname + " " + first_name).strip()[:120]
            phone = re.sub(r"\s+", " ", str(req.get("phone") or "").strip())[:80]
            message = str(req.get("message") or "").strip()[:1000]
            page = str(req.get("page") or "/").strip()[:300]
            # Сохраняем всё, что клиент указал в форме, а не только пять полей.
            project_fields = (
                "city", "furniture_type", "contact_method", "source", "style", "color",
                "shape", "sections_count", "appliances", "facade", "countertop",
                "handle", "additional", "dimensions", "details", "notes", "photo_url",
            )
            extra = {key: str(req.get(key) or "").strip()[:200] for key in project_fields}
            files = req.get("attachments")
            if isinstance(files, list):
                extra["attachments"] = [
                    str(url)[:500] for url in files[:10] if str(url).startswith(("https://", "/media/site-images/"))
                ]
            extra["personal_data_consent"] = req.get("personal_data_consent") is True
            extra["personal_data_consent_at"] = datetime.now(timezone.utc).isoformat() if extra["personal_data_consent"] else ""
            digits = re.sub(r"\D", "", phone)
            if not extra.get("personal_data_consent"):
                self._json({"error": "Подтвердите согласие на обработку персональных данных"}, 400)
                return
            if not first_name:
                self._json({"error": "Укажите имя"}, 400)
                return
            if len(digits) < 7:
                self._json({"error": "Укажите номер телефона"}, 400)
                return
            if not message:
                self._json({"error": "Напишите, какую мебель вы хотите"}, 400)
                return
            lead = _add_lead(name, phone, message, page, self._ip(), extra, self.headers.get("User-Agent", ""))
            if not lead:
                self._json({"error": "Хранилище заявок временно недоступно"}, 503)
                return
            self._json({"ok": True, "id": lead["id"], "portal": _domain(load_data()).rstrip("/") + "/client/" + lead["client_token"]})
            return

        if path == "/admin/login":
            ip = self._ip()
            if _login_blocked(ip):
                self._send(200, ADMIN_LOGIN_HTML.replace("__ERROR__", '<div class="err">Слишком много попыток. Подождите 10 минут.</div>'),
                           "text/html; charset=utf-8")
                return
            p = parse_qs(self._body().decode("utf-8", "ignore"))
            login = (p.get("login") or [""])[0].strip(); pw=(p.get("password") or [""])[0]; code=(p.get("code") or [""])[0].strip()
            user,err=_auth_user(login,pw,code)
            if user:
                _login_note(ip,True); _audit("Вход",login,user.get("role")); self._redir("/admin",self._cookie(_new_session(user)))
            else:
                _login_note(ip,False); self._send(200,ADMIN_LOGIN_HTML.replace("__ERROR__",'<div class="err">'+_escape(err)+'</div>'),"text/html; charset=utf-8")
            return

        if path == "/admin/api/employees":
            u=_admin_user(self)
            if not _can(u,"employees_manage"):self._json({"error":"нет прав"},403);return
            try:req=json.loads(self._body().decode() or "{}")
            except Exception:req={}
            action=req.get("action");items=_employees()
            if action=="create":
                login=str(req.get("login") or "").strip();pw=str(req.get("password") or "");role=str(req.get("role") or "manager");name=str(req.get("name") or login).strip()
                if not re.match(r"^[A-Za-zА-Яа-я0-9_.-]{3,80}$",login) or login==ADMIN_LOGIN_ENV or len(pw)<6 or role not in ("manager","designer") or any(str(e.get("login"))==login for e in items):self._json({"error":"Проверьте логин, пароль минимум 6 символов и роль"},400);return
                allowed={"content_edit","leads_manage","projects_manage","analytics_view","media_manage"};perms=[x for x in (req.get("permissions") or []) if x in allowed]
                e={"id":uuid.uuid4().hex[:10],"login":login,"name":name,"role":role,"password_hash":_hash_password(pw),"permissions":perms,"disabled":False,"twofa_enabled":False,"twofa_secret":""};items.append(e);_save_employees(items);_audit("Создан сотрудник",u.get("login"),login);self._json({"ok":True});return
            if action=="update":
                e=next((x for x in items if str(x.get("id"))==str(req.get("id"))),None)
                if not e:self._json({"error":"сотрудник не найден"},404);return
                if "disabled" in req:e["disabled"]=bool(req["disabled"])
                if req.get("password"):
                    e["password_hash"] = _hash_password(req["password"])
                if req.get("password") or e.get("disabled"):
                    with _auth_lock:
                        _sessions.clear()
                if req.get("role") in ("manager","designer"):e["role"]=req["role"]
                if isinstance(req.get("permissions"),list):e["permissions"]=[x for x in req["permissions"] if x in {"content_edit","leads_manage","projects_manage","analytics_view","media_manage"}]
                _save_employees(items);self._json({"ok":True});return
            if action=="setup_2fa":
                e=next((x for x in items if str(x.get("id"))==str(req.get("id"))),None)
                if not e:self._json({"error":"сотрудник не найден"},404);return
                e["twofa_secret"]=_b32_secret();e["twofa_enabled"]=True;_save_employees(items);self._json({"ok":True,"secret":e["twofa_secret"],"login":e["login"],"enabled":True});return
            self._json({"error":"неизвестное действие"},400);return
        if path == "/admin/api/2fa":
            u=_admin_user(self)
            if not _can(u,"employees_manage"):self._json({"error":"нет прав"},403);return
            try:req=json.loads(self._body().decode() or "{}")
            except Exception:req={}
            x=_ensure_leader_2fa()
            if req.get("action")=="toggle":
                if req.get("enabled") and not _totp_ok(x.get("leader_secret"),req.get("code")): self._json({"error":"Неверный код 2FA"},400);return
                x["leader_enabled"]=bool(req.get("enabled"));_save_twofa(x)
            if req.get("action")=="regenerate":x["leader_secret"]=_b32_secret();x["leader_enabled"]=False;_save_twofa(x)
            self._json({"ok":True,"leader_enabled":bool(x.get("leader_enabled")),"secret":x.get("leader_secret")});return
        if path == "/admin/api/leads/delete":
            u=_admin_user(self)
            if not _can(u,"leads_manage"):
                self._json({"error":"нет прав"},403);return
            try:req=json.loads(self._body().decode("utf-8") or "{}")
            except Exception:req={}
            lead_id=str(req.get("id") or "").strip()
            if not lead_id:
                self._json({"error":"не указан номер заявки"},400);return
            deleted=_delete_lead(lead_id)
            if deleted is None:
                self._json({"error":"не удалось сохранить удаление в хранилище"},503);return
            if not deleted:
                self._json({"error":"заявка не найдена"},404);return
            _audit("Заявка удалена",u.get("login","администратор"),lead_id)
            self._json({"ok":True,"deleted":lead_id});return

        if path == "/admin/api/leads/update":
            u=_admin_user(self)
            if not _can(u,"leads_manage"):self._json({"error":"нет прав"},403);return
            try:req=json.loads(self._body().decode() or "{}")
            except Exception:req={}
            x=_set_lead(req.get("id"),req)
            if not x:self._json({"error":"заявка не найдена"},404);return
            self._json({"ok":True,"item":x});return
        if path == "/admin/api/save":
            if not _can(_admin_user(self),"content_edit"):
                self._json({"error":"нет прав"},403);return
            try:
                body = json.loads(self._body().decode("utf-8") or "{}")
            except Exception:
                self._json({"error": "bad json"}, 400)
                return
            if not isinstance(body, dict) or not body or ("data" in body and not isinstance(body["data"], dict)):
                self._json({"error": "not an object"}, 400)
                return
            if isinstance(body.get("data"), dict):
                payload, client_rev, force = body["data"], body.get("rev"), bool(body.get("force"))
            else:                       # старый формат: сразу объект данных
                payload, client_rev, force = body, None, True
            self._json(save_versioned(payload, client_rev, force, self._ip()))
            return

        if path == "/admin/api/leads/read":
            if not _can(_admin_user(self), "leads_manage"):
                self._json({"error": "no auth"}, 401)
                return
            try:
                req = json.loads(self._body().decode("utf-8") or "{}")
            except Exception:
                req = {}
            lead_id = req.get("id")
            if lead_id is None:
                _mark_lead(None, True)
                self._json({"ok": True})
            else:
                self._json({"ok": _mark_lead(str(lead_id), True)})
            return

        if path == "/admin/api/upload":
            if not self._admin():
                self._json({"error": "no auth"}, 401)
                return
            body = self._body()
            if not body:
                self._json({"error": "пустой файл"}, 400)
                return
            if len(body) > MAX_UPLOAD:
                self._json({"error": "файл больше 8 МБ"}, 413)
                return
            ctype = self.headers.get("Content-Type", "")
            blob, fname = None, "upload"
            if "multipart/form-data" in ctype:
                m = re.search(r"boundary=([^;]+)", ctype)
                if m:
                    fname, blob = _parse_multipart(body, m.group(1).strip().strip('"').encode())
            if not blob:
                blob, fname = body, "upload.jpg"
            mime = "image/jpeg"
            if blob[:8] == b"\x89PNG\r\n\x1a\n":
                mime = "image/png"
            elif blob[:6] in (b"GIF87a", b"GIF89a"):
                mime = "image/gif"
            elif blob[:4] == b"RIFF" and blob[8:12] == b"WEBP":
                mime = "image/webp"
            elif blob[:5] == b"<?xml" or blob[:4] == b"<svg":
                mime = "image/svg+xml"
            url = _storage_upload(fname, blob, mime)
            if url:
                self._json({"url": url, "storage": True, "bucket": BUCKET})
            else:
                self._json({"url": "data:{};base64,{}".format(mime, base64.b64encode(blob).decode("ascii")),
                            "storage": False, "warning": "Storage недоступен — картинка сохранена как data-URL"})
            return

        if path == "/admin/api/ai":
            if not self._admin():
                self._json({"error": "no auth"}, 401)
                return
            try:
                req = json.loads(self._body().decode("utf-8") or "{}")
            except Exception:
                req = {}
            task = str(req.get("task") or "improve")
            value = str(req.get("value") or "")
            system, user = _ai_ask(load_data(), task, req.get("path"), value)
            text, provider, err = _ai_generate(system, user, 700)
            if text:
                self._json({"text": text, "provider": provider})
            else:
                self._json({"error": err or "AI недоступен"}, 200)
            return

        self._json({"error": "not found"}, 404)

    # ---------- помощники ----------
    def _route_img(self):
        qs = parse_qs(self.path.split("?", 1)[1] if "?" in self.path else "")
        u = (qs.get("u") or [""])[0]
        if not u:
            self._send(404, "no url")
            return
        try:
            url = base64.urlsafe_b64decode(u + "=" * (-len(u) % 4)).decode("utf-8")
        except Exception:
            self._send(400, "bad")
            return
        host = urllib.parse.urlparse(url).hostname or ""
        if not url.startswith("https://") or not (host == "vkuserphoto.ru" or host.endswith(".vkuserphoto.ru")):
            self._send(403, "forbidden")
            return
        if not IMG_PROXY:
            self._redir(url)
            return
        blob, ct = _fetch_image(url)
        if blob is None:
            self._redir(url)
            return
        self._send(200, blob, ct, "public, max-age=604800", gzip_ok=False)

    def _route_favicon(self, path):
        """Все legacy favicon URL перенаправляются на единый логотип бренда."""
        self._redir("https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/logo/logo-256.jpg")

    def _serve_static(self, path):
        rel = urllib.parse.unquote(path).lstrip("/")
        if not rel or rel.startswith(".") or ".." in rel.split("/") or rel in STATIC_BLOCK:
            return False
        ext = os.path.splitext(rel)[1].lower()
        if ext not in STATIC_EXT or ext == ".json":
            return False
        fp = os.path.join(ROOT, *rel.split("/"))
        if not os.path.isfile(fp):
            return False
        try:
            with open(fp, "rb") as f:
                blob = f.read()
        except Exception:
            return False
        cache = "no-cache" if ext in (".css", ".js") else "public, max-age=86400"
        self._send(200, blob, MIME.get(ext, "application/octet-stream"), cache, gzip_ok=ext in (".css", ".js", ".svg"))
        return True

    def _status_payload(self):
        data = load_data()
        counts = {}
        for key in ("works", "reviews", "services", "process", "guarantees", "cities"):
            items = (data.get(key) or {}).get("items")
            counts[key] = len(items) if isinstance(items, list) else 0
        sm = build_sitemap(data)
        meta = _meta_of(data)
        # Проверяем Storage при первом открытии статуса, чтобы показать причину ошибки, а не общий флаг.
        if not _bucket_state["checked"].get(BUCKET):
            _bucket_ensure(BUCKET)
        backups = 0
        return {
            "rev": meta["rev"], "at": meta["at"], "backups": backups,
            "db_read": bool(_db_state.get("read")),
            "db_write": _db_state.get("write"),
            "github": {"configured": bool(GITHUB_TOKEN and GITHUB_SYNC), "last_ok": _db_state.get("github")},
            "storage": bool(_bucket_state["ok"].get(BUCKET)) if _bucket_state["checked"].get(BUCKET) else None,
            "storage_reason": _bucket_state["reason"].get(BUCKET, "Проверка Storage ещё не выполнялась"),
            "bucket": BUCKET,
            "ai": {"yandex": bool(YANDEX_API_KEY and FOLDER_ID), "gigachat": bool(GIGACHAT_AUTH_KEY)},
            "counts": counts,
            "size": len(json.dumps(data, ensure_ascii=False).encode("utf-8")),
            "domain": _domain(data),
            "sitemap_urls": sm.count("<url>"),
            "sitemap_images": sm.count("<image:image>"),
        }

    def log_message(self, fmt, *args):
        if os.environ.get("VERBOSE"):
            print("[http] " + (fmt % args), flush=True)


# ============================================================
#  ЗАПУСК
# ============================================================
def main():
    print("BOOT: Кухни Островский CMS", flush=True)
    print("BOOT: PORT = {}".format(PORT), flush=True)
    print("BOOT: DOMAIN = {} ({})".format(_domain(), _host()), flush=True)
    print("BOOT: Supabase = {} / таблица {}".format(SUPABASE_URL or "НЕ ЗАДАН", DATA_TABLE), flush=True)
    print("BOOT: Storage bucket = {}".format(BUCKET), flush=True)
    print("BOOT: AI = yandex:{} gigachat:{}".format(bool(YANDEX_API_KEY and FOLDER_ID), bool(GIGACHAT_AUTH_KEY)), flush=True)
    if not os.environ.get("SUPABASE_SERVICE_KEY"):
        print("BOOT: ВНИМАНИЕ! SUPABASE_SERVICE_KEY не задана — задайте её в переменных хостинга!", flush=True)
    print("BOOT: встроенный шаблон сайта загружен ({} байт)".format(len(PAGE.encode("utf-8"))), flush=True)
    print("BOOT: встроенные шаблоны админки загружены", flush=True)
    _prime_cache()
    print("BOOT: локальный кэш готов — сервер стартует без ожидания Supabase", flush=True)
    threading.Thread(target=_bg_refresh, name="supabase-bootstrap", daemon=True).start()
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()


if __name__ == "__main__":
    main()