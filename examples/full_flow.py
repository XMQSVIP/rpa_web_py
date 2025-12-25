import threading
import time
import os

from rpawb.bridge_server import start
from rpawb.client import BrowserAutomation


def run_bridge():
    start("0.0.0.0", 9082)


def main():
    t = threading.Thread(target=run_bridge, daemon=True)
    t.start()
    time.sleep(1)

    browser = BrowserAutomation(browser_type="chrome", bridge_url="http://127.0.0.1:9082")
    ok = browser.wait_ready(timeout=30)
    if not ok:
        raise RuntimeError("browser not connected")

    # browser.open_new_tab("https://www.baidu.com")
    # time.sleep(2)
    # browser.load_complete()

    el = browser.generate_element("cssSelector", "#chat-textarea")
    target = el if isinstance(el, dict) else el[0]
    browser.scroll_into_view(target)
    browser.input(target, "astron rpa")
    vv = browser.check_element(target)
    print(vv)
    print(browser.get_attrs(target))

    # btn = browser.generate_element("xpath", '//*[@id="chat-submit-button"]')
    # btn_target = btn if isinstance(btn, dict) else btn[0]
    # shot = browser.element_shot(btn_target)
    # out = os.path.join(os.getcwd(), "element.jpg")
    # path = browser.save_data_url(shot, out)
    # print("saved:", path)
    # browser.click(btn_target)


    # page = browser.capture_page()
    # outp = os.path.join(os.getcwd(), "page.jpg")
    # browser.save_data_url(page, outp)
    # print("saved:", outp)


if __name__ == "__main__":
    main()

