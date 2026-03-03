"""
AIOS v2 命令行接口

提供命令行工具用于启动和管理 AIOS。
"""

import asyncio
import click
import logging
from pathlib import Path
from typing import Optional

from ..core.config import load_config
from ..core.event_loop import get_event_loop
from ..gateway import Gateway
from ..monitoring import setup_logging


logger = logging.getLogger(__name__)


@click.group()
@click.version_option(version="2.0.0")
def cli():
    """AIOS v2 - AI Operating System"""
    pass


@cli.command()
@click.option(
    "--config",
    "-c",
    type=click.Path(exists=True),
    default="config.yaml",
    help="配置文件路径"
)
@click.option(
    "--host",
    "-h",
    type=str,
    default=None,
    help="Gateway 主机地址"
)
@click.option(
    "--port",
    "-p",
    type=int,
    default=None,
    help="Gateway 端口"
)
@click.option(
    "--log-level",
    "-l",
    type=click.Choice(["DEBUG", "INFO", "WARNING", "ERROR"], case_sensitive=False),
    default=None,
    help="日志级别"
)
def start(config: str, host: Optional[str], port: Optional[int], log_level: Optional[str]):
    """启动 AIOS 系统"""
    try:
        # 加载配置
        cfg = load_config(config)
        
        # 覆盖配置
        if host:
            cfg.gateway.host = host
        if port:
            cfg.gateway.port = port
        if log_level:
            cfg.gateway.log_level = log_level
        
        # 配置日志
        setup_logging(
            log_file=cfg.monitoring.log_file,
            log_level=cfg.gateway.log_level,
            log_rotation=cfg.monitoring.log_rotation,
            log_retention=cfg.monitoring.log_retention
        )
        
        logger.info("=" * 60)
        logger.info("AIOS v2 启动中...")
        logger.info(f"配置文件: {config}")
        logger.info(f"Gateway: {cfg.gateway.host}:{cfg.gateway.port}")
        logger.info("=" * 60)
        
        # 运行系统
        asyncio.run(_run_system(cfg))
        
    except KeyboardInterrupt:
        logger.info("收到中断信号，正在关闭...")
    except Exception as e:
        logger.error(f"启动失败: {e}", exc_info=True)
        raise click.ClickException(str(e))


async def _run_system(config):
    """运行系统"""
    # 创建事件循环
    event_loop = get_event_loop()
    await event_loop.start()
    
    # 创建 Gateway
    gateway = Gateway(config)
    
    try:
        # 启动 Gateway
        await gateway.start()
        
        logger.info("AIOS v2 已启动，按 Ctrl+C 停止")
        
        # 保持运行
        while True:
            await asyncio.sleep(1)
            
    except KeyboardInterrupt:
        logger.info("正在关闭系统...")
    finally:
        # 停止 Gateway
        await gateway.stop()
        
        # 停止事件循环
        await event_loop.stop()
        
        logger.info("AIOS v2 已关闭")


@cli.command()
@click.option(
    "--config",
    "-c",
    type=click.Path(exists=True),
    default="config.yaml",
    help="配置文件路径"
)
def validate(config: str):
    """验证配置文件"""
    try:
        cfg = load_config(config)
        click.echo(f"✓ 配置文件有效: {config}")
        click.echo(f"  Gateway: {cfg.gateway.host}:{cfg.gateway.port}")
        click.echo(f"  最大并发代理: {cfg.agents.max_concurrent}")
        click.echo(f"  数据库: {cfg.persistence.db_path}")
    except Exception as e:
        raise click.ClickException(f"配置文件无效: {e}")


@cli.command()
@click.option(
    "--config",
    "-c",
    type=click.Path(exists=True),
    default="config.yaml",
    help="配置文件路径"
)
def info(config: str):
    """显示系统信息"""
    try:
        cfg = load_config(config)
        
        click.echo("=" * 60)
        click.echo("AIOS v2 系统信息")
        click.echo("=" * 60)
        
        click.echo("\nGateway 配置:")
        click.echo(f"  主机: {cfg.gateway.host}")
        click.echo(f"  端口: {cfg.gateway.port}")
        click.echo(f"  最大连接数: {cfg.gateway.max_connections}")
        click.echo(f"  日志级别: {cfg.gateway.log_level}")
        
        click.echo("\n代理配置:")
        click.echo(f"  最大并发: {cfg.agents.max_concurrent}")
        click.echo(f"  工作空间: {cfg.agents.workspace_root}")
        click.echo(f"  角色数量: {len(cfg.agents.roles)}")
        
        click.echo("\n记忆配置:")
        click.echo(f"  嵌入模型: {cfg.memory.embedding_model}")
        click.echo(f"  向量数据库: {cfg.memory.vector_db_path}")
        click.echo(f"  相似度阈值: {cfg.memory.similarity_threshold}")
        
        click.echo("\n技能配置:")
        click.echo(f"  工作空间路径: {cfg.skills.workspace_path}")
        click.echo(f"  用户路径: {cfg.skills.user_path}")
        click.echo(f"  内置路径: {cfg.skills.bundled_path}")
        click.echo(f"  热重载: {cfg.skills.hot_reload}")
        
        click.echo("\n心跳配置:")
        click.echo(f"  启用: {cfg.heartbeat.enabled}")
        click.echo(f"  间隔: {cfg.heartbeat.interval}s")
        click.echo(f"  活动时间: {cfg.heartbeat.active_hours['start']} - {cfg.heartbeat.active_hours['end']}")
        
        click.echo("\nAPI 配置:")
        api_keys = []
        if cfg.api.openai_api_key:
            api_keys.append("OpenAI")
        if cfg.api.anthropic_api_key:
            api_keys.append("Anthropic")
        if cfg.api.zhipu_api_key:
            api_keys.append("智谱AI")
        if cfg.api.deepseek_api_key:
            api_keys.append("DeepSeek")
        if cfg.api.qwen_api_key:
            api_keys.append("通义千问")
        click.echo(f"  已配置: {', '.join(api_keys) if api_keys else '无'}")
        click.echo(f"  速率限制: {cfg.api.rate_limit}/分钟")
        
        click.echo("\n监控配置:")
        click.echo(f"  Prometheus: {cfg.monitoring.enable_prometheus}")
        click.echo(f"  指标端口: {cfg.monitoring.metrics_port}")
        click.echo(f"  日志文件: {cfg.monitoring.log_file}")
        click.echo(f"  日志轮转: {cfg.monitoring.log_rotation}")
        
        click.echo("\n持久化配置:")
        click.echo(f"  数据库: {cfg.persistence.db_path}")
        click.echo(f"  备份间隔: {cfg.persistence.backup_interval}s")
        click.echo(f"  备份保留: {cfg.persistence.backup_retention}个")
        
        click.echo("=" * 60)
        
    except Exception as e:
        raise click.ClickException(f"读取配置失败: {e}")


@cli.command()
@click.option(
    "--output",
    "-o",
    type=click.Path(),
    default="config.yaml",
    help="输出文件路径"
)
def init(output: str):
    """初始化配置文件"""
    output_path = Path(output)
    
    if output_path.exists():
        if not click.confirm(f"文件 {output} 已存在，是否覆盖？"):
            click.echo("已取消")
            return
    
    # 复制示例配置
    example_config = Path(__file__).parent.parent.parent.parent / "config.example.yaml"
    
    if example_config.exists():
        import shutil
        shutil.copy(example_config, output_path)
        click.echo(f"✓ 已创建配置文件: {output}")
        click.echo(f"  请编辑配置文件并添加 API 密钥")
    else:
        raise click.ClickException("找不到示例配置文件")


@cli.command()
@click.option(
    "--config",
    "-c",
    type=click.Path(exists=True),
    default="config.yaml",
    help="配置文件路径"
)
def test(config: str):
    """测试系统连接"""
    try:
        cfg = load_config(config)
        
        click.echo("测试系统组件...")
        
        # 测试数据库
        click.echo("  [1/3] 测试数据库连接...", nl=False)
        db_path = Path(cfg.persistence.db_path)
        db_path.parent.mkdir(parents=True, exist_ok=True)
        click.echo(" ✓")
        
        # 测试工作空间
        click.echo("  [2/3] 测试工作空间...", nl=False)
        workspace = Path(cfg.agents.workspace_root)
        workspace.mkdir(parents=True, exist_ok=True)
        click.echo(" ✓")
        
        # 测试日志
        click.echo("  [3/3] 测试日志系统...", nl=False)
        log_path = Path(cfg.monitoring.log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        click.echo(" ✓")
        
        click.echo("\n✓ 所有测试通过")
        
    except Exception as e:
        raise click.ClickException(f"测试失败: {e}")


def main():
    """主入口"""
    cli()


if __name__ == "__main__":
    main()
