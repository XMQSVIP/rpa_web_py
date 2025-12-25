"""
client.py
浏览器自动化客户端，用于与浏览器桥接服务通信并执行各种浏览器操作
"""
import json
from typing import Any, Dict, List, Union, Optional
import time
import requests


class PluginError(Exception):
    """插件错误异常类"""
    def __init__(self, code: str, message: str):
        self.code = code
        super().__init__(message)


def _parse_response(resp: requests.Response) -> Dict[str, Any]:
    """解析插件响应"""
    try:
        data = resp.json()
    except Exception:
        raise PluginError("5001", "invalid json response")
    if resp.status_code != 200:
        raise PluginError("5001", "http error")
    d = data.get("data")
    if not d:
        raise PluginError("5001", "empty response")
    code = d.get("code")
    if code and code != "0000":
        raise PluginError(code, d.get("msg", "error"))
    return d


class BridgeClient:
    """桥接客户端，用于与浏览器插件通信"""
    def __init__(self, base_url: str = "http://127.0.0.1:9082"):
        self.base_url = base_url.rstrip("/")

    def transition(self, key: str, data: Dict[str, Any], browser_type: str, timeout: int = 15) -> Any:
        """发送请求到浏览器插件并获取响应"""
        payload = {"key": key, "data": data, "browser_type": browser_type}
        url = f"{self.base_url}/browser/transition"
        resp = requests.post(url, json=payload, timeout=timeout)
        d = _parse_response(resp)
        return d.get("data")


class BrowserAutomation:
    """浏览器自动化类，提供各种浏览器操作方法"""
    def __init__(self, browser_type: str, bridge_url: str = "http://127.0.0.1:9082"):
        self.browser_type = browser_type
        self.client = BridgeClient(bridge_url)

    def wait_ready(self, timeout: int = 15, interval: int = 1) -> bool:
        """等待浏览器连接准备就绪"""
        end = time.time() + timeout
        import requests as _rq
        target = f"${self.browser_type}$"
        while time.time() < end:
            try:
                r = _rq.get(self.client.base_url + "/debug/connections", timeout=3)
                j = r.json()
                conns = j.get("connections", [])
                if target in conns:
                    return True
            except Exception:
                pass
            time.sleep(interval)
        return False

    def get_title(self) -> str:
        """获取当前页面标题"""
        data = self.client.transition("getTitle", {"": ""}, self.browser_type)
        return data

    def get_url(self) -> str:
        """获取当前页面URL"""
        data = self.client.transition("getUrl", {"": ""}, self.browser_type)
        return data

    def generate_element(self, locate_type: str, value: str) -> Union[Dict[str, Any], List[Dict[str, Any]]]:
        """生成元素定位信息"""
        data = self.client.transition("generateElement", {"type": locate_type, "value": value}, self.browser_type)
        return data

    def element_is_render(self, element_path: Dict[str, Any]) -> bool:
        """检查元素是否已渲染"""
        data = self.client.transition("elementIsRender", element_path, self.browser_type)
        return bool(data)

    def scroll_into_view(self, element_path: Dict[str, Any]) -> bool:
        """滚动到元素可见位置"""
        data = self.client.transition("scrollIntoView", element_path, self.browser_type)
        return bool(data)

    def get_element_pos(self, element_path: Dict[str, Any]) -> Dict[str, Any]:
        """获取元素位置信息"""
        data = self.client.transition("getElementPos", element_path, self.browser_type)
        return data

    def click(self, element_path: Dict[str, Any], button_type: str = "click") -> bool:
        """点击元素"""
        payload = {**element_path, "atomConfig": {"buttonType": button_type}}
        data = self.client.transition("clickElement", payload, self.browser_type)
        return bool(data)

    def input(self, element_path: Dict[str, Any], text: str) -> bool:
        """在元素中输入文本"""
        payload = {**element_path, "atomConfig": {"inputText": text}}
        data = self.client.transition("inputElement", payload, self.browser_type)
        return bool(data)

    def get_text(self, element_path: Dict[str, Any]) -> str:
        """获取元素文本内容"""
        data = self.client.transition("getElementText", element_path, self.browser_type)
        return data

    def open_new_tab(self, url: str) -> Any:
        """打开新标签页"""
        data = self.client.transition("openNewTab", {"url": url}, self.browser_type)
        return data

    def update_tab(self, url: str) -> Any:
        """更新当前标签页URL"""
        data = self.client.transition("updateTab", {"url": url}, self.browser_type)
        return data

    def load_complete(self) -> bool:
        """检查页面是否加载完成"""
        data = self.client.transition("loadComplete", {"": ""}, self.browser_type)
        return bool(data)

    def get_frames(self) -> Any:
        """获取页面所有框架信息"""
        data = self.client.transition("getFrames", {"": ""}, self.browser_type)
        return data

    def reset_zoom(self) -> Any:
        """重置页面缩放级别"""
        data = self.client.transition("resetZoom", {"": ""}, self.browser_type)
        return data

    def capture_screen(self) -> str:
        """截取整个屏幕"""
        data = self.client.transition("captureScreen", {"": ""}, self.browser_type)
        return data

    def capture_page(self) -> str:
        """截取整个页面"""
        data = self.client.transition("capturePage", {"": ""}, self.browser_type)
        return data

    def run_js(self, code: str, frame_url: Optional[str] = None) -> Any:
        """在页面中运行JavaScript代码"""
        payload = {"code": code}
        if frame_url:
            return self.client.transition("executeScriptOnFrame", {"url": frame_url, "code": code}, self.browser_type)
        return self.client.transition("runJS", payload, self.browser_type)

    def get_attrs(self, element_path: Dict[str, Any], operation: str, attr_name: str = "") -> Any:
        """获取元素属性"""
        payload = {**element_path, "atomConfig": {"operation": operation, "attrName": attr_name}}
        return self.client.transition("getElementAttrs", payload, self.browser_type)

    def set_attr(self, element_path: Dict[str, Any], attr_name: str, attr_value: str) -> bool:
        """设置元素属性"""
        payload = {**element_path, "atomConfig": {"attrName": attr_name, "attrValue": attr_value}}
        data = self.client.transition("setElementAttr", payload, self.browser_type)
        return bool(data)

    def remove_attr(self, element_path: Dict[str, Any], attr_name: str) -> bool:
        """移除元素属性"""
        payload = {**element_path, "atomConfig": {"attrName": attr_name}}
        data = self.client.transition("removeElementAttr", payload, self.browser_type)
        return bool(data)

    def get_checked(self, element_path: Dict[str, Any]) -> bool:
        """获取复选框或单选按钮的选中状态"""
        data = self.client.transition("getElementChecked", element_path, self.browser_type)
        return bool(data)

    def set_checked(self, element_path: Dict[str, Any], checked: bool, reverse: bool = False) -> bool:
        """设置复选框或单选按钮的选中状态"""
        payload = {**element_path, "atomConfig": {"checked": checked, "reverse": reverse}}
        data = self.client.transition("setElementChecked", payload, self.browser_type)
        return bool(data)

    def get_selected(self, element_path: Dict[str, Any], selected_only: bool = True) -> Any:
        """获取下拉框的选中项"""
        payload = {**element_path, "atomConfig": {"option": "selected" if selected_only else "_"}}
        return self.client.transition("getElementSelected", payload, self.browser_type)

    def set_selected(self, element_path: Dict[str, Any], pattern: str, value: str = "", index_value: int = 0) -> bool:
        """设置下拉框的选中项"""
        payload = {**element_path, "atomConfig": {"value": value, "pattern": pattern, "indexValue": index_value}}
        data = self.client.transition("setElementSelected", payload, self.browser_type)
        return bool(data)

    def get_table_data(self, element_path: Dict[str, Any]) -> Any:
        """获取表格数据"""
        return self.client.transition("getTableData", element_path, self.browser_type)

    def scroll_window(self, element_path: Optional[Dict[str, Any]] = None, scroll_to: str = "top", axis: str = "y", scroll_x: int = 0, scroll_y: int = 0) -> bool:
        """滚动窗口"""
        payload = {"atomConfig": {"scrollTo": scroll_to, "scrollAxis": axis, "scrollX": scroll_x, "scrollY": scroll_y}}
        if element_path:
            payload = {**element_path, **payload}
        data = self.client.transition("scrollWindow", payload, self.browser_type)
        return bool(data)

    def element_shot(self, element_path: Dict[str, Any]) -> str:
        """截取元素图片"""
        data = self.client.transition("elementShot", element_path, self.browser_type)
        return data

    def save_data_url(self, data_url: str, file_path: str) -> str:
        """保存数据URL到文件"""
        if data_url.startswith("data:image/jpeg;base64,"):
            b64 = data_url.replace("data:image/jpeg;base64,", "")
        elif data_url.startswith("data:image/png;base64,"):
            b64 = data_url.replace("data:image/png;base64,", "")
        else:
            b64 = data_url
        import base64
        with open(file_path, "wb") as f:
            f.write(base64.b64decode(b64))
        return file_path

    # 新增方法 - 标签页相关操作
    def reload_tab(self) -> bool:
        """重新加载当前标签页"""
        data = self.client.transition("reloadTab", {"": ""}, self.browser_type)
        return bool(data)
    
    def stop_load(self) -> bool:
        """停止加载当前页面"""
        data = self.client.transition("stopLoad", {"": ""}, self.browser_type)
        return bool(data)
    
    def close_tab(self, url: Optional[str] = None, tab_id: Optional[int] = None) -> bool:
        """关闭标签页"""
        payload = {}
        if url:
            payload["url"] = url
        if tab_id:
            payload["id"] = tab_id
        data = self.client.transition("closeTab", payload, self.browser_type)
        return bool(data)
    
    def switch_tab(self, url: Optional[str] = None, title: Optional[str] = None, tab_id: Optional[int] = None) -> Any:
        """切换标签页"""
        payload = {}
        if url:
            payload["url"] = url
        if title:
            payload["title"] = title
        if tab_id:
            payload["id"] = tab_id
        return self.client.transition("switchTab", payload, self.browser_type)
    
    def get_all_tabs(self) -> Any:
        """获取所有标签页信息"""
        return self.client.transition("getAllTabs", {"": ""}, self.browser_type)
    
    def backward(self) -> bool:
        """后退到上一个页面"""
        data = self.client.transition("backward", {"": ""}, self.browser_type)
        return bool(data)
    
    def forward(self) -> bool:
        """前进到下一个页面"""
        data = self.client.transition("forward", {"": ""}, self.browser_type)
        return bool(data)
    
    def max_window(self) -> bool:
        """最大化浏览器窗口"""
        data = self.client.transition("maxWindow", {"": ""}, self.browser_type)
        return bool(data)
    
    def min_window(self) -> bool:
        """最小化浏览器窗口"""
        data = self.client.transition("minWindow", {"": ""}, self.browser_type)
        return bool(data)
    
    def get_tab_id(self) -> int:
        """获取当前标签页ID"""
        return self.client.transition("getTabId", {"": ""}, self.browser_type)
    
    # 新增方法 - 元素相关操作
    def get_element(self, x: Optional[int] = None, y: Optional[int] = None) -> Any:
        """获取元素信息"""
        payload = {}
        if x is not None and y is not None:
            payload["x"] = x
            payload["y"] = y
        return self.client.transition("getElement", payload, self.browser_type)
    
    def check_element(self, element_path: Dict[str, Any]) -> Any:
        """检查元素"""
        return self.client.transition("checkElement", element_path, self.browser_type)
    
    def element_is_ready(self, element_path: Dict[str, Any]) -> bool:
        """检查元素是否准备就绪"""
        data = self.client.transition("elementIsReady", element_path, self.browser_type)
        return bool(data)
    
    def element_is_table(self, element_path: Optional[Dict[str, Any]] = None) -> bool:
        """检查元素是否为表格"""
        payload = element_path if element_path else {}
        data = self.client.transition("elementIsTable", payload, self.browser_type)
        return bool(data.get("isTable", False))
    
    def similar_element(self, element_path: Dict[str, Any]) -> Any:
        """获取相似元素"""
        return self.client.transition("similarElement", element_path, self.browser_type)
    
    def get_similar_iterator(self, element_path: Dict[str, Any], index: int = 0, count: int = 1) -> Any:
        """获取相似元素迭代器（index/count 顶层字段），对应 key: getSimilarIterator"""
        payload = {**element_path, "index": index, "count": count}
        return self.client.transition("getSimilarIterator", payload, self.browser_type)
    
    def get_relative_element(self, element_path: Dict[str, Any], relative_options: Dict[str, Any]) -> Any:
        """获取相对位置元素（relativeOptions 顶层字段），对应 key: getRelativeElement"""
        payload = {**element_path, "relativeOptions": relative_options}
        return self.client.transition("getRelativeElement", payload, self.browser_type)

    def active_tab(self, url: str) -> bool:
        """激活指定 URL 的标签，对应 key: activeTab"""
        data = self.client.transition("activeTab", {"url": url}, self.browser_type)
        return bool(data)

    def get_active_tab(self) -> Any:
        """获取当前活动标签信息，对应 key: getActiveTab"""
        return self.client.transition("getActiveTab", {"": ""}, self.browser_type)

    def get_ext_frames(self) -> Any:
        """获取扩展可见帧列表，对应 key: getExtFrames"""
        return self.client.transition("getExtFrames", {"": ""}, self.browser_type)
    
    # 新增方法 - 表格数据批量处理
    def table_data_batch(self, element_path: Dict[str, Any]) -> Any:
        """批量获取表格数据"""
        return self.client.transition("tableDataBatch", element_path, self.browser_type)
    
    def table_column_data_batch(self, element_path: Dict[str, Any]) -> Any:
        """批量获取表格列数据"""
        return self.client.transition("tableColumnDataBatch", element_path, self.browser_type)
    
    def similar_batch(self, element_path: Dict[str, Any]) -> Any:
        """批量获取相似元素数据"""
        return self.client.transition("similarBatch", element_path, self.browser_type)

    def simalar_list_batch(self, element_path: Dict[str, Any]) -> Any:
        """批量获取相似元素列表（注意：key 拼写为 simalarListBatch）"""
        return self.client.transition("simalarListBatch", element_path, self.browser_type)
    
    def table_header_batch(self, element_path: Dict[str, Any]) -> Any:
        """批量获取表格头部数据"""
        return self.client.transition("tableHeaderBatch", element_path, self.browser_type)
    
    def get_batch_data(self, element_path: Dict[str, Any], produce_type: str = "table") -> Any:
        """获取批量数据（table/similar），对应 key: getBatchData"""
        payload = {**element_path, "produceType": produce_type}
        return self.client.transition("getBatchData", payload, self.browser_type)
    
    # 新增方法 - Cookie操作
    def get_cookie(self, url: str, name: Optional[str] = None) -> Any:
        """获取Cookie"""
        payload = {"url": url}
        if name:
            payload["name"] = name
        return self.client.transition("getCookie", payload, self.browser_type)
    
    def remove_cookie(self, url: str, name: str) -> bool:
        """移除Cookie"""
        payload = {"url": url, "name": name}
        data = self.client.transition("removeCookie", payload, self.browser_type)
        return bool(data)

    def set_cookies(self, cookies: Union[Dict[str, Any], List[Dict[str, Any]]]) -> bool:
        """设置Cookie（支持单个或数组），对应 key: setCookies

        结构示例：
        {"name":"sid","value":"abc","url":"https://example.com","domain":"example.com","path":"/","expirationDate":1730000000}
        """
        data = self.client.transition("setCookies", cookies if isinstance(cookies, list) else cookies, self.browser_type)
        return bool(data)
    
    # 新增方法 - 其他功能
    def scroll_to_top(self, element_path: Optional[Dict[str, Any]] = None) -> bool:
        """滚动到页面顶部"""
        payload = element_path if element_path else {}
        data = self.client.transition("scrollToTop", payload, self.browser_type)
        return bool(data)
    
    def high_light_column(self, element_path: Dict[str, Any], produce_type: str, column_index: int) -> Any:
        """高亮显示列（table/similar + 列序号），对应 key: highLightColumn"""
        payload = {**element_path, "produceType": produce_type, "columnIndex": column_index}
        return self.client.transition("highLightColumn", payload, self.browser_type)

    def element_from_select(self, element_path: Dict[str, Any]) -> Any:
        """从元素选取器返回候选元素列表，对应 key: elementFromSelect"""
        return self.client.transition("elementFromSelect", element_path, self.browser_type)

    def background_inject(self) -> Any:
        """后台脚本注入就绪确认，对应 key: backgroundInject"""
        return self.client.transition("backgroundInject", {"": ""}, self.browser_type)

    def content_inject(self) -> Any:
        """内容脚本注入就绪确认，对应 key: contentInject"""
        return self.client.transition("contentInject", {"": ""}, self.browser_type)

    def current_extension(self) -> Any:
        """获取当前扩展信息，对应 key: currentExtension"""
        return self.client.transition("currentExtension", {"": ""}, self.browser_type)
    
    # contentInject.ts 中新增的方法
    def get_frame_position(self, url: str = "", iframe_xpath: str = "") -> Any:
        """获取框架位置"""
        payload = {"url": url, "iframeXpath": iframe_xpath}
        return self.client.transition("getFramePosition", payload, self.browser_type)
    
    def get_frame_info(self, frame_id: int) -> Any:
        """获取框架信息"""
        payload = {"frameId": frame_id}
        return self.client.transition("getFrameInfo", payload, self.browser_type)
    
    def get_iframe_element(self, x: int, y: int) -> Any:
        """获取iframe元素"""
        payload = {"x": x, "y": y}
        return self.client.transition("getIframeElement", payload, self.browser_type)
    
    def full_page_rect(self) -> Any:
        """获取完整页面矩形信息"""
        return self.client.transition("fullPageRect", {"": ""}, self.browser_type)
    
    def get_dpr(self) -> float:
        """获取设备像素比"""
        data = self.client.transition("getDPR", {"": ""}, self.browser_type)
        return data.get("dpr", 1.0)
    
    # 基于XPath的元素定位方法
    def find_element_by_xpath(self, xpath: str) -> Union[Dict[str, Any], List[Dict[str, Any]]]:
        """通过XPath查找元素
        
        Args:
            xpath: XPath表达式
            
        Returns:
            元素对象或元素对象列表
        """
        return self.generate_element("xpath", xpath)
    
    # 基于元素路径的定位方法
    def find_element_by_path(self, path_dirs: List[Dict[str, Any]]) -> Dict[str, Any]:
        """通过元素路径查找元素
        
        Args:
            path_dirs: 元素路径信息
            
        Returns:
            元素对象
        """
        payload = {"pathDirs": path_dirs}
        return self.client.transition("getElement", payload, self.browser_type)
    
    # 基于坐标定位元素
    def find_element_by_coordinates(self, x: int, y: int) -> Any:
        """通过坐标查找元素
        
        Args:
            x: X坐标
            y: Y坐标
            
        Returns:
            元素对象
        """
        return self.get_element(x, y)
    
    # 基于元素属性定位
    def find_element_by_attribute(self, attribute_name: str, attribute_value: str) -> Union[Dict[str, Any], List[Dict[str, Any]]]:
        """通过属性名和属性值查找元素
        
        Args:
            attribute_name: 属性名称
            attribute_value: 属性值
            
        Returns:
            元素对象或元素对象列表
        """
        # 构造CSS选择器
        css_selector = f"[{attribute_name}='{attribute_value}']"
        return self.generate_element("cssSelector", css_selector)
    
    # Shadow DOM元素定位
    def find_element_in_shadow_dom(self, shadow_path: str) -> Union[Dict[str, Any], List[Dict[str, Any]]]:
        """在Shadow DOM中查找元素
        
        Args:
            shadow_path: Shadow DOM路径
            
        Returns:
            元素对象或元素对象列表
        """
        # 这需要插件支持，通过特殊的shadowPath参数传递
        data = self.client.transition("getElement", {"shadowPath": shadow_path}, self.browser_type)
        return data
    
    # iframe内元素定位
    def find_element_in_iframe(self, iframe_xpath: str, element_xpath: str) -> Dict[str, Any]:
        """在特定iframe中查找元素
        
        Args:
            iframe_xpath: iframe的XPath
            element_xpath: 元素的XPath
            
        Returns:
            元素对象
        """
        payload = {
            "iframeXpath": iframe_xpath,
            "xpath": element_xpath
        }
        return self.client.transition("getElement", payload, self.browser_type)
    
    # 相对元素定位
    def find_relative_element(self, base_element: Dict[str, Any], relative_type: str, **kwargs) -> Any:
        """查找相对于基准元素的元素（父元素、子元素、兄弟元素等）
        
        Args:
            base_element: 基准元素
            relative_type: 相对类型 ('parent', 'child', 'nextSibling', 'prevSibling'等)
            **kwargs: 其他参数
            
        Returns:
            元素对象
        """
        relative_options = {
            "relativeType": relative_type,
            **kwargs
        }
        return self.get_relative_element(base_element, relative_options)
