"""Behavioral browser smoke: no requests to external services, no messages sent."""
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SITE = str((ROOT / 'index.html').as_uri())
with sync_playwright() as playwright:
    browser = playwright.chromium.launch()
    context = browser.new_context(viewport={'width': 390, 'height': 844})
    page = context.new_page()
    handoffs = []

    def route_request(route):
        url = route.request.url
        if urlsplit(url).hostname == 'wa.me':
            handoffs.append(url)
            route.fulfill(status=200, body='Intercepted WhatsApp draft; no message sent.')
        elif url.startswith('https://cdn.tailwindcss.com'):
            # Stub the remote script; the test verifies local behavior and state,
            # not CDN-supplied visual layout.
            route.fulfill(status=200, content_type='application/javascript', body='window.tailwind = {};')
        elif url.startswith(('https://', 'http://')):
            route.abort()
        else:
            route.continue_()

    context.route('**/*', route_request)
    page.goto(SITE)
    menu, mobile = page.locator('#menuBtn'), page.locator('#mobileMenu')
    assert menu.get_attribute('aria-expanded') == 'false'
    assert 'hidden' in mobile.get_attribute('class').split()
    assert not mobile.is_visible()
    menu.click()
    assert menu.get_attribute('aria-expanded') == 'true'
    assert 'hidden' not in mobile.get_attribute('class').split()
    assert mobile.is_visible()
    mobile.locator('a[href="#services"]').click()
    assert menu.get_attribute('aria-expanded') == 'false'
    assert 'hidden' in mobile.get_attribute('class').split()
    assert not mobile.is_visible()
    assert menu.locator('span').inner_text() == '☰'

    questions = page.locator('.faq-question')
    assert questions.count() == 5
    questions.nth(0).click()
    assert questions.nth(0).get_attribute('aria-expanded') == 'true'
    questions.nth(1).click()
    assert questions.nth(0).get_attribute('aria-expanded') == 'false'
    assert questions.nth(1).get_attribute('aria-expanded') == 'true'
    questions.nth(1).click()
    assert questions.nth(1).get_attribute('aria-expanded') == 'false'

    ids = page.locator('[id]').evaluate_all('(elements) => elements.map(e => e.id)')
    assert len(ids) == len(set(ids))
    anchors = page.locator('a[href^="#"]').evaluate_all(
        '(elements) => elements.map(e => e.getAttribute("href").slice(1))'
    )
    assert all(anchor in ids for anchor in anchors)
    assert page.locator('#year').inner_text().strip().isdigit()

    # All data are fictitious. Check native required fields and exact text
    # round-trip, including ordinary punctuation and a line break.
    page.locator('#contactForm button[type="submit"]').click()
    assert not handoffs
    page.get_by_label('الاسم', exact=True).fill('عميل تجريبي & أسرة #1')
    page.get_by_label('رقم الجوال', exact=True).fill('+966 500000000')
    page.get_by_label('نوع الخدمة', exact=True).select_option(label='صيانة وتنظيف')
    page.get_by_label('تفاصيل الطلب', exact=True).fill('مكيف A+B & C #2؟\nالطابق الثاني 50%')
    page.locator('#contactForm button[type="submit"]').click()
    page.wait_for_url('https://wa.me/**')
    assert len(handoffs) == 1
    parsed = urlsplit(handoffs[0])
    assert parsed.path == '/966560409811'
    assert parsed.fragment == ''
    query = parse_qs(parsed.query, strict_parsing=True)
    assert set(query) == {'text'}
    assert query['text'] == [
        'طلب خدمة جديد من موقع فريق تكييف الرياض\n'
        'الاسم: عميل تجريبي & أسرة #1\n'
        'الجوال: +966 500000000\n'
        'الخدمة المطلوبة: صيانة وتنظيف\n'
        'التفاصيل: مكيف A+B & C #2؟\nالطابق الثاني 50%'
    ]
    context.close()
    browser.close()
    print('PASS: mobile menu, FAQ state, local anchors, required fields, exact WhatsApp draft; no external delivery.')
