import asyncio
from playwright.async_api import async_playwright
import random
import json
import time
import argparse # 导入 argparse 库
from urllib.parse import urlparse, unquote




# pip install pysocks
# 
# pip install playwright
# playwright install
# playwright install-deps
#
# 运行方式：
# python3 click.py  --runs 10




def parse_proxy_string(proxy_string):
    try:
        # 使用 urlparse 解析代理字符串
        parsed_url = urlparse(proxy_string)

        # 检查是否包含用户名和密码
        if parsed_url.username and parsed_url.password:
            # unquote 用于解码 URL 编码的特殊字符，例如 %40
            username = unquote(parsed_url.username)
            password = unquote(parsed_url.password)
            server = f"{parsed_url.scheme}://{parsed_url.hostname}:{parsed_url.port}"
            
            return {
                "server": server,
                "username": username,
                "password": password
            }
        else:
            # 如果不包含用户名和密码，只返回 server
            server = proxy_string
            return {
                "server": server,
                "username": None,
                "password": None
            }

    except Exception as e:
        print(f"解析代理字符串时出错: {e}")
        return None
        
        
        
# 辅助函数：随机选择一个 User-Agent
CHROME_USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36',
]

async def simulate_ad_click(url, proxy1):
    # 使用 async_playwright 上下文管理器
    async with async_playwright() as p:
        
        # 1. 配置浏览器启动参数
        # 'chromium' 表示使用 Chromium 浏览器
        browser = await p.chromium.launch(
            headless=True,  # 启用无头模式 (不显示UI界面)
        )

            
        # 2. 创建一个新的上下文 (模拟干净的浏览器会话)
        context = await browser.new_context(
            user_agent=random.choice(CHROME_USER_AGENTS), # 设置随机User-Agent
            viewport={'width': 1920, 'height': 1080}, # 模拟标准屏幕分辨率
            locale='en-US', # 模拟语言设置
            ignore_https_errors=True, # 忽略SSL错误
            proxy=proxy1 
        )
        
        
        # 3. 创建一个新页面（标签页）
        page = await context.new_page()

        # 拦截不必要的资源
        await page.route(
            "**/*",
            lambda route: route.abort() if route.request.resource_type in ["image", "stylesheet", "font", "media"] else route.continue_()
        )



        # 4. 监听网络请求和响应，以打印详细日志
        page.on('request', lambda request: print(f"[请求] {request.method} {request.url}"))
        page.on('response', lambda response: print(f"[响应] {response.status} "))
        
        # 5. 访问初始URL
        print(f"\n--- 开始访问：{url} (通过代理: {proxy1}) ---")
        
        try:
            # 使用 goto 方法访问 URL
            # waitUntil='networkidle' 等待页面加载完成且网络空闲
            response = await page.goto(url, wait_until="domcontentloaded", timeout=4000)
            # 获取最终页面的响应状态码
            final_status_code = response.status
            # 判断状态码
            if final_status_code == 200:
                print(">>> 访问成功，得到200响应码，任务结束。")
                exit()
            
            # 6. 自动处理所有 HTTP 和 JavaScript 跳转
            # Playwright 会像真实浏览器一样，在内部自动处理所有跳转，直到最终页面加载完成。
            
            # 7. 模拟用户行为（可选，但推荐）
            # 增加随机延迟，模拟用户思考和页面加载时间
            await asyncio.sleep(random.uniform(3, 5))#5-10？
            
            # 模拟向下滚动 (让网站认为用户浏览了内容)
            await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            #await asyncio.sleep(2)
            
            # 8. 打印最终结果
            print("\n--- 最终状态 ---")
            print(f"最终 URL: {page.url}")
            print(f"页面标题: {await page.title()}")
            
            # 9. 打印最终的 Cookie
            #cookies = await context.cookies()
            #print("\n--- 最终 Cookie 信息 ---")
            #for cookie in cookies:
            #    print(f"Name: {cookie['name']}, Value: {cookie['value']}, Domain: {cookie['domain']}")

        except Exception as e:
            print(f"\n操作过程中发生错误：{e}")
            
        finally:
            # 10. 关闭浏览器
            await browser.close()
            print("\n--- 浏览器会话已结束 ---")




def main():
    # 创建一个参数解析器对象
    parser = argparse.ArgumentParser(description="Simulate ad clicks with rotating proxies.")
    
    # 添加命令行参数
    #parser.add_argument('--url', type=str, required=True, help='The URL to visit.')
    #parser.add_argument('--proxies', nargs='+', required=True, help='A list of proxies in http://user:pass@ip:port format.')
    parser.add_argument('--runs', type=int, default=1, help='Number of times to run the script for each proxy.')

    # 解析参数
    args = parser.parse_args()

    # 修改这两个参数
    PROXY_ADDRESS = f"http://com123456:J12345678@prem.us.iprocket.io:1233"
    OFFER_URL = "https://click-ecom.com/?a=2222&mt=5"  
    

    
    for i in range(args.runs):
        print(f"\n--- 开始第 {i+1} 次运行 ---")
        # 运行异步任务
        proxy1 = parse_proxy_string(PROXY_ADDRESS)
        asyncio.run(simulate_ad_click(OFFER_URL, proxy1))
        print(f"--- 第 {i+1} 次运行结束 ---")
    



 
    
# --- 执行主函数 ---
if __name__ == "__main__":
     main()
    
