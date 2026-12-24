import pathlib
import re
import unittest

import xml.etree.ElementTree as ET

import mebel

ADMIN_HTML = mebel.ADMIN_HTML
ADMIN_LOGIN_HTML = mebel.ADMIN_LOGIN_HTML


class SiteRegressionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = mebel.PAGE
        cls.site = mebel._styled(mebel.render(cls.page, mebel._normalize_context(mebel.DEFAULT_DATA)))
        root = pathlib.Path(mebel.__file__).parent
        cls.css = re.sub(r"\s+", "", (root / "atelier.css").read_text(encoding="utf-8"))
        cls.admin_css = (root / "admin.css").read_text(encoding="utf-8")
        cls.theme = '/atelier.css?v=' + mebel.THEME_VERSION
        cls.source = pathlib.Path(mebel.__file__).read_text(encoding="utf-8")

    def test_public_rating_and_contact_links_ignore_stale_cms_values(self):
        old = mebel._json_clone(mebel.DEFAULT_DATA)
        rating = next(item for item in old["stats"]["items"] if item["label"] == "средняя оценка клиентов")
        rating["decimal"] = "1"  # simulate a stale remote CMS snapshot
        old["brand"]["max"] = "https://max.ru/old-destination"
        for item in old["contacts"]["buttons"]:
            if "MAX" in str(item.get("label", "")):
                item["href"] = "https://max.ru/old-destination"
        ctx = mebel._normalize_context(old)
        html = mebel.render(self.page, ctx)
        self.assertIn("<strong>5.0</strong><span>средняя оценка клиентов</span>", html)
        self.assertNotIn("<strong>5.1</strong><span>средняя оценка клиентов</span>", html)
        self.assertEqual(ctx["brand"]["max"], mebel.MAX_URL)
        self.assertIn('href="' + mebel.MAX_URL + '"', html)
        self.assertIn('href="https://t.me/flidges"', html)

    def test_robots_and_sitemap(self):
        robots = mebel.build_robots(mebel.DEFAULT_DATA)
        self.assertIn("Sitemap: https://www.кухниостровский.рф/sitemap.xml", robots)
        self.assertIn("Disallow: /admin", robots)
        root = ET.fromstring(mebel.build_sitemap(mebel.DEFAULT_DATA))
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        urls = [node.text for node in root.findall("sm:url/sm:loc", ns)]
        self.assertIn("https://www.кухниостровский.рф/", urls)
        for slug in ("rostov-na-donu", "bataysk", "azov"):
            self.assertIn("https://www.кухниостровский.рф/" + slug + "/", urls)

    def test_domain_and_brand_assets(self):
        self.assertEqual(mebel._domain_ascii(), "https://www.xn--b1albebcsjatkdjj4a.xn--p1ai")
        logo = "https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/logo/logo-256.jpg"
        self.assertIn(logo, self.page)
        self.assertIn(logo, mebel.build_manifest(mebel.DEFAULT_DATA))
        self.assertIn(logo, mebel.favicon_source(mebel.DEFAULT_DATA))

    def test_navigation_and_public_sections(self):
        for fragment in (
            'href="#about">О мастерской</a>',
            'href="#works">Работы</a>',
            'href="#reviews">Отзывы</a>',
            'href="#services">Услуги</a>',
            'href="#process">Как работаем</a>',
            'href="#cities">Города</a>',
            'href="#contacts">Контакты</a>',
            'href="#consult">Консультация</a>',
            'href="#quiz">Рассчитать проект</a>',
        ):
            self.assertIn(fragment, self.page)
        for section in ("top", "about", "consult", "works", "quiz", "reviews",
                        "services", "process", "cities", "contacts"):
            self.assertIn('id="' + section + '"', self.page)

    def test_embedded_theme_has_no_dangling_stylesheet_dependencies(self):
        for stylesheet in ("site-theme.css", "site-premium.css", "site-redesign.css"):
            self.assertNotIn('href="/' + stylesheet, self.page)
        self.assertIn(self.theme, self.site)
        self.assertIn('id="designVars"', self.page)
        self.assertIn('id="cmsExtras"', self.page)
        self.assertNotIn('id="beautyCSS"', self.site)

    def test_contact_icons_have_fixed_dimensions(self):
        for kind in ("contact-phone-icon", "contact-vk-icon", "max-mark"):
            self.assertIn(f'class="studio-icon {kind}" width="18" height="18"', self.site)
        for selector in ("#contacts.c-icosvg", "#contacts.c-actionsvg", "footer.footer-contact-iconssvg", ".quiz-messengerssvg"):
            self.assertIn(selector, self.css)
        self.assertNotIn("old.replaceWith(img)", self.site)

    def test_max_is_one_small_icon_per_control(self):
        self.assertNotIn('<img class="max-mark"', self.site)
        for name in ("quiz-max", "footer-max", "max-link"):
            control = self.site.split('class="' + name + '"', 1)[1].split('</a>', 1)[0]
            self.assertIn('aria-label="Написать в MAX"', control)
            self.assertEqual(control.count('class="studio-icon max-mark"'), 1)

    def test_real_hero_photo_and_content_sections_remain(self):
        self.assertIn('class="hero-photo"', self.page)
        self.assertIn('{{#if hero.bg}}<img src="{{hero.bg}}"', self.page)
        self.assertIn('class="hero-proof"', self.page)
        self.assertIn("54RqB_cEOPzF_Xj9-FdI8pIegVBTKXk1KqQ7UYCmZ6CO7lzkigXLPoiQurkUnKJRXvN60EnbppdZ61nbnwiuVh6I.jpg", self.page)
        self.assertNotIn("Фотографии работ скоро появятся", self.page)
        self.assertNotIn("Отзывы появятся здесь совсем скоро", self.page)
        self.assertIn('id="projectQuiz"', self.page)
        self.assertIn('id="contacts"', self.page)


    def test_public_page_cannot_hide_sections_when_animation_js_fails(self):
        self.assertIn(".reveal{opacity:1!important;transform:none!important", self.css)
        self.assertNotIn(".rv{opacity:0", self.css)
        self.assertNotIn("content-visibility:hidden", self.css)

    def test_inline_svg_have_size_guards(self):
        self.assertIn(".panelsvg:not(.studio-icon){width:23px;height:23px", self.css)
        self.assertIn(".guar-grid.guar.icosvg,#services.svc>svg{display:block;width:26px!important;height:26px!important", self.css)
        self.assertIn('class="guar-grid"', self.site)
        self.assertNotIn(".guar>*{", self.css)

    def test_hero_photo_is_a_full_bleed_background_not_a_content_element(self):
        self.assertIn("#top.hero-photo{position:absolute;top:0;bottom:0;right:0;left:0", self.css)
        self.assertIn(mebel.HERO_BG_URL, self.site)
        self.assertIn("background-size:cover", self.site)
        self.assertNotRegex(self.site, r'class="hero-photo"[^>]*>\s*<img')
        self.assertIn("protectPhoto(hero", self.site)

    def test_hero_proof_is_responsive(self):
        self.assertIn("#top.hero-proof-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr))", self.css)
        self.assertIn("#top.hero-layout{grid-template-columns:100%", self.css)
        self.assertIn('class="hero-proof-item"', self.site)

    def test_header_contact_controls_do_not_overlap_the_navigation(self):
        self.assertIn('class="studio-nav"', self.site)
        self.assertIn("@media(max-width:1080px){.studio-nav{display:none}", self.css)
        self.assertIn("#header.burger{display:inline-flex", self.css)
        self.assertIn("#header.header-callspan{display:none", self.css)

    def test_project_quiz_has_branded_controls_and_custom_city_dropdown(self):
        for selector in (".quiz-select-trigger", ".quiz-select-options", ".quiz-select-option",
                         "#quiz.quiz-optionsspan", "#quiz.quiz-controlsbutton", "#quiz.quiz-consent"):
            self.assertIn(selector, self.css)
        for fragment in ("setAttribute('role','listbox')", "aria-haspopup','listbox'",
                         "select.dispatchEvent(new Event('change'", "quiz-select-native", "(trigger||field).focus()"):
            self.assertIn(fragment, self.page)

    def test_local_business_schema_and_search_engine_verification_remain(self):
        self.assertIn('"@type": ["LocalBusiness", "HomeAndConstructionBusiness"]', self.page)
        self.assertIn('name="yandex-verification"', self.page)
        self.assertIn('name="google-site-verification"', self.page)
        self.assertIn('rel="canonical"', self.page)
        self.assertIn('application/ld+json', self.page)

    def test_forms_keep_consent_and_contact_links(self):
        self.assertIn('name="personal_data_consent"', self.page)
        self.assertIn("/personal-data-consent", self.page)
        self.assertIn("/privacy", self.page)
        self.assertIn('href="tel:+79508465397"', self.page)
        self.assertIn("https://vk.ru/mebel.ostrovsky", self.page)
        self.assertIn("https://max.ru/", self.page)

    def test_mobile_menu_above_backdrop_and_cookie_banner(self):
        menu = self.site.split('<ul class="menu" id="menu">', 1)[1].split('</ul>', 1)[0]
        self.assertIn('aria-label="Закрыть меню"', menu)
        self.assertIn('aria-controls="menu" aria-expanded="false"', self.site)
        self.assertIn("ul#menu,#menu{z-index:610", self.css)
        self.assertIn(".scrim{position:fixed;z-index:600", self.css)
        self.assertIn("html.drawer-active", self.css)
        self.assertNotIn("siteRailScript", self.site)
        self.assertNotIn("window.addEventListener('scroll',onScroll", self.site)

    def test_channels_and_intro(self):
        for marker in ('id="header"', 'id="menu"', 'id="consult"', 'class="content cta"', 'class="contact-actions"', 'class="footer-contact-icons"', 'class="quiz-messengers"'):
            block = self.site.split(marker,1)[1].split('</section>',1)[0].split('</header>',1)[0].split('</ul>',1)[0]
            for url in (mebel.VK_URL, mebel.MAX_URL):
                self.assertIn('href="' + url + '"', block, marker)
        for enabled in (True,False):
            intro = mebel._inject_site_ui('<body></body>', {'animations':{'loader':enabled}})
            self.assertEqual('id="ostSiteLoader"' in intro, enabled)

    def test_about_and_process_use_shared_panel_theme(self):
        self.assertIn('<section class="panel panel--dark" id="about">', self.page)
        self.assertIn('<section class="panel panel--dark" id="process">', self.page)
        self.assertIn("{{{about.bg}}}", self.page)
        self.assertIn("{{{process.bg}}}", self.page)
        self.assertNotIn('id="about" style="background:#191a17', self.page)
        self.assertNotIn('id="process" style="background:#191a17', self.page)

    def test_legal_pages_and_404_are_built(self):
        for path in ("/ip", "/privacy", "/personal-data-consent"):
            page = mebel._legal_page(path, mebel.DEFAULT_DATA)
            self.assertIn('class="legal-card"', page)
            self.assertIn(self.theme, mebel._styled(page))
        self.assertIn(self.theme, mebel._styled(mebel.build_404(mebel.DEFAULT_DATA)))

    def test_public_copy_and_customer_reviews_are_preserved(self):
        ctx = mebel._normalize_context(mebel.DEFAULT_DATA)
        for section, key in (("hero", "title_before"), ("hero", "title_em"), ("hero", "sub"),
                             ("about", "kicker"), ("works", "title"), ("contacts", "title"), ("quiz", "submit_label")):
            value = mebel.DEFAULT_DATA[section][key]
            self.assertTrue(value.strip())
            self.assertEqual(ctx[section][key], value)
            self.assertIn(value.strip(), self.site)
        self.assertIn("от первого замера до установки", ctx["hero"]["sub"])
        first = mebel.DEFAULT_DATA["reviews"]["items"][0]
        self.assertEqual(ctx["reviews"]["items"][0]["name"], first["name"])
        self.assertEqual(ctx["reviews"]["items"][0]["text"], first["text"])


    def test_quiz_city_select_is_single_accessible_control(self):
        self.assertIn('<div class="quiz-field"><label for="quizCity">', self.page)
        self.assertIn("select.setAttribute('aria-hidden','true');select.tabIndex=-1;", self.page)
        self.assertIn("#quiz.quiz-select-native{position:absolute!important", self.css)
        self.assertNotIn('<label class="quiz-field"><span>{{quiz.city_label}}</span><select name="city"', self.page)


    def test_quiz_stepper_initializes_and_reports_validation(self):
        self.assertIn("form.dataset.quizReady='1';", self.page)
        self.assertIn("Сначала выберите город.", self.page)
        self.assertIn("status.classList.add('is-error')", self.page)
        self.assertIn("e.preventDefault();move(1)", self.page)

    def test_page_script_tags_are_balanced(self):
        self.assertEqual(self.page.count("<script"), self.page.count("</script>"))

    def test_one_final_public_design_layer_remains(self):
        self.assertEqual(self.site.count(self.theme), 1)
        for obsolete in ("ostrovsky-editorial-system-20261212", "ostrovsky-unified-design-system-2026", "ostrovsky-integrated-theme-20261212"):
            self.assertNotIn('id="' + obsolete + '"', self.site)
        self.assertIn('id="ostrovsky-photo-coverage-20261212"', self.site)
        self.assertIn("#quiz.quiz-honeypot{position:absolute!important;left:-9999px", self.css)

    def test_admin_templates_share_one_stylesheet(self):
        for html in (ADMIN_HTML, ADMIN_LOGIN_HTML):
            self.assertEqual(html.count('/admin.css?v=' + mebel.THEME_VERSION), 1)
            self.assertEqual(html.count('<style'), html.count('</style>'))
            self.assertGreater(html.index('/admin.css'), html.rindex('</style>'))
            self.assertNotIn('ostAdminUpgrade', html)
            self.assertNotIn('ostrovskyAdminGlass2026', html)
        self.assertIn('id="ostAdminStructure2026"', ADMIN_HTML)
        self.assertIn('.modal:not(.open)', self.admin_css)
        self.assertIn('.savebar:not(.show)', self.admin_css)

    def test_backend_keeps_all_templates_inside_mebel_module(self):
        source = pathlib.Path(mebel.__file__).read_text(encoding="utf-8")
        self.assertIn("PAGE = ", source)
        self.assertIn("ADMIN_LOGIN_HTML = ", source)
        self.assertIn("ADMIN_HTML = ", source)
        self.assertNotIn("from site_template import", source)
        self.assertNotIn("from admin_templates import", source)


    def test_auxiliary_public_pages_share_the_editorial_palette(self):
        portal = mebel.build_client_portal({"id": "test"})
        self.assertIn("body.client-portal{background:#f9fafb;color:#24252b", portal)
        self.assertIn(".client-portal .cta a{background:#282833;color:white", portal)
        self.assertNotIn("#123d38", self.admin_css)

    def test_responsive_studio_and_motion(self):
        self.assertNotIn('id="ostrovskyAdminUnified2026"', ADMIN_HTML)
        self.assertIn("service-detail", self.site)
        self.assertNotIn("#process.step.n{position:absolute", self.css)
        self.assertNotIn("#services.svc:nth-child", self.css)
        for page in [self.site, mebel._styled(mebel.build_404(mebel.DEFAULT_DATA)),
                     mebel._styled(mebel._legal_page("/personal-data-consent", mebel.DEFAULT_DATA))]:
            self.assertEqual(page.count(mebel._MOTION_SCRIPT), 1)
        self.assertIn("reduced.matches", mebel._MOTION_SCRIPT)
        self.assertIn("prefers-reduced-motion", self.admin_css)

    def test_light_canvas_and_readable_quiz(self):
        self.assertIn("--paper:#f9fafb", self.css)
        self.assertNotIn("#113c38", self.css)
        self.assertIn("#quiz.quiz-step:not([hidden]){display:grid;grid-template-columns:minmax(0,1fr)", self.css)
        self.assertIn("#quiz.quiz-options{grid-template-columns:1fr!important", self.css)
        self.assertEqual(self.site.count('class="quiz-photo"'), 1)
        self.assertEqual(self.site.count('data-quiz-step="'), 3)

    def test_carousel_buttons_are_outside_text(self):
        self.assertIn("#reviews.car-track{grid-column:1/-1;grid-row:1", self.css)
        self.assertIn("#reviews.carousel.car-nav{position:static;transform:none;display:flex;grid-row:2", self.css)
        self.assertIn("Читать полностью", self.site)
        self.assertIn("aria-expanded", self.site)
        self.assertIn("items[1].offsetLeft-items[0].offsetLeft", self.site)

    def test_legal_pages_use_light_site_palette(self):
        for path in ("/privacy", "/personal-data-consent", "/ip"):
            page = mebel._styled(mebel._legal_page(path, mebel.DEFAULT_DATA))
            self.assertIn('class="legal-page"', page)
            self.assertEqual(page.count(self.theme), 1)
        self.assertIn("main.legal-page{background:#f9fafb!important", self.css)
        self.assertIn(".legal-page.legal-card{background:white!important", self.css)

if __name__ == "__main__":
    unittest.main()
