"""Automated phone-viewport test of this local build, with disposable records."""
from io import BytesIO
from zipfile import ZipFile
import json
import os
import re
from playwright.sync_api import expect
from pathlib import Path
import socket
import tempfile
import threading
import urllib.request
from playwright.sync_api import sync_playwright
import uvicorn

def main():
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        (root / "resonance").mkdir()
        os.environ.update(AUTOMIND_HOME=folder, RESONANCE_DATA_ROOT=str(root / "resonance"),
            RESONANCE_DB=str(root / "resonance" / "state.db"), RESONANCE_MODEL_AUTO_DOWNLOAD="0",
            COMPUTER_DATA_DIR=str(root / "computer"), RESONANCE_SEARCH_ROOT=str(root/"searches"))
        from unified.app import app
        from computer.config import get_settings
        sock = socket.socket()
        sock.bind(("127.0.0.1",0))
        port = sock.getsockname()[1]
        server = uvicorn.Server(uvicorn.Config(app, log_level="error"))
        worker = threading.Thread(target=lambda: server.run(sockets=[sock]), daemon=True)
        worker.start()
        url = f"http://127.0.0.1:{port}"
        try:
            with sync_playwright() as browser_tool:
                browser = browser_tool.chromium.launch(executable_path=os.environ.get("CHROMIUM") or None, args=["--no-sandbox"])
                page = browser.new_page(viewport={"width":390,"height":844},is_mobile=True,has_touch=True)
                errors=[]
                page.on("pageerror", lambda e: errors.append(str(e)))
                response=page.goto(url)
                assert response and response.ok
                assert page.get_by_role("heading",name="Understand yourself. Build a life in relation.").is_visible()
                assert page.locator("iframe").count()==0
                resident=page.request.post(url+"/api/residents",data={"name":"Browser check","birth_date":"1990-01-01","birth_time":"12:00","place":"San Francisco"})
                assert resident.ok,resident.text()
                rid=resident.json()["resident"]["id"]
                second=page.request.post(url+"/api/residents",data={"name":"Second fixture","birth_date":"1999-06-24","birth_time":"14:00","place":"San Francisco"})
                assert second.ok,second.text()
                second_id=second.json()["resident"]["id"]
                endeavor=page.request.post(url+f"/api/mylife/{rid}/endeavors",data={"title":"Phone assembly browser check","purpose":"Test the real handoff"})
                assert endeavor.ok,endeavor.text()
                page.reload()
                page.locator('.mobile-nav [data-view-target="chart"]').click()
                page.locator("#chartResident").select_option(rid)
                page.get_by_text("BaZi · Four Pillars",exact=True).click()
                page.locator("#baziChartGender").select_option("male")
                page.get_by_role("button",name="Calculate Four Pillars",exact=True).click()
                expect(page.locator("#baziPillars")).to_have_text(re.compile("Year .+Month .+Day .+Hour .+"), timeout=15000)
                page.get_by_text("Compare two stored BaZi charts",exact=True).click()
                page.locator("#baziOther").select_option(second_id)
                page.locator("#baziOtherGender").select_option("female")
                page.get_by_role("button",name="Compare BaZi structures",exact=True).click()
                page.locator("#baziCompareResult article").first.wait_for(timeout=15000)
                page.get_by_text("Guided BaZi follow-up",exact=True).click()
                page.get_by_role("button",name="Open follow-up guide").click()
                recommended=page.locator("#baziGuideResult button").first
                recommended.wait_for(timeout=15000)
                recommended.click()
                expect(page.locator("#baziGuideResult")).to_contain_text("Chart evidence",timeout=15000)
                page.get_by_text("Check draft specificity",exact=True).click()
                page.locator("#baziDraft").fill("一个没有结构证据的通用报告")
                page.locator("#baziEarlierDraft").fill("一个没有结构证据的通用报告")
                page.get_by_role("button",name="Check reading draft").click()
                expect(page.locator("#baziReportResult")).to_contain_text("Needs revision",timeout=15000)
                expect(page.locator("#baziReportResult")).to_contain_text("Overlap with earlier draft: review · 100%")
                page.locator('.mobile-nav [data-view-target="ideas"]').click()
                page.locator("#ideaResident").select_option(rid)
                page.locator("#ideaText").fill("Explore model validation and data analysis")
                page.get_by_role("button",name="Run adaptive tree search",exact=True).click()
                page.get_by_role("heading",name="Native adaptive search completed",exact=True).wait_for(timeout=45000)
                page.get_by_role("button",name="Play the saved search experience",exact=True).wait_for(timeout=12000)
                expect(page.locator("#searchResult")).to_contain_text("Remote inference: none")
                page.locator('.mobile-nav [data-view-target="life"]').click()
                page.locator('#lifeResident').select_option(rid)
                page.get_by_role("button",name="Draft in Computer").click()
                page.wait_for_url("**/computer/#/projects")
                page.get_by_placeholder("COMPUTER_TOKEN").fill(get_settings().admin_token)
                page.get_by_role("button",name="Open mission control").click()
                goal=page.get_by_text("Intended project goal").locator("textarea")
                assert goal.input_value()=="Test the real handoff"
                page.get_by_role("button",name="Create workspace").click()
                page.get_by_role("button",name="Phone assembly browser check").wait_for()
                assert page.locator(".unified-nav").get_by_role("link",name="Resonance").is_visible()
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                page.get_by_role("link",name="Life Tools").click()
                page.locator("#homeTiles button").first.wait_for(timeout=7000)
                page.get_by_role("button",name="MIMO",exact=True).click()
                page.get_by_role("heading",name="MIMO · Discover yourself").wait_for(timeout=5000)
                page.get_by_text("Original interview playbook",exact=True).click()
                page.get_by_role("button",name="Open playbook").click()
                expect(page.locator("#playbook")).to_have_text(re.compile(r"[\s\S]{500,}"), timeout=5000)
                page.get_by_role("button",name="Decide",exact=True).click()
                page.locator('#actionName').fill('Test a new goal')
                page.get_by_role("button",name="Evaluate",exact=True).click()
                page.get_by_role("button",name="Save decision",exact=True).click()
                page.get_by_role("button",name="Turn option into project",exact=True).click()
                page.get_by_role("button",name="Projects",exact=True).click()
                page.get_by_text("Test a new goal",exact=True).wait_for(timeout=5000)
                assert page.locator("iframe").count() == 0
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                page.get_by_role("button",name="Draft in Computer",exact=True).click()
                page.wait_for_url("**/computer/#/projects")
                assert "Test a new goal" in page.get_by_text("Intended project goal").locator("textarea").input_value()
                page.get_by_role("link",name="Source Lab",exact=True).click()
                page.get_by_role("heading",name="Work with your sources").wait_for()
                owner_field=page.get_by_label("Computer owner token")
                if owner_field.is_visible():
                    owner_field.fill(get_settings().admin_token)
                    page.get_by_role("button",name="Open Source Lab").click()
                page.get_by_text("No files yet.",exact=False).wait_for(timeout=12000)
                page.locator("#file").set_input_files({"name":"browser-demo.js","mimeType":"text/javascript","buffer":b"// world-garden\nconsole.log(6*7);\n"})
                page.get_by_role("button",name="Add source").click()
                page.get_by_role("heading",name="browser-demo.js").wait_for(timeout=25000)
                page.get_by_role("button",name="Run isolated JavaScript").click()
                page.get_by_text("Run completed. 11 processing stages recorded.").wait_for(timeout=10000)
                page.get_by_text("42",exact=True).wait_for()
                page.get_by_role("button",name="Search",exact=True).click()
                page.get_by_role("searchbox").fill("world garden")
                page.locator("#lookup").get_by_role("button",name="Search",exact=True).click()
                page.get_by_text("1 exact source passage.").wait_for(timeout=10000)
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                archive_bytes=BytesIO()
                with ZipFile(archive_bytes,"w") as archive:
                    archive.writestr("src/project.js","console.log('Reviewed, not run');")
                    archive.writestr("src/logic.py","def answer():\n    return 41\n")
                page.get_by_role("button",name="Project ZIP",exact=True).click()
                page.locator("#project-zip").set_input_files({"name":"fixture.zip","mimeType":"application/zip","buffer":archive_bytes.getvalue()})
                page.get_by_role("button",name="Inspect project ZIP").click()
                page.locator("#project-entries input").first.wait_for(timeout=15000)
                for field in page.locator("#project-entries input").all():field.check()
                page.locator("#zip-name").fill("Reviewed browser project")
                page.locator("#zip-consent").check()
                page.get_by_role("button",name="Create workspace from selected files").click()
                page.get_by_text("Created Reviewed browser project with 2 reviewed file(s).",exact=True).wait_for(timeout=15000)
                page.get_by_role("button",name="Workspaces",exact=True).click()
                page.locator("#project-name").select_option(label="Reviewed browser project",timeout=15000)
                page.get_by_role("button",name="List workspace files",exact=True).click()
                page.get_by_role("button",name="src/project.js",exact=True).click(timeout=15000)
                expect(page.locator("#project-text")).to_have_value("console.log('Reviewed, not run');")
                page.locator("#project-text").fill("console.log('New revision');")
                page.locator("#project-copy-name").fill("Reviewed browser project v2")
                page.get_by_role("button",name="Save edited workspace copy",exact=True).click()
                page.get_by_text("Saved Reviewed browser project v2. Original workspace unchanged.",exact=True).wait_for(timeout=15000)
                page.get_by_role("link",name="Foundry",exact=True).click()
                page.get_by_role("heading",name="TRIDENT Model Maker").wait_for()
                owner=page.get_by_label("Computer owner token")
                if owner.is_visible():
                    owner.fill(get_settings().admin_token)
                    page.get_by_role("button",name="Open Foundry").click()
                page.get_by_text("Local CPU runtime",exact=False).wait_for()
                page.get_by_label("Theme",exact=True).fill("Browser model proof")
                page.get_by_label("Role",exact=True).fill("Pattern reader")
                page.get_by_label("Direction",exact=True).fill("A reproducible test")
                page.get_by_role("button",name="Save design",exact=True).click()
                page.get_by_text("Local model design saved.").wait_for()
                page.get_by_role("button",name="Encounter ledger",exact=True).click()
                page.get_by_role("button",name="Initialize ledger",exact=True).wait_for()
                assert not page.get_by_role("heading",name="TRIDENT Model Maker").is_visible()
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                page.get_by_role("button",name="Local GGUF",exact=True).click()
                page.get_by_role("heading",name="Use local GGUF weights",exact=True).wait_for()
                page.get_by_role("button",name="Refresh local weights",exact=True).click()
                expect(page.locator("#gguf-status")).to_have_text(re.compile(r"Optional local llama.cpp runtime not installed.|No local weights are present."))
                page.get_by_role("button",name="Local images",exact=True).click()
                page.get_by_role("heading",name="Chitra Tiny",exact=True).wait_for()
                page.get_by_role("button",name="Check local files",exact=True).click()
                expect(page.locator("#chitra-status")).to_contain_text("Missing or wrong size")
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                if fixture:=os.environ.get("AUTOMIND_CHITRA_TEST_FILES"):
                    from unified.chitra_worker import FILES
                    for name in FILES:
                        target=root/"computer/foundry/local-chitra"/name
                        target.parent.mkdir(parents=True,exist_ok=True)
                        os.link(Path(fixture)/name,target)
                    page.get_by_role("button",name="Check local files",exact=True).click()
                    expect(page.locator("#chitra-status")).to_contain_text("Local files found.")
                    page.locator("#chitra-prompt").fill("a lighthouse on a rocky coast at sunset")
                    page.locator("#chitra-steps").fill("20")
                    page.locator("#chitra-approve").check()
                    page.get_by_role("button",name="Generate locally",exact=True).click()
                    expect(page.locator("#chitra-image")).to_be_visible(timeout=210000)
                    assert page.locator("#chitra-image").evaluate("(node) => node.decode().then(() => node.naturalWidth)") == 256
                    with page.expect_download() as transfer:
                        page.get_by_role("link",name="Save PNG",exact=True).click()
                    assert transfer.value.path().read_bytes().startswith(bytes.fromhex("89504e470d0a1a0a"))
                page.get_by_role("button",name="Code drafts",exact=True).click()
                page.get_by_role("heading",name="Model Weaver code drafts",exact=True).wait_for()
                page.get_by_role("button",name="Load workspaces and weights",exact=True).click()
                page.locator("#evolution-project").select_option(label="Reviewed browser project")
                page.locator("#evolution-path").select_option(label="src/logic.py")
                expect(page.locator("#evolution-source")).to_contain_text("return 41")
                page.get_by_role("button",name="Open draft history").click()
                expect(page.locator("#status")).to_have_text("No code drafts yet.")
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                page.get_by_role("link",name="Open storyboard and timeline").click()
                page.get_by_role("heading",name="Build a storyboard").wait_for()
                scene={"segments":[{"storyboardId":5,"video":{"url":"scene-a.mp4","durationSeconds":3},"subtitle":{"cues":[{"text":"First cue","startSeconds":1,"endSeconds":2}]}},{"storyboardId":9,"video":{"url":"https://example.invalid/scene-b.mp4","durationSeconds":2},"voice":{"url":"scene-b.wav","durationSeconds":2}}]}
                outside=[]
                def unexpected(request):
                    if request.url.startswith("https://example.invalid/"):outside.append(request.url)
                page.on("request",unexpected)
                page.get_by_text("Open an existing AID timeline",exact=True).click()
                page.locator("#timeline-file").set_input_files({"name":"fixture.json","mimeType":"application/json","buffer":json.dumps(scene).encode()})
                page.locator("#read-timeline button").click()
                expect(page.locator("#board-summary")).to_have_text("2 shots · 5.00 seconds · 1 caption cues · 2 media groups")
                page.get_by_role("button",name="Move earlier",exact=True).last.click()
                page.get_by_text("3.00s: First cue",exact=True).wait_for()
                with page.expect_download() as transfer:
                    page.get_by_role("button",name="Export composition plan").click()
                groups=json.loads(transfer.value.path().read_text())["groups"]
                assert [g["storyboardId"] for g in groups]==[9,5] and groups[0]["audioUrls"]==["scene-b.wav"]
                page.locator("#shot-video").fill("scene-c.mp4")
                page.locator("#shot-caption").fill("Third shot")
                page.get_by_role("button",name="Add shot",exact=True).click()
                page.get_by_role("heading",name="Shot 3 · ID 10",exact=True).wait_for()
                with page.expect_download() as transfer:
                    page.get_by_role("button",name="Export timeline",exact=True).click()
                assert len(json.loads(transfer.value.path().read_text())["segments"])==3
                assert not outside and page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                page.get_by_role("link",name="Foundry",exact=True).click()
                page.get_by_role("link",name="Exchange",exact=True).click()
                page.get_by_role("heading",name="Connect by choice").wait_for()
                owner=page.get_by_label("Computer owner token")
                if owner.is_visible():
                    owner.fill(get_settings().admin_token)
                    page.get_by_role("button",name="Open exchange").click()
                page.get_by_role("button",name="Make a file",exact=True).click()
                page.locator('#share-person').select_option(rid,timeout=10000)
                page.get_by_label("Display name or alias").fill("Offline alias")
                page.get_by_label("Skills to share").fill("editing")
                page.get_by_label("I approve these fields for a local exchange file").check()
                with page.expect_download() as transfer:
                    page.get_by_role("button",name="Make summary file").click()
                packet=json.loads(transfer.value.path().read_text())
                assert packet["profile"]["name"]=="Offline alias" and packet["profile"]["skills"]==["editing"]
                assert "birth_date" not in packet["profile"] and "design" not in packet["profile"]
                page.get_by_text("Summary file prepared. Nothing was sent.").wait_for()
                page.get_by_role("button",name="Local placement",exact=True).click()
                page.locator("#place-person").select_option(rid,timeout=10000)
                page.locator("#place-title").fill("Browser placement check")
                page.locator("#place-tags").fill("drawing")
                bytes_fixture=b"\x00\xff original bytes \r\n"
                page.locator("#place-file").set_input_files({"name":"placement-fixture.bin","mimeType":"application/octet-stream","buffer":bytes_fixture})
                page.locator("#allow-place").check()
                page.get_by_role("button",name="Save local placement").click()
                page.get_by_role("heading",name="Browser placement check").wait_for(timeout=15000)
                with page.expect_download() as transfer:
                    page.get_by_role("button",name="Download exact file").click()
                assert transfer.value.path().read_bytes()==bytes_fixture

                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                page.get_by_role("button",name="Direct sharing",exact=True).click()
                page.get_by_text("Pair a sender and review received files",exact=True).click()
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
                assert not errors,errors
                print("Phone-width Chromium passed: one navigation, no iframe, real BaZi chart, comparison, follow-up and draft check, native adaptive search, MyLife draft, owner sign-in, project creation, POP playbook and decision-to-Computer flow, Source Lab import, reviewed workspace ZIP and non-destructive editing, original AID storyboard and export, isolated run and source search, exact local file placement and retrieval, direct pairing controls, with optional GGUF controls, no document overflow.")
                browser.close()
        finally:
            server.should_exit=True
            worker.join(timeout=12)


if __name__ == "__main__":
    main()
