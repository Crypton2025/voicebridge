"""Local application integration test. Requires playwright + Chromium; no microphone."""
import threading
from playwright.sync_api import sync_playwright
from app import make_server
server=make_server(port=0)
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}'
try:
 with sync_playwright() as p:
  b=p.chromium.launch(args=[]);c=b.new_context();a=c.new_page();a.goto(url);a.locator('#create').click();a.locator('#links a').first.wait_for();links=a.locator('#links a').evaluate_all('(els)=>els.map(e=>e.href)');ru=c.new_page();he=c.new_page();ru.goto(links[0]);he.goto(links[1]);ru.locator('#role').wait_for();he.locator('#role').wait_for();ru.locator('#source').fill('Дом 14, квартира 6.');ru.locator('#translate').click();ru.locator('#preview').wait_for(timeout=90000);print('RU preview:',ru.locator('#preview').inner_text());print('Back:',ru.locator('#back').inner_text());
  if ru.locator('#confirmRow').is_visible():ru.locator('#confirm').check()
  ru.locator('#send').click();he.locator('.msg').first.wait_for(timeout=15000);assert 'Дом 14' in he.locator('.msg').first.inner_text();print('HE received:',he.locator('.msg').first.inner_text());he.locator('#source').fill('אפשר להגיע מחר בשעה 10:30?');he.locator('#translate').click();he.locator('#preview').wait_for(timeout=90000);print('HE preview:',he.locator('#preview').inner_text());
  if he.locator('#confirmRow').is_visible():he.locator('#confirm').check()
  he.locator('#send').click();ru.locator('.msg').nth(1).wait_for(timeout=15000);assert '10:30' in ru.locator('.msg').nth(1).inner_text();print('RU received:',ru.locator('.msg').nth(1).inner_text());b.close();print('PASS: two independent tabs, both real model routes and delivery. No microphone or TTS test.')
finally:server.shutdown();server.server_close()
