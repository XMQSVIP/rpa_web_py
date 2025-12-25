import threading
import time

from standalone_browser.bridge_server import start
from standalone_browser.client import BrowserAutomation


def run_bridge():
    start("0.0.0.0", 9082)


def main():
    t = threading.Thread(target=run_bridge, daemon=True)
    t.start()
    time.sleep(1)

    browser = BrowserAutomation(browser_type="chrome", bridge_url="http://127.0.0.1:9082")

    ok = browser.wait_ready(timeout=30)
    if not ok:
        raise RuntimeError("browser not connected: ensure extension VITE_APP_WS_URL=ws://127.0.0.1:9082/ws and loaded")

    title = browser.get_title()
    print("title:", title)

    url = browser.get_url()
    print("url:", url)

    el = browser.generate_element("cssSelector", "input[name='q']")
    target = el if isinstance(el, dict) else el[0]
    browser.input(target, "hello")

    btn = browser.generate_element("cssSelector", "input[type='submit']")
    target_btn = btn if isinstance(btn, dict) else btn[0]
    browser.click(target_btn)


if __name__ == "__main__":
    main()
