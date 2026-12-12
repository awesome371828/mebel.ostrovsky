import pathlib
import unittest

import xml.etree.ElementTree as ET

import mebel

ADMIN_HTML = mebel.ADMIN_HTML
ADMIN_LOGIN_HTML = mebel.ADMIN_LOGIN_HTML


class SiteRegressionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = mebel.PAGE
        cls.source = pathlib.Path(mebel.__file__).read_text(encoding="utf-8")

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
            'href="#about">Руководитель</a>',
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
        self.assertIn("<style>", self.page)
        self.assertIn('id="designVars"', self.page)
        self.assertIn('id="cmsExtras"', self.page)
        self.assertIn('id="beautyCSS"', self.page)

    def test_contact_icons_have_fixed_dimensions(self):
        for rule in (
            '#header .header-call svg{',
            '#header .header-messengers>a svg{',
            '.quiz-messengers>a svg{',
            'footer .footer-contact-icons>a svg{',
            '#contacts .c-ico svg{',
            '#contacts .c-action svg{',
        ):
            self.assertIn(rule, self.page)
        self.assertIn("max-width:18px!important", self.page)
        self.assertIn("max-height:18px!important", self.page)
        self.assertIn("footer .footer-contact-icons{display:flex!important", self.page)
        self.assertIn("#contacts .c-ico{display:flex!important", self.page)

    def test_max_is_one_small_image_per_control(self):
        self.assertIn('class="max-mark" src="https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSMjcyn3EjLZQPbqynA3RI8DJKygMgRWxAB_a3Jzl1mlA&amp;s=10"', self.page)
        self.assertNotIn('class="max-mark"><svg', self.page)
        self.assertIn('aria-label="Написать в MAX"', self.page)
        self.assertIn("quiz-max", self.page)
        self.assertIn("footer-max", self.page)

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
        self.assertIn("html.js .reveal,html.js .rv", self.page)
        self.assertIn("opacity:1!important;visibility:visible!important", self.page)
        self.assertIn(".panel{content-visibility:visible!important", self.page)

    def test_all_inline_svg_have_a_global_size_guard(self):
        self.assertIn("html body svg{max-width:34px!important;max-height:34px!important}", self.page)
        self.assertIn("html body a svg{", self.page)
        self.assertIn("max-width:20px!important;max-height:20px!important", self.page)
        self.assertIn("html body .svc svg{width:34px!important;height:34px!important", self.page)
        self.assertIn("html body .footer-contact-icons svg", self.page)
        self.assertIn("html body .quiz-messengers svg", self.page)

    def test_hero_photo_is_a_full_bleed_background_not_a_content_element(self):
        self.assertIn('#top .hero-photo{position:absolute!important;inset:0!important', self.page)
        self.assertIn('#top .hero-photo img{display:block!important;width:100%!important;height:100%!important', self.page)
        self.assertIn('object-fit:cover!important', self.page)


    def test_hero_proof_is_a_responsive_card_not_a_plain_text_stack(self):
        for fragment in (
            "#top .hero-proof{display:block!important",
            "#top .hero-proof-grid{display:grid!important",
            "grid-template-columns:repeat(2,minmax(0,1fr))!important",
            "#top .hero-proof-item strong{display:block!important",
        ):
            self.assertIn(fragment, self.page)

    def test_header_contact_controls_do_not_overlap_the_navigation(self):
        self.assertIn("#header .header-call,#header .header-messengers{display:none!important}", self.page)
        self.assertIn("#header .burger{margin-left:auto!important}", self.page)

    def test_project_quiz_has_branded_controls_and_custom_city_dropdown(self):
        for fragment in (
            ".quiz-select-trigger", ".quiz-select-options", ".quiz-select-option",
            "#quiz .quiz-options label span", "#quiz .quiz-controls button",
            "#quiz .quiz-consent", "setAttribute('role','listbox')",
            "aria-haspopup','listbox'", "select.dispatchEvent(new Event('change'",
        ):
            self.assertIn(fragment, self.page)
        self.assertIn("quiz-select-native", self.page)
        self.assertIn("custom||f).focus()", self.page)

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
        self.assertIn("https://vk.com/mebel.ostrovsky", self.page)
        self.assertIn("https://max.ru/", self.page)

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
            self.assertIn("ostrovskyEditorialPremium2026", page)
        self.assertIn("ostrovskyEditorialPremium2026", mebel.build_404(mebel.DEFAULT_DATA))

    def test_public_copy_and_customer_reviews_are_preserved(self):
        ctx = mebel._normalize_context(mebel.DEFAULT_DATA)
        self.assertEqual(ctx["hero"]["title_before"], "Кухни и мебель ")
        self.assertEqual(ctx["hero"]["title_em"], "под ваши задачи")
        self.assertIn("от замера до установки", ctx["hero"]["sub"])
        self.assertEqual(ctx["about"]["kicker"], "О мастерской")
        self.assertEqual(ctx["works"]["title"], "Мебель в реальных интерьерах")
        self.assertEqual(ctx["contacts"]["title"], "Давайте обсудим вашу мебель")
        self.assertEqual(ctx["quiz"]["submit_label"], "Отправить заявку")
        first = mebel.DEFAULT_DATA["reviews"]["items"][0]
        self.assertEqual(ctx["reviews"]["items"][0]["name"], first["name"])
        self.assertEqual(ctx["reviews"]["items"][0]["text"], first["text"])


    def test_quiz_city_select_is_single_accessible_control(self):
        self.assertIn('<div class="quiz-field"><label for="quizCity">', self.page)
        self.assertIn("select.setAttribute('aria-hidden','true');select.tabIndex=-1;", self.page)
        self.assertIn("#quiz .quiz-select-native{position:absolute!important", self.page)
        self.assertNotIn('<label class="quiz-field"><span>{{quiz.city_label}}</span><select name="city"', self.page)


    def test_quiz_stepper_initializes_and_reports_validation(self):
        self.assertIn("form.dataset.quizReady='1';", self.page)
        self.assertIn("Сначала выберите город.", self.page)
        self.assertIn("status.classList.add('is-error')", self.page)
        self.assertIn("e.preventDefault();move(1)", self.page)

    def test_page_script_tags_are_balanced(self):
        self.assertEqual(self.page.count("<script"), self.page.count("</script>"))

    def test_one_final_public_design_layer_remains(self):
        self.assertIn('id="ostrovsky-unified-design-system-2026"', self.page)
        self.assertNotIn('id="ostrovsky-turquoise-finish"', self.page)
        self.assertNotIn('id="ostrovsky-site-unified-turquoise-2026"', self.page)
        self.assertNotIn('id="ostrovsky-editorial-unified-final"', self.page)
        self.assertIn('.panel.panel--dark:not(.panel--hero){background-color:var(--site-bg)', self.page)
        self.assertIn('opacity:.34!important', self.page)
        self.assertNotIn('background-color:#303835', self.page)

    def test_admin_templates_use_one_coherent_dark_skin(self):
        self.assertIn('id="ostrovskyAdminUnified2026"', ADMIN_HTML)
        self.assertNotIn('id="ostrovskyAdminGlass2026"', ADMIN_HTML)
        self.assertNotIn('id="ostrovskyAdminEditorial2026"', ADMIN_HTML)
        self.assertIn('id="ostAdminStructure2026"', ADMIN_HTML)
        self.assertEqual(ADMIN_HTML.count('<style'), ADMIN_HTML.count('</style>'))
        self.assertLess(ADMIN_HTML.index('</style>'), ADMIN_HTML.index('<style id="ostAdminStructure2026">'))
        self.assertNotIn('ostAdminUpgrade', ADMIN_HTML)
        self.assertIn('id="ostrovskyLoginUnified2026"', ADMIN_LOGIN_HTML)
        self.assertNotIn('ostrovskyLoginEditorial2026', ADMIN_LOGIN_HTML)


    def test_backend_keeps_all_templates_inside_mebel_module(self):
        source = pathlib.Path(mebel.__file__).read_text(encoding="utf-8")
        self.assertIn("PAGE = ", source)
        self.assertIn("ADMIN_LOGIN_HTML = ", source)
        self.assertIn("ADMIN_HTML = ", source)
        self.assertNotIn("from site_template import", source)
        self.assertNotIn("from admin_templates import", source)


    def test_auxiliary_public_pages_share_the_editorial_palette(self):
        source = pathlib.Path(mebel.__file__).read_text(encoding="utf-8")
        self.assertIn("body.client-portal{font-family:Manrope", source)
        self.assertIn('"bg": "#F2EFE8"', source)
        self.assertIn("rgba(85,155,152,.11)", source)
        self.assertIn("transparent 42%),#F2EFE8;color:#2D302D", source)
        self.assertIn("rgba(85,155,152,.09),transparent 42%),#F2EFE8;color:#2D302D", source)
        self.assertNotIn("background:#0d0b08", source)
        self.assertNotIn("#0c0a07;color:#f5efe3", source)


    def test_public_visual_system_keeps_dark_canvas_and_readable_quiz(self):
        self.assertIn("ostrovsky-refined-20261212", self.page)
        self.assertIn("html,body{background:#252a25!important;color:#f0eee7!important}", self.page)
        self.assertNotIn("--site-bg:#f3f0e9!important", self.page)
        self.assertIn("#quiz .quiz-options label span{display:flex!important", self.page)
        self.assertIn("background:#303830!important;color:#e9eee7!important", self.page)
        self.assertIn("#quiz .quiz-select-option{background:#303830!important;color:#f0eee7!important", self.page)

    def test_legal_pages_use_dark_site_palette(self):
        for path in ("/privacy", "/personal-data-consent", "/ip"):
            page = mebel._legal_page(path, mebel.DEFAULT_DATA)
            self.assertIn("background:#252a25", page)
            self.assertIn("background:#303830", page)
            self.assertIn("border-radius:50%", page)

if __name__ == "__main__":
    unittest.main()
