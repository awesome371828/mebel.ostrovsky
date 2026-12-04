# -*- coding: utf-8 -*-
"""
mebel.py — «Кухни Островский»: сайт + админка (CMS) на Supabase + AI-помощник.

Как это работает
----------------
1. site_template.py — HTML/CSS/JS-шаблон публичного сайта (PAGE).
2. admin_templates.py — отдельные шаблоны админки и страницы входа.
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
from datetime import date, datetime, timezone
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

# ============================================================
#  КОНФИГ
# ============================================================
PORT = int(os.environ.get("PORT", "8080"))
DOMAIN = "https://www.кухниостровский.рф"  # единый канонический домен сайта
ROOT = os.path.dirname(os.path.abspath(__file__))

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
 'design': {'bg': '#f4f1ea',
            'gold': '#4f9eaa',
            'gold_soft': '#d9ecee',
            'gold_deep': '#327987',
            'text': '#292a28',
            'muted': '#6e706d',
            'fonts_url': 'https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap',
            'custom_css': '', 'radius': '24px', 'container': '1180px'},
 'brand': {'vk': 'https://vk.com/mebel.ostrovsky',
           'sub': 'Ростов · Батайск · Азов',
           'name': 'Кухни Островский',
           'phone': '+7 (950) 846-53-97',
           'logo_url': 'https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/logo/logo-256.jpg',
           'telegram': 'https://t.me/fanny161',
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
                     {'prefix': '', 'num': '5', 'suffix': '', 'decimal': '1', 'label': 'средняя оценка клиентов'},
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
             'text': 'Позвоните или напишите в Telegram или MAX. Обсудим вашу задачу, ответим на вопросы и договоримся о '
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
           'more_href': 'https://vk.com/mebel.ostrovsky'},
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
             'more_href': 'https://vk.com/mebel.ostrovsky'},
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
                         'href': 'https://vk.com/mebel.ostrovsky',
                         'icon': 'M14 19c-6 0-9.5-4.5-9.7-12h3c.1 5 2.5 8 4.3 8.8V7h3v5c1.8-.2 3.6-2.6 4.2-5h3c-.6 3.4-2.8 5.8-4.6 6.6 '
                                 '1.8.9 4.6 3.6 5.4 8.4h-3.4c-.6-2.5-2.4-4.4-4.3-4.9V19H14z'},
                        {'label': 'MAX',
                         'value': 'по номеру +7 (950) 846-53-97',
                         'href': 'https://t.me/fanny161',
                         'icon': '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 3.6-6 8-6s8 2 8 6"/>'
                                 '6.4c.4-.3-.1-.5-.6-.2L6.7 13.4l-4.6-1.4c-1-.3-1-1 .2-1.5l18-6.9c.8-.3 1.6.2 1.6 1z'},
                        {'label': 'Сообщения VK',
                         'value': 'личные сообщения сообщества',
                         'href': 'https://vk.com/mebel.ostrovsky',
                         'icon': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 3"/>'}],
              'buttons': [{'label': 'Позвонить',
                           'href': 'tel:+79508465397',
                           'cls': 'c-call',
                           'external': False,
                           'icon': 'M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 '
                                   '0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 2 .7 2.9a2 2 0 0 1-.4 2.1L8.1 10a16 16 0 0 0 6 6l1.3-1.3a2 2 '
                                   '0 0 1 2.1-.4c.9.3 1.9.6 2.9.7a2 2 0 0 1 1.6 2z'},
                          {'label': 'Написать в Telegram',
                           'href': 'https://t.me/fanny161',
                           'cls': 'c-tg',
                           'external': True,
                           'icon': 'M21.9 4.6L18.8 19c-.2 1-.8 1.3-1.7.8l-4.7-3.5-2.3 2.2c-.3.3-.5.5-1 .5l.4-4.8L18 '
                                   '6.4c.4-.3-.1-.5-.6-.2L6.7 13.4l-4.6-1.4c-1-.3-1-1 .2-1.5l18-6.9c.8-.3 1.6.2 1.6 1z'},
                          {'label': 'Написать в MAX',
                           'href': 'https://max.ru/',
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
                        {'label': 'Telegram',
                         'href': 'https://t.me/fanny161',
                         'icon': 'M21.9 4.6L18.8 19c-.2 1-.8 1.3-1.7.8l-4.7-3.5-2.3 2.2c-.3.3-.5.5-1 .5l.4-4.8L18 '
                                 '6.4c.4-.3-.1-.5-.6-.2L6.7 13.4l-4.6-1.4c-1-.3-1-1 .2-1.5l18-6.9c.8-.3 1.6.2 1.6 1z'},
                        {'label': 'ВКонтакте',
                         'href': 'https://vk.com/mebel.ostrovsky',
                         'icon': 'M14 19c-6 0-9.5-4.5-9.7-12h3c.1 5 2.5 8 4.3 8.8V7h3v5c1.8-.2 3.6-2.6 4.2-5h3c-.6 3.4-2.8 5.8-4.6 6.6 '
                                 '1.8.9 4.6 3.6 5.4 8.4h-3.4c-.6-2.5-2.4-4.4-4.3-4.9V19H14z'},
                        {'label': 'MAX', 'href': 'https://max.ru/', 'icon': 'M12 3a9 9 0 1 0 8.5 6h-3.2a6 6 0 1 1-1.7-2.1L13 9.5h8V2l-2.2 2.2A8.9 8.9 0 0 0 12 3z'}]},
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

from site_template import PAGE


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


def _normalize_context(data):
    """Готовит данные к рендеру: иконки, год, домен."""
    ctx = _json_clone(data)

    def fix_icons(items):
        if isinstance(items, list):
            for it in items:
                if isinstance(it, dict):
                    label = str(it.get("label") or it.get("name") or "").strip().lower()
                    href = str(it.get("href") or "").strip().lower()
                    if "telegram" in label or href.startswith(("https://t.me/", "http://t.me/")):
                        it["icon_svg"] = '<img class="telegram-mark" src="https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRnYrpwLTmU4XedNUe02vv2k5g0wXHmUPtUGZ6VnBvIng&amp;s=10" alt="" width="22" height="22" loading="lazy" decoding="async">'
                    elif "max" in label or href.startswith(("https://max.ru", "http://max.ru")):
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
    """Возвращает (data|None, ok). ok=False — сеть/ошибка, кэш не трогаем."""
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
    with _bucket_lock:
        if _bucket_state["checked"].get(name):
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
    url = "{}/storage/v1/object/{}/{}".format(SUPABASE_URL, bucket, name)
    st, js, body = _http("GET", url, headers=_sb_headers(), timeout=timeout)
    return body if st == 200 else None


def _storage_list_bucket(bucket, limit=200):
    if not _bucket_ensure(bucket, public=False):
        return []
    url = "{}/storage/v1/object/list/{}".format(SUPABASE_URL, bucket)
    payload = {"prefix": "", "limit": limit, "offset": 0, "sortBy": {"column": "name", "order": "desc"}}
    st, js, body = _http("POST", url, payload=payload, headers=_sb_headers(), timeout=20)
    if st == 200 and isinstance(js, list):
        return [it for it in js if isinstance(it, dict) and it.get("id") and it.get("name")]
    return []


def _storage_delete(bucket, names):
    if not names:
        return False
    url = "{}/storage/v1/object/{}".format(SUPABASE_URL, bucket)
    st, js, body = _http("DELETE", url, payload={"prefixes": list(names)}, headers=_sb_headers(), timeout=20)
    return 200 <= st < 300


def _storage_public_url(name):
    return "{}/storage/v1/object/public/{}/{}".format(SUPABASE_URL, BUCKET, name)


def _lead_upload_fast(filename, blob, mime):
    """Быстрая загрузка вложения заявки. При недоступном Supabase не держит форму 45 секунд: сохраняет локальный резерв."""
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


def _private_json_get(filename, default):
    path = _private_local_path(filename)
    try:
        if os.path.isfile(path):
            with open(path, "r", encoding="utf-8") as f:
                obj = json.load(f)
            with _private_cache_lock:
                _private_cache[filename] = _json_clone(obj)
            return obj
    except Exception as e:
        print("[private-json] local read {}: {}".format(filename, e), flush=True)
    with _private_cache_lock:
        if filename in _private_cache:
            return _json_clone(_private_cache[filename])
    # Никогда не заставляем страницу ждать облако. Если локальной копии нет,
    # отдаём default мгновенно, а Storage подтягиваем в фоне.
    with _private_cache_lock:
        key = "__loading__" + filename
        if not _private_cache.get(key):
            _private_cache[key] = True
            def preload():
                try:
                    blob = _storage_get(BACKUP_BUCKET, filename, timeout=4)
                    if blob:
                        obj = json.loads(blob.decode("utf-8"))
                        with _private_cache_lock:
                            _private_cache[filename] = _json_clone(obj)
                        try:
                            tmp = path + ".tmp"
                            with open(tmp, "w", encoding="utf-8") as f:
                                json.dump(obj, f, ensure_ascii=False, indent=1)
                            os.replace(tmp, path)
                        except Exception:
                            pass
                except Exception as e:
                    print("[private-json] cloud preload {}: {}".format(filename, e), flush=True)
                finally:
                    with _private_cache_lock:
                        _private_cache.pop(key, None)
            threading.Thread(target=preload, name="private-json-preload", daemon=True).start()
    return _json_clone(default)


def _private_cloud_put_async(filename, blob):
    def worker():
        with _private_cloud_lock:
            try:
                _storage_put(BACKUP_BUCKET, filename, blob, "application/json", upsert=True)
            except Exception as e:
                print("[private-json] cloud write {}: {}".format(filename, e), flush=True)
    threading.Thread(target=worker, name="private-json-sync", daemon=True).start()


def _private_json_put(filename, obj):
    try:
        blob = json.dumps(obj, ensure_ascii=False, indent=1).encode("utf-8")
        path = _private_local_path(filename)
        tmp = path + ".tmp"
        with open(tmp, "wb") as f:
            f.write(blob)
        os.replace(tmp, path)
        with _private_cache_lock:
            _private_cache[filename] = _json_clone(obj)
        _private_cloud_put_async(filename, blob)
        return True
    except Exception as e:
        print("[private-json] write {}: {}".format(filename, e), flush=True)
        return False


def _load_leads():
    obj = _private_json_get(LEADS_FILE, [])
    return obj if isinstance(obj, list) else []


def _save_leads(items):
    return _private_json_put(LEADS_FILE, items[-500:])


def _add_lead(name, phone, message, page, ip="", extra=None):
    now = time.strftime("%Y-%m-%dT%H:%M:%S")
    ip_hash = hashlib.sha256((ip + "::" + (_session_secret().hex()[:16])).encode("utf-8")).hexdigest()[:16] if ip else ""
    extra = extra if isinstance(extra, dict) else {}
    item = {
        "id": uuid.uuid4().hex[:12], "client_token": secrets.token_urlsafe(18), "at": now, "name": name[:120],
        "phone": phone[:80], "message": message[:1000], "page": page[:300],
        "ip_hash": ip_hash, "read": False,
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
    if hmac.compare_digest(str(login).encode("utf-8"),str(ADMIN_LOGIN_ENV).encode("utf-8")) and hmac.compare_digest(str(password).encode("utf-8"),str(ADMIN_PASSWORD_ENV).encode("utf-8")):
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
    body,_,sig=token.rpartition(".")
    try:
        payload=base64.urlsafe_b64decode(body+"="*(-len(body)%4)).decode(); good=hmac.new(_session_secret(),payload.encode(),hashlib.sha256).hexdigest()[:32]
        if not hmac.compare_digest(good,sig):return None
        a=payload.split("|")
        if len(a)==2: login,role,exp=ADMIN_LOGIN_ENV,"leader",int(a[1])
        else: login,role,exp=a[0],a[1],int(a[2])
        if exp<=time.time():return None
        if login==ADMIN_LOGIN_ENV:return {"login":login,"role":"leader","name":"Руководитель","permissions":["*"]}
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


def _session_secret():
    """Ключ подписи сессии: не меняется между перезапусками/деплоями,
    поэтому вход в админку сохраняется на устройстве."""
    raw = "mebel-cms::{}::{}::{}".format(ADMIN_LOGIN_ENV, ADMIN_PASSWORD_ENV, (SUPABASE_SERVICE or "")[:32])
    return hashlib.sha256(raw.encode("utf-8")).digest()


def _new_session(user=None):
    user=user or {"login":ADMIN_LOGIN_ENV,"role":"leader"}; exp=int(time.time())+SESSION_TTL; payload="{}|{}|{}".format(str(user.get("login") or ADMIN_LOGIN_ENV).replace("|",""),str(user.get("role") or "manager").replace("|",""),exp); sig=hmac.new(_session_secret(),payload.encode(),hashlib.sha256).hexdigest()[:32]; return base64.urlsafe_b64encode(payload.encode()).decode().rstrip("=")+"."+sig

def _check_session(token): return _session_identity(token) is not None

def _drop_session(token):
    """Подписанную метку на сервере не храним — выход просто стирает cookie."""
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
            data = embedded if embedded_rev > db_rev else db_data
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


def _backup_save(data, rev, keep=40):
    """Копия текущего содержимого в приватный бакет перед перезаписью."""
    try:
        name = "rev-{:05d}-{}.json".format(int(rev), time.strftime("%Y-%m-%d_%H-%M-%S"))
        blob = json.dumps(data, ensure_ascii=False, indent=1).encode("utf-8")
        saved = _storage_put(BACKUP_BUCKET, name, blob, "application/json")
        items = _storage_list_bucket(BACKUP_BUCKET, 200)
        if len(items) > keep:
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
            snapshot = json.dumps(payload, ensure_ascii=False, sort_keys=True, indent=1)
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


def save_versioned(data, client_rev=None, force=False, who=""):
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
    with _data_lock:
        _data_cache = _merge_deep(DEFAULT_DATA, _migrate(new)); _cache_ts = time.time(); _bump_data_sig()
    ok = _save_to_supabase(new)
    _db_state["write"] = ok
    _audit("Сохранение контента", who, "rev {} → {}".format(cur_rev, cur_rev + 1))
    github_queued = _github_sync_snapshot_async(new)
    if not ok:
        return {"ok": True, "rev": cur_rev + 1, "verified": False, "backup": backup,
                "github_sync": "queued" if github_queued else "not_configured",
                "warning": "Supabase временно недоступен; изменения применены на текущем сервере и отправлены на GitHub."}
    verified = False
    check, ok_read = _fetch_from_supabase(timeout=4)
    if ok_read and isinstance(check, dict):
        stored = _merge_deep(DEFAULT_DATA, _migrate(check))
        verified = (_meta_of(check)["rev"] == cur_rev + 1)
    else:
        stored = new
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
        with urllib.request.urlopen(req, timeout=IMG_TIMEOUT) as resp:
            data = resp.read()
            ct = resp.headers.get("Content-Type", "image/jpeg")
        if data:
            with _img_lock:
                if len(_img_cache) > 400:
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


def _inject_site_ui(html, data):
    """Добавляет только короткую заставку первого входа. Форма заявки живёт отдельным блоком в PAGE."""
    anim = data.get("animations") or {}
    enabled = bool(anim.get("enabled", True))
    loader_enabled = enabled and bool(anim.get("loader", True))
    brand = data.get("brand") or {}
    seo = data.get("seo") or {}
    name = _escape(str(brand.get("name") or "Кухни Островский"))
    logo = _escape(str(seo.get("favicon_url") or brand.get("logo_url") or "/favicon-192x192.png"))
    if loader_enabled and 'id="ostSiteLoader"' not in html:
        loader = """<style id="ostLoaderStyles">
html{scrollbar-gutter:stable;overscroll-behavior-x:none}body{overflow-x:clip}img{content-visibility:auto}#ostSiteLoader{position:fixed;inset:0;z-index:100000;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px;background:radial-gradient(circle at 50% 42%,rgba(236,207,160,.16),transparent 27%),radial-gradient(circle at 20% 80%,rgba(163,124,63,.15),transparent 35%),linear-gradient(135deg,#100d09,#070605 58%,#161007);transition:opacity .5s cubic-bezier(.22,.61,.36,1),visibility .5s ease}
#ostSiteLoader img{width:76px;height:76px;object-fit:cover;border-radius:22px;border:1px solid rgba(236,207,160,.35);box-shadow:0 0 45px rgba(236,207,160,.18),0 18px 45px -25px #000;animation:loaderLogoPop .9s cubic-bezier(.34,1.56,.64,1) both}
.ostLoaderName{font:600 23px/1 Georgia,serif;letter-spacing:.8px;color:#f8efe0;animation:loaderTextIn .7s ease .12s both}.ostLoaderLine{width:80px;height:1px;background:linear-gradient(90deg,transparent,#ecd09c,transparent);opacity:.7;animation:loaderLine 1s ease .25s both}
#ostSiteLoader.done{opacity:0;visibility:hidden;pointer-events:none}
@keyframes loaderLogoPop{from{opacity:0;transform:scale(.7) translateY(12px)}to{opacity:1;transform:none}}
@keyframes loaderTextIn{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
@keyframes loaderLine{from{width:0;opacity:0}to{width:80px;opacity:.7}}
</style>"""
        html = html.replace("</head>", loader + "</head>", 1)
        html = html.replace("</body>", '<div id="ostSiteLoader"><img src="' + logo + '" alt=""><div class="ostLoaderName">' + name + '</div><div class="ostLoaderLine"></div></div><script>(function(){var l=document.getElementById("ostSiteLoader");if(!l)return;var seen=false;try{seen=sessionStorage.getItem("ostLoaderSeen")==="1"}catch(e){}if(seen){l.remove();return}try{sessionStorage.setItem("ostLoaderSeen","1")}catch(e){}window.addEventListener("load",function(){setTimeout(function(){l.classList.add("done");setTimeout(function(){l.remove()},560)},260)});setTimeout(function(){l.classList.add("done")},1400)})();</script></body>', 1)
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
    return _inject_site_ui(html,data)

def _maintenance_page(status):
    title=_escape(str(status.get("title") or "Мы скоро вернёмся"))
    message=_escape(str(status.get("message") or "На сайте идут плановые технические работы. Мы обновляем сервис, чтобы он работал ещё удобнее. Пожалуйста, зайдите немного позже."))
    eta=_escape(str(status.get("eta") or "")); contact=_escape(str(status.get("contact") or "+7 (950) 846-53-97"))
    paragraphs="".join("<p>"+line.strip()+"</p>" for line in message.splitlines() if line.strip())
    logo=_escape(str(favicon_source() or "/favicon.svg"))
    return """<!doctype html><html lang='ru'><head><meta charset='utf-8'><link rel="icon" type="image/jpeg" sizes="256x256" href="https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/logo/logo-256.jpg"><meta name='viewport' content='width=device-width,initial-scale=1'><meta name='robots' content='noindex,nofollow'><title>"""+title+" — Кухни Островский</title><style>*{box-sizing:border-box}body{margin:0;min-height:100vh;display:grid;place-items:center;padding:24px;background:radial-gradient(ellipse at 20% 0,rgba(212,175,106,.17),transparent 40%),radial-gradient(ellipse at 100% 100%,rgba(98,125,119,.12),transparent 42%),#0c0a07;color:#f5efe3;font:16px/1.8 system-ui,-apple-system,Segoe UI,sans-serif}.wrap{width:min(760px,100%)}.brand{color:#d9bd87;font-size:12px;letter-spacing:.2em;text-transform:uppercase}.card{margin-top:18px;padding:clamp(24px,6vw,56px);border:1px solid rgba(236,207,160,.24);border-radius:30px;background:linear-gradient(145deg,rgba(35,29,20,.9),rgba(13,12,10,.96));box-shadow:0 28px 80px #0008,inset 0 1px 0 #ffffff0b}.orb{width:66px;height:66px;border-radius:23px;display:grid;place-items:center;background:linear-gradient(145deg,#f5e6c8,#b78c4c);box-shadow:inset 0 1px 0 #fff9,0 12px 34px #d4af6a20;border:1px solid #fff3;overflow:hidden}.orb img{width:100%;height:100%;object-fit:contain;padding:7px;border-radius:inherit}.eyebrow{color:#c7b18b;font-size:11px;letter-spacing:.18em;text-transform:uppercase;margin:24px 0 6px}h1{font:600 clamp(34px,7vw,58px)/1.03 Georgia,serif;margin:0 0 20px;letter-spacing:-.02em}p{color:#c9bdab;margin:12px 0}.meta{margin-top:24px;padding:18px;border:1px solid #ecd09c24;border-radius:18px;background:#ffffff05;color:#c9bdab}.meta strong{color:#f5efe3}.contact{display:inline-flex;margin-top:22px;padding:12px 18px;border:1px solid #ecd09c66;border-radius:999px;color:#f2d9a6;text-decoration:none;transition:background .2s,transform .2s}.contact:hover{background:#ecd09c12;transform:translateY(-1px)}@media(prefers-reduced-motion:reduce){*{transition:none!important}}@media(max-width:480px){body{padding:15px}.card{border-radius:23px}}</style></head><body><main class='wrap'><div class='brand'>Кухни Островский · Ростов · Батайск · Азов</div><section class='card'><div class='orb'><img src='"""+logo+"""' alt='Логотип Кухни Островский'></div><div class='eyebrow'>Техническое обслуживание</div><h1>"""+title+"</h1>"+paragraphs+"<div class='meta'>"+("<p><strong>Ориентировочное возвращение:</strong> "+eta+"</p>" if eta else "")+"<p>По срочным вопросам можно связаться с мастерской.</p></div><a class='contact' href='tel:+79508465397'>Связаться: "+contact+"</a></section></main></body></html>"


def _notice_inject(html, notice):
    """Встраивает уведомление внутрь фиксированной шапки — оно не исчезает при прокрутке."""
    if not isinstance(notice, dict) or not notice.get("enabled"):
        return html
    title = _escape(str(notice.get("title") or "Возможны временные сбои"))
    msg = _escape(str(notice.get("message") or "На сайте выполняются технические работы. Некоторые функции могут временно работать нестабильно."))
    banner = ("<aside class='site-maintenance-notice' role='status' aria-live='polite'>"
        "<span class='site-notice-dot' aria-hidden='true'></span><span class='site-notice-copy'><strong>" + title + "</strong><span>" + msg + "</span></span></aside>"
        "<style>.site-maintenance-notice{position:relative;z-index:2;flex:0 0 100%;width:100%;display:flex;align-items:center;justify-content:center;gap:12px;margin:7px 0 0;padding:10px 18px;border:1px solid rgba(226,194,135,.22);border-radius:16px;background:linear-gradient(105deg,rgba(226,194,135,.095),rgba(255,255,255,.025) 48%,rgba(226,194,135,.06));box-shadow:inset 0 1px 0 rgba(255,255,255,.055),0 8px 28px -22px #000;color:#f3e7d2;font:12px/1.5 system-ui,-apple-system,Segoe UI,sans-serif;text-align:left;backdrop-filter:blur(12px)}.site-notice-dot{width:8px;height:8px;flex:0 0 8px;border-radius:50%;background:#e5bd70;box-shadow:0 0 0 4px rgba(229,189,112,.1)}.site-notice-copy{display:grid;gap:2px;min-width:0}.site-notice-copy strong{font-size:12px;font-weight:700;letter-spacing:.02em}.site-notice-copy>span{color:#c7bdaf;font-size:12px;overflow-wrap:anywhere}@media(max-width:700px){.site-maintenance-notice{justify-content:flex-start;margin-top:8px;padding:9px 12px;border-radius:13px}.site-notice-copy>span{font-size:11px}}@media(prefers-reduced-motion:reduce){.site-maintenance-notice{backdrop-filter:none}}</style>")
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
        "background_color": design.get("bg", "#0e0c09"),
        "theme_color": design.get("bg", "#0e0c09"),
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
.code{font-family:Georgia,serif;font-size:clamp(80px,18vw,160px);line-height:1;background:linear-gradient(135deg,%(gold_soft)s,%(gold)s 55%%,%(gold_deep)s);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;filter:drop-shadow(0 8px 26px rgba(212,175,106,.35))}
h1{font-family:Georgia,serif;font-size:clamp(24px,5vw,34px);color:#fff;margin:14px 0 10px;letter-spacing:.4px}
p{color:%(muted)s;font-size:15px;line-height:1.7;margin-bottom:28px}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:10px;padding:15px 30px;border-radius:14px;background:linear-gradient(135deg,%(gold_soft)s,%(gold)s 55%%,%(gold_deep)s);color:#17120b;font-weight:700;font-size:13px;letter-spacing:1.2px;text-transform:uppercase;text-decoration:none;box-shadow:0 18px 44px rgba(212,175,106,.28);transition:.3s}
.btn:hover{transform:translateY(-3px)}
.contacts{margin-top:30px;color:%(muted)s;font-size:13.5px;line-height:1.9}
.contacts a{color:%(gold_soft)s;text-decoration:none}
</style>


</head>
<body class="error-page">
<div class="card">
  <div class="code">404</div>
  <h1>%(title)s</h1>
  <p>%(text)s</p>
  <a class="btn" href="/">%(button)s</a>
  <div class="contacts">%(contacts)s</div>
</div>{{/if}}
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
        <h2>Сведения о предпринимателе</h2><p><b>Форма деятельности:</b> индивидуальный предприниматель (ИП).</p><p><b>ОГРНИП:</b> 324619600063820.</p><p><b>ИНН:</b> 110106046808.</p><p><b>Дата государственной регистрации:</b> 20 марта 2024 года.</p><p><b>Адрес регистрации:</b> Ростовская область, город Батайск.</p><p><b>Регистрирующий орган:</b> Межрайонная инспекция Федеральной налоговой службы № 26 по Ростовской области.</p><p><b>Налоговый орган по месту учёта:</b> Межрайонная инспекция ФНС России № 11 по Ростовской области.</p><h2>Связь по вопросам заказа</h2><p>Телефон: <a href="tel:+79508465397">{phone}</a>.</p><p>Telegram: <a href="https://t.me/fanny161" target="_blank" rel="noopener noreferrer">t.me/fanny161</a>.</p><p>Сайт: <a href="{domain}/">{domain}</a>.</p><p><a href="https://www.rusprofile.ru/ip/324619600063820" target="_blank" rel="noopener noreferrer">Посмотреть на официальном сайте</a></p>'''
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
<style>'''+'''*{box-sizing:border-box}body{margin:0}.legal-page{min-height:100vh;background:radial-gradient(ellipse at 80% 0,rgba(212,175,106,.12),transparent 42%),#0e0c09;color:#f5efe3;padding:34px 18px 70px;font:15px/1.75 system-ui,-apple-system,Segoe UI,sans-serif}.legal-wrap{max-width:900px;margin:0 auto}.legal-top{display:flex;justify-content:space-between;gap:18px;align-items:center;margin-bottom:38px}.legal-top a,.legal-page a{color:#eccfa0}.legal-card{padding:clamp(22px,5vw,52px);border:1px solid rgba(236,207,160,.22);border-radius:22px;background:linear-gradient(145deg,rgba(31,25,17,.9),rgba(13,12,10,.96));box-shadow:0 24px 80px rgba(0,0,0,.22)}.legal-card h1,.legal-card h2{font-family:Georgia,serif;line-height:1.12}.legal-card h1{font-size:clamp(34px,5vw,54px);margin:0 0 20px}.legal-card h2{font-size:25px;margin:30px 0 8px}.legal-card p,.legal-card li{color:#c9bdab}.legal-sections{display:grid;gap:14px;margin-top:26px}.legal-section{display:grid;grid-template-columns:48px minmax(0,1fr);gap:18px;padding:22px 24px;border:1px solid rgba(236,207,160,.15);border-radius:18px;background:linear-gradient(135deg,rgba(236,207,160,.055),rgba(255,255,255,.012));box-shadow:inset 0 1px 0 rgba(255,255,255,.025)}.legal-section p{margin:0;line-height:1.9}.legal-index{display:grid;place-items:center;width:42px;height:42px;border-radius:14px;border:1px solid rgba(236,207,160,.25);background:rgba(236,207,160,.08);color:#eccfa0;font-size:12px;font-weight:800}.legal-profile a{display:inline-block;margin-top:8px}.legal-profile span{display:block;color:#c9bdab;margin-top:4px}@media(max-width:600px){.legal-section{grid-template-columns:1fr;padding:17px;gap:10px}.legal-index{width:34px;height:34px}}.legal-profile{display:flex;align-items:center;gap:20px;margin:0 0 28px}.legal-profile img{width:96px;height:96px;object-fit:cover;border-radius:50%;border:2px solid #d4af6a;box-shadow:0 0 0 7px rgba(212,175,106,.1)}.legal-profile strong{display:block;font-size:18px}.legal-note{font-size:12px;color:#a99e8c!important;border-top:1px solid rgba(236,207,160,.14);padding-top:18px;margin-top:28px}@media(max-width:600px){.legal-top{align-items:flex-start;flex-direction:column}.legal-profile{align-items:flex-start}.legal-profile img{width:76px;height:76px}}</style>
</head><body><main class="legal-page"><div class="legal-wrap"><nav class="legal-top"><a href="/">← На главную</a><span>Кухни Островский · Ростов · Батайск · Азов</span></nav><article class="legal-card"><h1>'''+_escape(title)+'''</h1>'''+body+'''</article></div></main></body></html>'''


def build_404(data):
    p = data.get("page404") or {}
    brand = data.get("brand") or {}
    design = data.get("design") or {}
    rows = []
    if brand.get("phone"):
        rows.append('\u260e <a href="tel:%s">%s</a>' % (_escape(brand.get("phone_raw", "")), _escape(brand["phone"])))
    links = []
    if brand.get("telegram"):
        links.append('<a href="%s" target="_blank" rel="noopener">Telegram</a>' % _escape(brand["telegram"]))
    if brand.get("vk"):
        links.append('<a href="%s" target="_blank" rel="noopener">ВКонтакте</a>' % _escape(brand["vk"]))
    if links:
        rows.append(' \u00b7 '.join(links))
    return PAGE_404_TPL % {
        "title": _escape(p.get("title") or "Такой страницы нет"),
        "text": _escape(p.get("text") or "Возможно, ссылка устарела или адрес введён с ошибкой."),
        "button": _escape(p.get("button") or "На главную"),
        "brand": _escape(brand.get("name") or "Кухни Островский"),
        "bg": _escape(design.get("bg") or "#0e0c09"),
        "text_color": _escape(design.get("text") or "#f5efe3"),
        "muted": _escape(design.get("muted") or "#b9ad9a"),
        "gold": _escape(design.get("gold") or "#d4af6a"),
        "gold_soft": _escape(design.get("gold_soft") or "#eccfa0"),
        "gold_deep": _escape(design.get("gold_deep") or "#a37c3f"),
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
DEFAULT_DATA.setdefault("legal_pages", {
    "privacy": {"title": "Политика конфиденциальности", "body": "Настоящая политика описывает, как индивидуальный предприниматель Островский Роман Геннадьевич (ОГРНИП 324619600063820, ИНН 110106046808) обрабатывает данные посетителей сайта кухниостровский.рф, когда они отправляют заявку или связываются с мастерской.\n\nОператор: Островский Роман Геннадьевич, индивидуальный предприниматель. Адрес регистрации по предоставленным сведениям: Ростовская область, город Батайск. Телефон для обращений: +7 (950) 846-53-97.\n\nМогут обрабатываться имя и фамилия, номер телефона, текст заявки, выбранный город, тип мебели, предпочтительный способ связи и технические сведения, необходимые для работы сайта и защиты от злоупотреблений.\n\nДанные используются для обработки обращений, обратной связи, безопасности сайта и устранения технических ошибок. Доступ к заявкам ограничивается уполномоченными пользователями админ-панели. Для работы сайта могут использоваться хостинг, база данных и файловое хранилище.\n\nДанные хранятся столько, сколько необходимо для ответа на обращение и исполнения применимых требований законодательства. Пользователь может запросить уточнение или удаление данных либо отозвать согласие по телефону +7 (950) 846-53-97."},
    "consent": {"title": "Согласие на обработку персональных данных", "body": "Отправляя форму на сайте кухниостровский.рф, я выражаю согласие индивидуальному предпринимателю Островскому Роману Геннадьевичу (ОГРНИП 324619600063820, ИНН 110106046808) на обработку персональных данных, которые я указываю в форме.\n\nОбрабатываться могут фамилия и имя, номер телефона, текст обращения, выбранный город, тип мебели и предпочтительный способ связи.\n\nЦель обработки — принять заявку, связаться со мной, уточнить задачу и ответить на вопросы о кухнях и мебели на заказ. Возможные действия включают сбор, запись, хранение, уточнение, использование, блокирование и удаление данных, а также необходимую техническую передачу поставщикам инфраструктуры сайта.\n\nДанные хранятся в течение времени, необходимого для обработки обращения и выполнения применимых требований. Отозвать согласие можно по телефону +7 (950) 846-53-97. Подробности приведены в Политике конфиденциальности."},
    "ip": {"title": "Индивидуальный предприниматель Островский Роман Геннадьевич", "body": "Островский Роман Геннадьевич — индивидуальный предприниматель.\n\nОГРНИП: 324619600063820.\nИНН: 110106046808.\nДата регистрации: 20 марта 2024 года.\nАдрес регистрации: Ростовская область, город Батайск.\nРегистрирующий орган: Межрайонная инспекция ФНС России № 26 по Ростовской области.\nНалоговый орган по месту учёта: Межрайонная инспекция ФНС России № 11 по Ростовской области.\n\nТелефон: +7 (950) 846-53-97.\nTelegram: https://t.me/fanny161.\nСайт: https://www.кухниостровский.рф."}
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
        {"path": "brand.telegram", "label": "Telegram (ссылка)", "type": "text"},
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
from admin_templates import ADMIN_LOGIN_HTML, ADMIN_HTML




ADMIN_HTML = ADMIN_HTML.replace("__SCHEMA__", _SCHEMA_JSON).replace("__FALLBACK_DATA__", json.dumps(DEFAULT_DATA, ensure_ascii=False))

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
        fwd = self.headers.get("X-Forwarded-For", "")
        return (fwd.split(",")[0].strip() if fwd else self.client_address[0])

    def _is_https(self):
        return self.headers.get("X-Forwarded-Proto", "").lower() == "https"

    def _send(self, code, body, ctype="text/plain; charset=utf-8", cache="no-cache", gzip_ok=True):
        # Do not inject global background or text overrides here. Each page owns
        # its surface treatment; the shared tokens live in PAGE and admin templates.
        data = body.encode("utf-8") if isinstance(body, str) else body
        etag = '"' + hashlib.sha256(data).hexdigest()[:20] + '"'
        if code == 200 and self.headers.get("If-None-Match") == etag:
            self.send_response(304)
            self.send_header("ETag", etag)
            self.send_header("Cache-Control", cache)
            self.end_headers()
            return
        ae = self.headers.get("Accept-Encoding", "") or ""
        extra = [("X-Content-Type-Options", "nosniff"),
                 ("Referrer-Policy", "strict-origin-when-cross-origin")]
        visitor_cookie = getattr(self, "_visitor_cookie_header", None)
        if visitor_cookie: extra.append(("Set-Cookie", visitor_cookie))
        if self.path.startswith("/admin"):
            extra.append(("X-Robots-Tag", "noindex, nofollow"))
        if gzip_ok and isinstance(body, str) and "gzip" in ae and len(data) > 700:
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
            if isinstance(body, str):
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
    def do_HEAD(self):
        self._head_only = True
        self.do_GET()

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        # Anonymous visitor analytics: ignore admin/API, health checks, assets and client portal.
        if path not in ("/", "/healthz", "/favicon.ico") and (path.startswith("/admin") or path.startswith("/api/") or path.startswith("/client/") or path.startswith("/img")):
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
            token=path.split("/client/",1)[1].strip("/")
            lead=next((x for x in _get_leads() if x.get("client_token")==token),None)
            if not lead:
                self._send(404,build_404(load_data()),"text/html; charset=utf-8");return
            status={"new":"Новая","in_work":"В работе","measurement":"Замер","calculation":"Расчёт","contract":"Договор","done":"Завершена"}.get(lead.get("status"),"В работе")
            html="""<!doctype html><html lang='ru'><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>Статус заказа — Кухни Островский</title><body class='client-portal'><style>body.client-portal{font-family:Manrope,Arial,sans-serif;background:#F2EFE8;color:#2D302D;margin:0;padding:24px;min-height:100vh;display:grid;place-items:center}body.client-portal:before{content:'';position:fixed;inset:0;pointer-events:none;background:radial-gradient(ellipse at 86% 0%,rgba(85,155,152,.08),transparent 55%),linear-gradient(180deg,#F5F2EC,#EEEAE2)}.card{position:relative;z-index:1;max-width:760px;width:100%;margin:24px auto;padding:clamp(24px,5vw,42px);border:1px solid rgba(45,48,45,.14);border-radius:14px;background:#FAF8F3;box-shadow:0 18px 46px rgba(48,43,35,.09)}h1{font-family:Manrope,Arial,sans-serif;font-size:clamp(24px,4vw,34px);letter-spacing:-.04em;color:#2D302D}.status{font-size:clamp(22px,4vw,30px);font-weight:700;color:#367C79;margin:20px 0}.muted{color:#706F68}.card p{line-height:1.7;color:#555850}.card a{color:#367C79;text-decoration:underline;text-underline-offset:3px}
/* FINAL PUBLIC-SITE POLISH — consistent dark editorial system */
:root{
 --site-bg:#252a25!important;
 --site-bg-2:#2b312b!important;
 --site-card:#303830!important;
 --site-card-2:#343c35!important;
 --site-text:#f0eee7!important;
 --site-muted:#b8beb4!important;
 --site-line:rgba(232,235,224,.16)!important;
 --site-accent:#91aaa0!important;
 --site-accent-hover:#a2b9ae!important;
 --site-font:'Manrope',Arial,sans-serif!important;
}
html,body{background:var(--site-bg)!important;color:var(--site-text)!important;font-family:var(--site-font)!important}
body{background-image:linear-gradient(180deg,#252a25,#222722 52%,#252a25)!important}
body,body *:not(svg):not(path):not(i):not(.icon){font-family:var(--site-font)}
h1,h2,h3,h4,h5,h6,.logo .brand-txt .name,.stat .num,.step .n,.footer .flogo{
 font-family:var(--site-font)!important;letter-spacing:-.035em!important
}
h1,h2,h3,h4,h5,h6{font-weight:600!important}
p,li,label,input,textarea,select,button,a{font-family:var(--site-font)!important}
.panel:not(.panel--hero),#about,#process,.local-seo-panel,#lead,#quiz{
 background-color:var(--site-bg)!important;color:var(--site-text)!important
}
.panel:not(.panel--hero):nth-of-type(even){background-color:var(--site-bg-2)!important}
.panel:not(.panel--hero)>.bg,#about>.bg,#process>.bg,.local-seo-panel>.bg{
 display:block!important;position:absolute!important;inset:0!important;z-index:0!important;
 opacity:1!important;filter:saturate(.72) brightness(.66)!important;
 background-size:cover!important;background-position:center!important;background-repeat:no-repeat!important;
 pointer-events:none!important
}
.panel:not(.panel--hero)>.bg:after,#about>.bg:after,#process>.bg:after,.local-seo-panel>.bg:after{
 content:""!important;position:absolute!important;inset:0!important;
 background:linear-gradient(90deg,rgba(23,28,23,.88),rgba(23,28,23,.68) 52%,rgba(23,28,23,.84))!important;
}
.panel:not(.panel--hero)>.wrap,.panel:not(.panel--hero)>.content,
#about>.wrap,#process>.wrap,.local-seo-panel>.wrap{position:relative!important;z-index:2!important}
.panel:not(.panel--hero) .sec-head h2,.panel:not(.panel--hero) h2,
.panel:not(.panel--hero) .about-body h2,.panel:not(.panel--hero) .contact-info h2,
#about h2,#process h2{color:var(--site-text)!important;-webkit-text-fill-color:var(--site-text)!important;background:none!important}
.panel:not(.panel--hero) p,.panel:not(.panel--hero) .sub,
.panel:not(.panel--hero) .sec-head p,.panel:not(.panel--hero) .section-note,
.panel:not(.panel--hero) .about-body p{color:var(--site-muted)!important}
.kicker,.eyebrow,.sec-head .kicker,.about-body .kicker{color:var(--site-accent)!important;-webkit-text-fill-color:var(--site-accent)!important}
.stat,.svc,.step,.guar,.city,.about-card,.rev-card,.call-block,.car-slide,
#lead .lead-shell,#quiz .project-quiz{
 background:linear-gradient(145deg,rgba(55,64,56,.96),rgba(43,50,44,.97))!important;
 color:var(--site-text)!important;border:1px solid var(--site-line)!important;
 border-radius:16px!important;box-shadow:0 12px 32px rgba(0,0,0,.16)!important;
}
.stat .num,.step .n{color:#b5c8bd!important;-webkit-text-fill-color:#b5c8bd!important;background:none!important}
.stat .lbl,.svc p,.step p,.guar p,.city p,.about-card p,.rev-card p,.rev-text,.rev-sub{
 color:var(--site-muted)!important
}
.stat h3,.svc h3,.step h3,.guar h3,.city h3,.about-card h3,.rev-name{
 color:var(--site-text)!important
}
#header,#header.solid{
 background:rgba(35,41,36,.96)!important;color:var(--site-text)!important;
 border-bottom:1px solid var(--site-line)!important;box-shadow:0 8px 26px rgba(0,0,0,.16)!important;
 backdrop-filter:blur(16px)!important;-webkit-backdrop-filter:blur(16px)!important
}
#header a,#menu a,#header .header-call{color:#e4e8df!important}
#menu a.active,#menu a:hover{color:var(--site-accent-hover)!important}
#menu{background:#292f29!important}
#header .header-messengers>a{background:#303830!important;border:1px solid var(--site-line)!important;color:var(--site-text)!important}
footer,.footer{background:#202620!important;color:var(--site-muted)!important;border-top:1px solid var(--site-line)!important}
footer a,.footer a,footer .flogo{color:var(--site-text)!important}
#lead .lead-copy h2,#lead .lead-copy p,#lead .site-lead-form label>span,
#lead .lead-simple-kicker b,#lead .lead-simple-choice>span,
#quiz .quiz-field>span,#quiz .quiz-field legend,#quiz .quiz-step-label{color:var(--site-text)!important}
#lead input,#lead textarea,#lead select,#quiz input:not([type=radio]),#quiz textarea,#quiz select,#quiz .quiz-select-trigger{
 background:#222922!important;color:var(--site-text)!important;border:1px solid var(--site-line)!important;
 border-radius:9px!important;box-shadow:none!important;font:500 14px/1.5 var(--site-font)!important
}
#lead input::placeholder,#lead textarea::placeholder,#quiz input::placeholder,#quiz textarea::placeholder{color:#929d92!important}
#lead .choice,#quiz .quiz-options label span,#quiz .quiz-controls button,
#quiz .quiz-select-options{background:#303830!important;color:var(--site-text)!important;border:1px solid var(--site-line)!important}
#lead .choice.is-selected,#lead .choice[aria-pressed=true],#quiz .quiz-options input:checked+span,
#quiz .quiz-select-option:hover,#quiz .quiz-select-option[aria-selected=true]{
 background:rgba(145,170,160,.18)!important;border-color:var(--site-accent)!important;color:#fff!important
}
#quiz .quiz-select-option{color:var(--site-text)!important}
#quiz .quiz-consent,#lead .lead-legal-links a,#lead .lead-consent span,#lead .lead-note{color:var(--site-muted)!important}
#quiz #quizNext,#quiz #quizSubmit{background:var(--site-accent)!important;color:#172019!important;border-color:var(--site-accent)!important}
#quiz #quizNext:hover,#quiz #quizSubmit:hover{background:var(--site-accent-hover)!important}
/* One restrained button language across links, forms, sliders and contact actions */
.btn,.panel .btn,.c-action,.site-lead-form .lead-submit,
#quiz button,.quiz-messengers>a,.footer-contact-icons>a,
.car-nav,.lb-nav,.lb-close,.car-dot,.cookie-bar .btn{
 font-family:var(--site-font)!important;font-weight:650!important;letter-spacing:.015em!important;
 text-transform:none!important;box-shadow:none!important;transition:background .2s ease,border-color .2s ease,color .2s ease,transform .2s ease!important
}
.btn,.panel .btn,.site-lead-form .lead-submit,#quiz button:not(.quiz-select-option),
.cookie-bar .btn{
 min-height:46px!important;padding:12px 21px!important;border-radius:9px!important;
 border:1px solid rgba(145,170,160,.38)!important;font-size:13px!important;line-height:1.2!important
}
.btn-solid,.panel .btn-solid,.site-lead-form .lead-submit,
#quiz #quizNext,#quiz #quizSubmit,.cookie-bar .btn{
 background:#829d91!important;color:#172019!important;border-color:#829d91!important;
 box-shadow:0 5px 16px rgba(0,0,0,.16)!important
}
.btn-solid:hover,.panel .btn-solid:hover,.site-lead-form .lead-submit:hover,
#quiz #quizNext:hover,#quiz #quizSubmit:hover,.cookie-bar .btn:hover{
 background:#a0b7aa!important;border-color:#a0b7aa!important;color:#172019!important;transform:translateY(-1px)!important
}
.btn-line,.panel:not(.panel--hero) .btn-line{
 background:rgba(255,255,255,.035)!important;color:#e8ebe4!important;
 border:1px solid rgba(232,235,224,.3)!important
}
.btn-line:hover,.panel:not(.panel--hero) .btn-line:hover{
 background:rgba(145,170,160,.13)!important;border-color:var(--site-accent)!important;color:#fff!important;transform:translateY(-1px)!important
}
.c-action{min-height:44px!important;padding:11px 16px!important;border-radius:9px!important;border:1px solid var(--site-line)!important;background:#303830!important;color:var(--site-text)!important}
.c-action.c-call{background:#829d91!important;color:#172019!important;border-color:#829d91!important}
.c-action.c-tg,.c-action.c-max{background:#303830!important;color:var(--site-text)!important}
.car-nav,.lb-nav,.lb-close{background:#303830!important;color:var(--site-text)!important;border:1px solid var(--site-line)!important}
.car-nav:hover,.lb-nav:hover,.lb-close:hover{background:#829d91!important;color:#172019!important}
.quiz-messengers>a,.footer-contact-icons>a{background:#303830!important;color:var(--site-text)!important;border:1px solid var(--site-line)!important;border-radius:9px!important}
.btn:focus-visible,button:focus-visible,a:focus-visible,input:focus-visible,textarea:focus-visible,select:focus-visible{
 outline:2px solid var(--site-accent)!important;outline-offset:3px!important
}
.btn:disabled,button:disabled{opacity:.55!important;cursor:not-allowed!important;transform:none!important}
@media(max-width:860px){#menu{background:#292f29!important}#menu a{color:var(--site-text)!important}}
@media(max-width:600px){
 .panel:not(.panel--hero){padding-top:60px!important;padding-bottom:60px!important}
 .btn,.panel .btn,.site-lead-form .lead-submit,#quiz button:not(.quiz-select-option),.cookie-bar .btn{min-height:46px!important;padding:12px 16px!important;font-size:12px!important}
}
@media(prefers-reduced-motion:reduce){.btn,.c-action,.car-nav,.lb-nav,.lb-close{transition:none!important}}

</style>
<div class='card'><h1>Личный кабинет клиента</h1><p class='muted'>Кухни Островский</p><div class='status'>"""+_escape(status)+"</div><p>Заявка: "+_escape(lead.get("id"))+"</p><p>Город: "+_escape(lead.get("city") or "—")+"</p><p>Тип мебели: "+_escape(lead.get("furniture_type") or "—")+"</p><p>Сообщение: "+_escape(lead.get("message") or "—")+"</p>"+("<p><a style='color:#367c79' href='"+_escape(lead.get("photo_url"))+"' target='_blank'>Фото помещения</a></p>" if lead.get("photo_url") else "")+"<p class='muted'>Когда статус заявки изменится, обновите эту страницу.</p></div></html>"
            self._send(200,html,"text/html; charset=utf-8","no-cache");return
        if path == "/admin/logout":
            _drop_session(self._tok())
            self._redir("/admin/login", "admin_session=; Path=/; Max-Age=0; HttpOnly")
            return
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
            lines = ["id,date,name,phone,message,page,read"]
            for x in items:
                vals = [x.get("id",""),x.get("at",""),x.get("name",""),x.get("phone",""),x.get("message",""),x.get("page",""),"1" if x.get("read") else "0"]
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
                if not re.match(r"^[A-Za-z0-9._-]+$", name) or ".." in name:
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
            self._send(200, build_manifest(load_data()), "application/manifest+json; charset=utf-8", "public, max-age=86400")
            return
        if path in ("/favicon.ico", "/favicon.svg", "/favicon-16x16.png", "/favicon-32x32.png",
                    "/apple-touch-icon.png", "/favicon-192x192.png"):
            self._route_favicon(path)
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
        path = self.path.split("?", 1)[0]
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
            extra={k:req.get(k) for k in ("city","furniture_type","contact_method","source","style")}
            extra["personal_data_consent"] = bool(req.get("personal_data_consent"))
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
            lead = _add_lead(name, phone, message, page, self._ip(), extra)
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
                if not re.match(r"^[A-Za-zА-Яа-я0-9_.-]{3,80}$",login) or len(pw)<6 or role not in ("manager","designer") or any(str(e.get("login"))==login for e in items):self._json({"error":"Проверьте логин, пароль минимум 6 символов и роль"},400);return
                allowed={"content_edit","leads_manage","projects_manage","analytics_view","media_manage"};perms=[x for x in (req.get("permissions") or []) if x in allowed]
                e={"id":uuid.uuid4().hex[:10],"login":login,"name":name,"role":role,"password_hash":_hash_password(pw),"permissions":perms,"disabled":False,"twofa_enabled":False,"twofa_secret":""};items.append(e);_save_employees(items);_audit("Создан сотрудник",u.get("login"),login);self._json({"ok":True});return
            if action=="update":
                e=next((x for x in items if str(x.get("id"))==str(req.get("id"))),None)
                if not e:self._json({"error":"сотрудник не найден"},404);return
                if "disabled" in req:e["disabled"]=bool(req["disabled"])
                if req.get("password"):e["password_hash"]=_hash_password(req["password"])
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
            if not isinstance(body, dict):
                self._json({"error": "not an object"}, 400)
                return
            if isinstance(body.get("data"), dict):
                payload, client_rev, force = body["data"], body.get("rev"), bool(body.get("force"))
            else:                       # старый формат: сразу объект данных
                payload, client_rev, force = body, None, True
            self._json(save_versioned(payload, client_rev, force, self._ip()))
            return

        if path == "/admin/api/leads/read":
            if not self._admin():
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
        if not url.startswith("https://") or not host.endswith("vkuserphoto.ru"):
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
        if ext not in STATIC_EXT:
            return False
        fp = os.path.join(ROOT, *rel.split("/"))
        if not os.path.isfile(fp):
            return False
        try:
            with open(fp, "rb") as f:
                blob = f.read()
        except Exception:
            return False
        self._send(200, blob, MIME.get(ext, "application/octet-stream"), "public, max-age=86400", gzip_ok=False)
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
    print("BOOT: шаблон сайта загружен из site_template.py ({} байт)".format(len(PAGE.encode("utf-8"))), flush=True)
    print("BOOT: шаблоны админки загружены из admin_templates.py", flush=True)
    _prime_cache()
    print("BOOT: локальный кэш готов — сервер стартует без ожидания Supabase", flush=True)
    threading.Thread(target=_bg_refresh, name="supabase-bootstrap", daemon=True).start()
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()


if __name__ == "__main__":
    main()
