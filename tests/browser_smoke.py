"""Запуск: python tests/browser_smoke.py URL [chromium|firefox|webkit]."""
import sys
from playwright.sync_api import sync_playwright, expect
with sync_playwright() as p:
    name=sys.argv[2] if len(sys.argv)>2 else 'chromium'
    import os
    options={'executable_path':os.environ['CHROMIUM_PATH'],'args':['--no-sandbox']} if name=='chromium' and 'CHROMIUM_PATH' in os.environ else {}
    browser=getattr(p,name).launch(**options)
    for width,height in [(1280,800),(390,844)]:
        page=browser.new_page(viewport={'width':width,'height':height})
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(sys.argv[1]);expect(page.locator('#grid button').first).to_be_visible(timeout=15000)
        page.locator('#hint').click();expect(page.locator('#grid .letter').filter(has_text=r'').first).to_be_visible()
        saved=page.evaluate("JSON.parse(localStorage.getItem('openklest.online.v1')).current")
        assert saved['letters']
        page.reload();expect(page.locator('#grid button').first).to_be_visible(timeout=15000)
        assert page.evaluate("JSON.parse(localStorage.getItem('openklest.online.v1')).current.id")==saved['id']
        page.locator('#next').click();expect(page.locator('#next')).to_be_enabled(timeout=15000)
        assert page.evaluate("JSON.parse(localStorage.getItem('openklest.online.v1')).current.id")!=saved['id']
        assert not errors,errors
        page.close();print(name,width,'PASS')
    browser.close()
