"""Offline smoke test of the actual rendered form using Chrome on CI."""
import shutil
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
import mebel

mebel._prime_cache()
html = mebel._styled(mebel.render_site())
attempts = []

def route(request):
    url = request.request.url
    if url == "http://localhost/":
        return request.fulfill(body=html,content_type="text/html")
    if url.startswith("http://localhost/atelier.css"):
        return request.fulfill(body=(root/"atelier.css").read_text(),content_type="text/css")
    if url == "http://localhost/api/lead":
        attempts.append(request.request.post_data_json)
        if len(attempts)==1:
            return request.abort()
        return request.fulfill(json={"ok":True,"id":"test"})
    return request.abort()

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which("google-chrome"))
    page=browser.new_page(reduced_motion="reduce")
    page.route("**/*",route)
    page.goto("http://localhost/")
    page.set_default_timeout(7000)
    for width in [1440,768,390,320]:
        page.set_viewport_size({"width":width,"height":800})
        assert page.evaluate("document.documentElement.scrollWidth") <= width, width
    page.locator('#projectQuiz[data-quiz-ready="1"]').wait_for(state="attached")
    page.select_option("#quizCity",index=1,force=True)
    page.locator('input[name=furniture_type]').first.evaluate("e=>e.click()")
    page.locator("#quizNext").click()
    page.fill('input[name=dimensions]',"3000")
    page.locator("#quizNext").click()
    page.fill('input[name=name]',"Тест")
    page.fill('input[name=phone]',"89990000000")
    page.locator('input[name=personal_data_consent]').evaluate("e=>e.click()")
    page.locator("#quizSubmit").click()
    page.locator("#quizStatus.is-error").wait_for()
    assert page.input_value('input[name=phone]')=="+7 (999) 000-00-00"
    page.locator("#quizSubmit").click()
    page.locator(".quiz-success").wait_for()
    assert len(attempts)==2 and attempts[0]["request_id"]==attempts[1]["request_id"]
    assert attempts[0]["dimensions"]=="3000"
    browser.close()
