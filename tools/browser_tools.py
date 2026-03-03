import asyncio
import os
from playwright.async_api import async_playwright
import config
from tools.registry import tool

_browser_context = None
_playwright = None

async def get_browser():
    global _browser_context, _playwright
    if _browser_context:
        return _browser_context

    _playwright = await async_playwright().start()
    
    if not os.path.exists(config.BROWSER_PROFILE_DIR):
        os.makedirs(config.BROWSER_PROFILE_DIR)

    _browser_context = await _playwright.chromium.launch_persistent_context(
        user_data_dir=config.BROWSER_PROFILE_DIR,
        headless=False,
        args=["--remote-debugging-port=9222"],
        no_viewport=True,
    )
    return _browser_context

@tool(
    name="navigate",
    description="Navigate the browser to a specific URL.",
    parameters={
        "type": "object",
        "properties": {
            "url": {"type": "string", "description": "The URL to visit"}
        },
        "required": ["url"]
    }
)
async def navigate(url: str) -> str:
    try:
        context = await get_browser()
        page = context.pages[0] if context.pages else await context.new_page()
        await page.goto(url, wait_until="domcontentloaded", timeout=30000)
        return f"✅ Navigated to: {url}"
    except Exception as e:
        return f"❌ Navigation failed: {str(e)}"

@tool(
    name="click",
    description="Click an element on the page using a CSS selector.",
    parameters={
        "type": "object",
        "properties": {
            "selector": {"type": "string", "description": "CSS selector to click"}
        },
        "required": ["selector"]
    }
)
async def click(selector: str) -> str:
    try:
        context = await get_browser()
        page = context.pages[0]
        await page.click(selector, timeout=5000)
        return f"✅ Clicked: {selector}"
    except Exception as e:
        return f"❌ Click failed: {str(e)}"

@tool(
    name="type_text",
    description="Type text into an element.",
    parameters={
        "type": "object",
        "properties": {
            "selector": {"type": "string", "description": "CSS selector to type into"},
            "text": {"type": "string", "description": "The text to type"}
        },
        "required": ["selector", "text"]
    }
)
async def type_text(selector: str, text: str) -> str:
    try:
        context = await get_browser()
        page = context.pages[0]
        await page.fill(selector, text, timeout=5000)
        return f"✅ Typed into {selector}"
    except Exception as e:
        return f"❌ Type failed: {str(e)}"

@tool(
    name="get_page_content",
    description="Get the current page's simplified text content.",
    parameters={
        "type": "object",
        "properties": {}
    }
)
async def get_page_content() -> str:
    try:
        context = await get_browser()
        page = context.pages[0]
        content = await page.content()
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(content, 'html.parser')
        for script in soup(["script", "style"]):
            script.decompose()
        text = soup.get_text(separator=' ', strip=True)
        return text[:5000]
    except Exception as e:
        return f"❌ Failed to get content: {str(e)}"
