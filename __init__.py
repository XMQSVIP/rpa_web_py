"""
Standalone Browser Package
浏览器自动化工具包
"""

from .client import BrowserAutomation, PluginError

__all__ = ['BrowserAutomation', 'PluginError']
__version__ = '1.0.0'