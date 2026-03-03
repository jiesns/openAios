"""
适配器系统示例

演示如何使用 AIOS v2 的适配器系统。
"""

import asyncio
import logging

from aios.adapters import AdapterManager
from aios.adapters.http_adapter import HTTPAdapter

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


async def agent_callback(user_id: str, content: str, platform: str) -> str:
    """
    模拟代理回调函数
    
    Args:
        user_id: 用户 ID
        content: 消息内容
        platform: 平台名称
        
    Returns:
        代理响应
    """
    print(f"\n[代理] 收到消息:")
    print(f"  用户: {user_id}")
    print(f"  平台: {platform}")
    print(f"  内容: {content}")
    
    # 模拟处理
    await asyncio.sleep(0.5)
    
    # 生成响应
    response = f"您好！我收到了您的消息：「{content}」"
    print(f"  响应: {response}\n")
    
    return response


async def example_http_adapter():
    """HTTP 适配器示例"""
    print("=" * 60)
    print("HTTP 适配器示例")
    print("=" * 60)
    
    # 创建 HTTP 适配器
    adapter = HTTPAdapter(
        agent_callback=agent_callback,
        host="127.0.0.1",
        port=8080
    )
    
    # 启动适配器
    await adapter.start()
    
    print(f"\n✅ HTTP 适配器已启动")
    print(f"   地址: http://127.0.0.1:8080")
    print(f"\n可以使用以下命令测试:")
    print(f'   curl -X POST http://127.0.0.1:8080/chat \\')
    print(f'        -H "Content-Type: application/json" \\')
    print(f'        -d \'{{"user_id": "user123", "message": "你好"}}\'')
    print(f"\n或访问健康检查:")
    print(f'   curl http://127.0.0.1:8080/health')
    
    # 运行一段时间
    print(f"\n⏳ 服务器运行中，按 Ctrl+C 停止...")
    
    try:
        # 保持运行
        while True:
            await asyncio.sleep(1)
    except KeyboardInterrupt:
        print(f"\n\n⚠️  收到停止信号")
    
    # 停止适配器
    await adapter.stop()
    print(f"✅ HTTP 适配器已停止")


async def example_adapter_manager():
    """适配器管理器示例"""
    print("\n" + "=" * 60)
    print("适配器管理器示例")
    print("=" * 60)
    
    # 创建管理器
    manager = AdapterManager(agent_callback=agent_callback)
    
    # 创建多个适配器
    http_adapter = HTTPAdapter(
        agent_callback=agent_callback,
        host="127.0.0.1",
        port=8080
    )
    
    # 注册适配器
    manager.register_adapter(http_adapter)
    
    print(f"\n✅ 已注册 {len(manager.adapters)} 个适配器")
    
    # 启动所有适配器
    await manager.start_all()
    
    print(f"\n✅ 所有适配器已启动")
    
    # 列出适配器状态
    adapters = manager.list_adapters()
    print(f"\n📋 适配器状态:")
    for platform, running in adapters.items():
        status = "运行中" if running else "已停止"
        print(f"  - {platform}: {status}")
    
    # 运行一段时间
    print(f"\n⏳ 运行 10 秒...")
    await asyncio.sleep(10)
    
    # 停止所有适配器
    await manager.stop_all()
    
    print(f"\n✅ 所有适配器已停止")


async def example_custom_adapter():
    """自定义适配器示例"""
    print("\n" + "=" * 60)
    print("自定义适配器示例")
    print("=" * 60)
    
    from aios.adapters import BaseAdapter, AdapterMessage
    
    class ConsoleAdapter(BaseAdapter):
        """控制台适配器"""
        
        async def start(self) -> None:
            self._running = True
            print(f"\n✅ 控制台适配器已启动")
            print(f"   输入消息开始对话，输入 'quit' 退出\n")
        
        async def stop(self) -> None:
            self._running = False
            print(f"\n✅ 控制台适配器已停止")
        
        async def send_message(self, user_id: str, content: str, **kwargs) -> bool:
            print(f"\n[助手] {content}\n")
            return True
        
        @property
        def platform_name(self) -> str:
            return "console"
        
        async def run_loop(self):
            """运行交互循环"""
            while self._running:
                try:
                    # 读取用户输入
                    user_input = await asyncio.get_event_loop().run_in_executor(
                        None,
                        input,
                        "[您] "
                    )
                    
                    if user_input.lower() == 'quit':
                        break
                    
                    if not user_input.strip():
                        continue
                    
                    # 创建消息
                    message = AdapterMessage(
                        user_id="console_user",
                        content=user_input,
                        platform="console"
                    )
                    
                    # 处理消息
                    await self.handle_message(message)
                    
                except EOFError:
                    break
                except Exception as e:
                    print(f"\n错误: {e}\n")
    
    # 创建并启动控制台适配器
    adapter = ConsoleAdapter(agent_callback=agent_callback)
    await adapter.start()
    
    # 运行交互循环
    await adapter.run_loop()
    
    # 停止适配器
    await adapter.stop()


async def main():
    """运行所有示例"""
    print("=" * 60)
    print("AIOS v2 适配器系统示例")
    print("=" * 60)
    
    # 选择示例
    print(f"\n请选择示例:")
    print(f"  1. HTTP 适配器")
    print(f"  2. 适配器管理器")
    print(f"  3. 自定义控制台适配器")
    
    choice = input(f"\n请输入选项 (1-3): ").strip()
    
    if choice == "1":
        await example_http_adapter()
    elif choice == "2":
        await example_adapter_manager()
    elif choice == "3":
        await example_custom_adapter()
    else:
        print(f"\n无效选项，运行默认示例（控制台适配器）")
        await example_custom_adapter()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print(f"\n\n程序已退出")
