from playwright.sync_api import sync_playwright
import os
u='file://'+os.path.abspath('public/jp/index.html')
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    errs=[]
    pg=b.new_page(viewport={'width':1280,'height':900}); pg.on('pageerror',lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None)
    pg.goto(u+'#lv2-l5'); pg.wait_for_timeout(800)
    pg.locator('#lessons').screenshot(path='/tmp/d_l2.png')
    pg.click('.lv[data-lv="1"]'); pg.wait_for_timeout(300); print('lv1 title:', pg.inner_text('#pane h3'))
    pg.click('.lv[data-lv="2"]'); pg.click('#tab8'); pg.wait_for_timeout(300); print('lv2 title:', pg.inner_text('#pane h3'), pg.evaluate('location.hash'))
    m=b.new_page(viewport={'width':390,'height':844}, device_scale_factor=2); m.goto(u+'#lv2-l2'); m.wait_for_timeout(800)
    m.locator('#lessons').screenshot(path='/tmp/m_l2.png')
    m.goto(u); m.wait_for_timeout(500); m.screenshot(path='/tmp/m_hero.png')
    print('errors:', [e for e in errs if 'fonts.g' not in e and 'ERR_' not in e])
    b.close()
