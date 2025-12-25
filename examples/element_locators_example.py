import threading
import time
import os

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
        raise RuntimeError("browser not connected")

    # 打开测试页面
    browser.open_new_tab("https://www.w3schools.com/html/html_tables.asp")
    time.sleep(2)
    browser.load_complete()

    print("=== 演示不同的元素定位方法 ===")
    
    # 1. 使用XPath定位元素
    print("\n1. 使用XPath定位元素:")
    try:
        table_element = browser.find_element_by_xpath("//table[@id='customers']")
        if isinstance(table_element, dict):
            print(f"  成功找到表格元素: {table_element.get('tag', 'unknown')}")
        else:
            print(f"  找到了多个元素，数量: {len(table_element)}")
    except Exception as e:
        print(f"  定位失败: {e}")

    # 2. 使用CSS选择器定位元素
    print("\n2. 使用CSS选择器定位元素:")
    try:
        search_input = browser.generate_element("cssSelector", "input[name='q']")
        if isinstance(search_input, dict):
            print(f"  成功找到搜索输入框: {search_input.get('tag', 'unknown')}")
        else:
            print(f"  找到了多个元素，数量: {len(search_input)}")
    except Exception as e:
        print(f"  定位失败: {e}")

    # 3. 使用属性定位元素
    print("\n3. 使用属性定位元素:")
    try:
        button_by_attr = browser.find_element_by_attribute("type", "submit")
        if isinstance(button_by_attr, dict):
            print(f"  成功找到提交按钮: {button_by_attr.get('tag', 'unknown')}")
        else:
            print(f"  找到了多个元素，数量: {len(button_by_attr)}")
    except Exception as e:
        print(f"  定位失败: {e}")

    # 4. 使用坐标定位元素
    print("\n4. 使用坐标定位元素:")
    try:
        # 首先获取一个元素的位置，然后用坐标定位它
        el = browser.generate_element("cssSelector", "h1")
        if isinstance(el, dict):
            pos = browser.get_element_pos(el)
            x, y = pos['x'], pos['y']
            el_by_coords = browser.find_element_by_coordinates(x + 10, y + 10)
            print(f"  通过坐标定位元素成功: {el_by_coords}")
    except Exception as e:
        print(f"  定位失败: {e}")

    # 5. 相对元素定位
    print("\n5. 相对元素定位:")
    try:
        base_el = browser.generate_element("cssSelector", "table#customers tr:first-child th:nth-child(1)")
        if isinstance(base_el, dict):
            # 获取相邻的元素
            sibling_el = browser.find_relative_element(base_el, "nextSibling")
            print(f"  成功找到相邻元素: {sibling_el}")
    except Exception as e:
        print(f"  定位失败: {e}")

    # 6. 表格数据操作
    print("\n6. 表格数据操作:")
    try:
        table_el = browser.generate_element("cssSelector", "table#customers")
        if isinstance(table_el, dict):
            # 获取表格数据
            table_data = browser.get_table_data(table_el)
            print(f"  表格数据行数: {len(table_data.get('rows', [])) if isinstance(table_data, dict) else 0}")
            
            # 批量获取表格数据
            batch_data = browser.table_data_batch(table_el)
            print(f"  批量数据获取成功: {batch_data is not None}")
    except Exception as e:
        print(f"  操作失败: {e}")

    # 7. 标签页操作
    print("\n7. 标签页操作:")
    try:
        # 获取所有标签页
        tabs = browser.get_all_tabs()
        print(f"  当前打开的标签页数量: {len(tabs) if isinstance(tabs, list) else 0}")
        
        # 获取当前标签页ID
        tab_id = browser.get_tab_id()
        print(f"  当前标签页ID: {tab_id}")
    except Exception as e:
        print(f"  操作失败: {e}")

    # 8. 页面截图
    print("\n8. 页面截图操作:")
    try:
        # 截取整个页面
        page_screenshot = browser.capture_page()
        if page_screenshot:
            out_path = os.path.join(os.getcwd(), "example_page_screenshot.png")
            saved_path = browser.save_data_url(page_screenshot, out_path)
            print(f"  页面截图已保存到: {saved_path}")
    except Exception as e:
        print(f"  截图失败: {e}")

    print("\n=== 示例结束 ===")


if __name__ == "__main__":
    main()