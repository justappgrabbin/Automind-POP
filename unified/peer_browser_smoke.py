"""Standalone phone-viewport check of direct Exchange controls."""
import os,re,socket,tempfile
from threading import Thread
from playwright.sync_api import sync_playwright,expect
import uvicorn

with tempfile.TemporaryDirectory() as home:
    os.environ.update(COMPUTER_DATA_DIR=home,AUTOMIND_HOME=home,RESONANCE_DATA_ROOT=home,
                      RESONANCE_DB=home+"/test.db",RESONANCE_MODEL_AUTO_DOWNLOAD="0")
    from unified.app import app
    from computer.config import get_settings
    listener=socket.socket()
    listener.bind(("127.0.0.1",0))
    url="http://127.0.0.1:"+str(listener.getsockname()[1])
    server=uvicorn.Server(uvicorn.Config(app,log_level="error"))
    worker=Thread(target=lambda:server.run(sockets=[listener]),daemon=True)
    worker.start()
    try:
        with sync_playwright() as playwright:
            browser=playwright.chromium.launch(executable_path=os.environ.get("CHROMIUM") or None,args=["--no-sandbox"])
            page=browser.new_page(viewport={"width":390,"height":844},is_mobile=True,has_touch=True)
            response=page.goto(url+"/exchange/")
            assert response and response.ok
            page.get_by_role("button",name="Direct sharing",exact=True).click()
            page.get_by_text("Pair a sender and review received files",exact=True).click()
            page.locator("#owner").fill(get_settings().admin_token)
            page.get_by_role("button",name="Open exchange").click()
            page.locator("#peer-label").fill("Test receiver pairing")
            page.locator("#pair-confirm").check()
            page.get_by_role("button",name="Create pairing code",exact=True).click()
            expect(page.locator("#peer-code")).to_have_value(re.compile(r"AM1\.[a-f0-9]{32}\.[a-f0-9]{64}"))
            page.get_by_role("button",name="Hide code",exact=True).click()
            expect(page.locator("#peer-code")).to_have_value("")
            page.once("dialog",lambda d:d.accept())
            page.get_by_role("button",name="Close pairing",exact=True).click()
            expect(page.get_by_role("button",name="Close pairing",exact=True)).to_have_count(0)
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
            print("Direct Exchange phone-width UI passed: owner unlock, create/clear private code, revoke pairing, no overflow.")
    finally:
        server.should_exit=True
        worker.join(timeout=7)
