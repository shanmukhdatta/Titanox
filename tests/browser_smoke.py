"""Optional UI smoke check: run from the repo with Python Playwright and Chromium."""
from __future__ import annotations
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request

from playwright.sync_api import sync_playwright, expect


def main():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1",0))
        port=sock.getsockname()[1]
    root=f"http://127.0.0.1:{port}"
    with tempfile.TemporaryDirectory() as t:
        db=Path(t)/"browser.sqlite3"
        proc=subprocess.Popen([sys.executable,"-m","titanox","--port",str(port),"--db",str(db)],
                              stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        try:
            for i in range(60):
                try:
                    with urllib.request.urlopen(root+"/api/health",timeout=.3) as resp:
                        assert resp.status==200
                    break
                except OSError:
                    if proc.poll() is not None:
                        raise RuntimeError("Titanox did not start.")
                    time.sleep(.075)
            else:
                raise RuntimeError("Titanox did not become healthy.")
            with sync_playwright() as p:
                exe=os.environ.get("TITANOX_TEST_CHROMIUM")
                kwargs={"executable_path":exe} if exe else {}
                browser=p.chromium.launch(headless=True,**kwargs)
                page=browser.new_page(viewport={"width":1300,"height":980})
                errors=[]
                page.on("pageerror",lambda e:errors.append(str(e)))
                page.goto(root)
                expect(page.get_by_role("heading",name="Show the evidence behind your decision.")).to_be_visible()
                page.get_by_label("Source material").select_option("conflict")
                page.get_by_role("button",name="Load and evaluate example").click()
                expect(page.locator(".result-card .status")).to_have_text("Conflicting evidence")
                page.get_by_role("button",name="Open source").first.click()
                expect(page.get_by_role("link",name="Download original")).to_be_visible()
                page.get_by_role("button",name="Close dialog").click()
                with page.expect_download() as info:
                    page.get_by_role("link",name="Export JSON").click()
                target=Path(t)/"report.json"; info.value.save_as(target)
                assert '"disposition":"CONFLICT"' in target.read_text()
                page.get_by_role("button",name="New workspace").click()
                page.get_by_label("Workspace name").fill("Inspection smoke")
                page.get_by_role("dialog").get_by_role("button",name="Create workspace").click()
                expect(page.get_by_role("heading",name="Inspection smoke")).to_be_visible()
                page.get_by_role("button",name="Add a source").click()
                page.get_by_label("Source file").set_input_files({
                    "name":"fictional.csv","mimeType":"text/csv","buffer":b"field,value,unit\ncase.hours,93,h\n"
                })
                page.get_by_role("button",name="Import source",exact=True).click()
                expect(page.get_by_text("Source version saved.")).to_be_visible()
                page.get_by_label("Decision type").select_option("fact")
                page.get_by_label("What do you want to verify?").fill("What is the recorded hours value?")
                page.get_by_label("Fact key").fill("case.hours")
                page.get_by_role("button",name="Evaluate evidence").click()
                expect(page.get_by_text("93 h",exact=True)).to_be_visible()
                expect(page.locator(".result-card .status")).to_have_text("Grounded fact")
                page.reload()
                expect(page.get_by_role("heading",name="Inspection smoke")).to_be_visible()
                page.get_by_role("button",name="Grounded fact").click()
                expect(page.get_by_text("93 h",exact=True)).to_be_visible()
                page.set_viewport_size({"width":393,"height":850})
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                assert not errors,errors
                browser.close()
        finally:
            proc.terminate()
            proc.wait(timeout=10)
    print("Chromium smoke passed: demo conflict, provenance, export, upload, grounded fact, persistence, mobile layout.")


if __name__=="__main__":
    main()
