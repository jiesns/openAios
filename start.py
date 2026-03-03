#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
AIOS v1.0.0 启动脚本

启动 AIOS 系统的所有核心模块。
"""

import asyncio
import sys
import signal
import io
from pathlib import Path
from typing import Optional

# 设置标准输出编码为 UTF-8
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# 添加 src 到路径
sys.path.insert(0, str(Path(__file__).parent / "src"))

import yaml
from aios.monitoring import setup_logging, PerformanceMonitor
from aios.adapters import AdapterManager, HTTPAdapter
from aios.scheduler import CronManager


class AIOSSystem:
    """AIOS 系统主类"""
    
    def __init__(self, config_path: str = "config.yaml"):
        """
        初始化 AIOS 系统
        
        Args:
            config_path: 配置文件路径
        """
        self.config_path = config_path
        self.config = None
        self.running = False
        
        # 组件
        self.performance_monitor: Optional[PerformanceMonitor] = None
        self.adapter_manager: Optional[AdapterManager] = None
        self.scheduler: Optional[CronManager] = None
        
        # 信号处理
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def _signal_handler(self, signum, frame):
        """处理终止信号"""
        print("\n\n收到终止信号，正在关闭系统...")
        asyncio.create_task(self.stop())
    
    def load_config(self):
        """加载配置文件"""
        print(f"📖 加载配置文件: {self.config_path}")
        
        config_file = Path(self.config_path)
        if not config_file.exists():
            print(f"❌ 配置文件不存在: {self.config_path}")
            print("💡 提示: 请复制 config.example.yaml 为 config.yaml 并修改配置")
            sys.exit(1)
        
        with open(config_file, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)
        
        print("✅ 配置文件加载成功")
        return self.config
    
    def setup_directories(self):
        """创建必要的目录"""
        print("📁 创建必要的目录...")
        
        directories = [
            "data",
            "data/knowledge_graph",
            "data/cron",
            "data/pairing",
            "data/memory",
            "data/memory/daily",
            "data/backups",
            "logs",
            "workspace"
        ]
        
        for directory in directories:
            Path(directory).mkdir(parents=True, exist_ok=True)
        
        print("✅ 目录创建完成")
    
    def setup_logging(self):
        """配置日志系统"""
        print("📝 配置日志系统...")
        
        monitoring_config = self.config.get('monitoring', {})
        
        setup_logging(
            log_level=monitoring_config.get('log_level', 'INFO'),
            log_file=monitoring_config.get('log_file', './logs/aios.log'),
            console_output=monitoring_config.get('console_output', True),
            detailed=monitoring_config.get('detailed_logging', True),
            colored=monitoring_config.get('colored_output', True)
        )
        
        print("✅ 日志系统配置完成")
    
    def setup_monitoring(self):
        """配置监控系统"""
        if not self.config.get('monitoring', {}).get('enabled', True):
            print("⏭️  监控系统已禁用")
            return
        
        print("📊 启动监控系统...")
        
        monitoring_config = self.config.get('monitoring', {})
        
        self.performance_monitor = PerformanceMonitor(
            max_history=monitoring_config.get('max_history', 1000),
            retention_hours=monitoring_config.get('metrics_retention_hours', 24)
        )
        
        print("✅ 监控系统启动成功")
    
    async def setup_adapters(self):
        """配置适配器系统"""
        if not self.config.get('adapters', {}).get('enabled', True):
            print("⏭️  适配器系统已禁用")
            return
        
        print("🔌 启动适配器系统...")
        
        # 创建适配器管理器
        self.adapter_manager = AdapterManager(self.agent_callback)
        
        # HTTP 适配器
        http_config = self.config.get('adapters', {}).get('http', {})
        if http_config.get('enabled', True):
            http_adapter = HTTPAdapter(
                self.agent_callback,
                host=http_config.get('host', '0.0.0.0'),
                port=http_config.get('port', 8080)
            )
            self.adapter_manager.register_adapter(http_adapter)
            print(f"  ✅ HTTP 适配器已注册 (端口: {http_config.get('port', 8080)})")
        
        # 启动所有适配器
        results = await self.adapter_manager.start_all()
        
        success_count = sum(1 for v in results.values() if v)
        print(f"✅ 适配器系统启动成功 ({success_count}/{len(results)} 个适配器)")
    
    async def setup_scheduler(self):
        """配置定时任务系统"""
        if not self.config.get('scheduler', {}).get('enabled', True):
            print("⏭️  定时任务系统已禁用")
            return
        
        print("⏰ 启动定时任务系统...")
        
        scheduler_config = self.config.get('scheduler', {})
        
        self.scheduler = CronManager(
            agent_id="system",
            agent_callback=self.agent_callback,
            workspace_path=Path(scheduler_config.get('workspace_path', './data/cron'))
        )
        
        await self.scheduler.start()
        
        print("✅ 定时任务系统启动成功")
    
    async def agent_callback(self, user_id: str, content: str, platform: str) -> str:
        """
        代理回调函数
        
        Args:
            user_id: 用户 ID
            content: 消息内容
            platform: 平台名称
            
        Returns:
            响应内容
        """
        print(f"\n📨 收到消息:")
        print(f"  用户: {user_id}")
        print(f"  平台: {platform}")
        print(f"  内容: {content}")
        
        # 这里可以添加实际的 AI 处理逻辑
        response = f"收到您的消息: {content}"
        
        print(f"  响应: {response}\n")
        
        return response
    
    async def start(self):
        """启动系统"""
        print("\n" + "=" * 70)
        print("AIOS v1.0.0 System Starting...")
        print("=" * 70 + "\n")
        
        try:
            # 1. 加载配置
            self.load_config()
            
            # 2. 创建目录
            self.setup_directories()
            
            # 3. 配置日志
            self.setup_logging()
            
            # 4. 配置监控
            self.setup_monitoring()
            
            # 5. 启动适配器
            await self.setup_adapters()
            
            # 6. 启动定时任务
            await self.setup_scheduler()
            
            # 7. 启动性能监控
            if self.performance_monitor:
                await self.performance_monitor.start()
            
            self.running = True
            
            print("\n" + "=" * 70)
            print("AIOS v1.0.0 System Started Successfully!")
            print("=" * 70)
            
            # 显示系统信息
            self.print_system_info()
            
            # 保持运行
            print("\n💡 按 Ctrl+C 停止系统\n")
            
            while self.running:
                await asyncio.sleep(1)
        
        except Exception as e:
            print(f"\n❌ 系统启动失败: {e}")
            import traceback
            traceback.print_exc()
            await self.stop()
            sys.exit(1)
    
    async def stop(self):
        """停止系统"""
        if not self.running:
            return
        
        print("\n" + "=" * 70)
        print("AIOS v1.0.0 System Shutting Down...")
        print("=" * 70 + "\n")
        
        self.running = False
        
        try:
            # 停止定时任务
            if self.scheduler:
                print("⏰ 停止定时任务系统...")
                await self.scheduler.stop()
                print("✅ 定时任务系统已停止")
            
            # 停止适配器
            if self.adapter_manager:
                print("🔌 停止适配器系统...")
                await self.adapter_manager.stop_all()
                print("✅ 适配器系统已停止")
            
            # 停止监控
            if self.performance_monitor:
                print("📊 停止监控系统...")
                await self.performance_monitor.stop()
                print("✅ 监控系统已停止")
            
            print("\n" + "=" * 70)
            print("AIOS v1.0.0 System Shutdown Complete")
            print("=" * 70 + "\n")
        
        except Exception as e:
            print(f"\n❌ 系统关闭时出错: {e}")
            import traceback
            traceback.print_exc()
    
    def print_system_info(self):
        """打印系统信息"""
        print("\n" + "=" * 70)
        print("📋 系统信息")
        print("=" * 70)
        
        system_config = self.config.get('system', {})
        print(f"  Name: {system_config.get('name', 'AIOS')}")
        print(f"  Version: 1.0.0")
        print(f"  Environment: {system_config.get('environment', 'production')}")
        
        print("\n📦 已启用的模块:")
        
        if self.config.get('knowledge_graph', {}).get('enabled'):
            print("  ✅ 知识图谱系统")
        
        if self.config.get('browser', {}).get('enabled'):
            print("  ✅ 浏览器自动化")
        
        if self.config.get('voice', {}).get('enabled'):
            print("  ✅ 语音交互系统")
        
        if self.config.get('scheduler', {}).get('enabled'):
            print("  ✅ 定时任务系统")
        
        if self.config.get('monitoring', {}).get('enabled'):
            print("  ✅ 监控系统")
        
        if self.config.get('adapters', {}).get('enabled'):
            print("  ✅ 适配器系统")
        
        if self.config.get('pairing', {}).get('enabled'):
            print("  ✅ DM 配对安全")
        
        if self.config.get('memory', {}).get('enabled'):
            print("  ✅ 记忆系统")
        
        if self.config.get('heartbeat', {}).get('enabled'):
            print("  ✅ Heartbeat 唤醒")
        
        print("\n🌐 访问地址:")
        
        if self.adapter_manager:
            http_config = self.config.get('adapters', {}).get('http', {})
            if http_config.get('enabled'):
                port = http_config.get('port', 8080)
                print(f"  HTTP API: http://localhost:{port}")
        
        kg_config = self.config.get('knowledge_graph', {})
        if kg_config.get('enabled') and kg_config.get('enable_visualization'):
            viz_port = kg_config.get('visualization_port', 8050)
            print(f"  知识图谱可视化: http://localhost:{viz_port}")
        
        print("=" * 70)


async def main():
    """主函数"""
    # 创建系统实例
    system = AIOSSystem()
    
    # 启动系统
    await system.start()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n👋 再见！")
    except Exception as e:
        print(f"\n❌ 发生错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
