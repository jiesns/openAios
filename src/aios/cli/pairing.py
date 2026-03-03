"""配对系统 CLI 命令"""

import asyncio
import sys
from pathlib import Path
from typing import Optional

import click

from aios.pairing import PairingSystem


def get_pairing_system(storage_path: Optional[str] = None) -> PairingSystem:
    """获取配对系统实例"""
    if storage_path is None:
        storage_path = "data/pairing"
    
    system = PairingSystem(
        storage_path=Path(storage_path),
        default_policy="pairing",
        code_expiry_hours=24
    )
    
    return system


@click.group()
def pairing():
    """配对系统管理命令"""
    pass


@pairing.command()
@click.option('--channel', '-c', help='按通道过滤')
@click.option('--storage', '-s', help='存储路径', default=None)
def list(channel: Optional[str], storage: Optional[str]):
    """列出待审批的配对请求"""
    async def _list():
        system = get_pairing_system(storage)
        await system.initialize()
        
        requests = await system.list_pending_requests(channel)
        
        if not requests:
            click.echo("没有待审批的配对请求。")
            return
        
        click.echo(f"\n待审批配对请求 ({len(requests)} 个):\n")
        click.echo("=" * 80)
        
        for req in requests:
            click.echo(f"配对码: {req['code']}")
            click.echo(f"用户 ID: {req['user_id']}")
            click.echo(f"通道: {req['channel']}")
            click.echo(f"创建时间: {req['created_at']}")
            if req.get('metadata'):
                click.echo(f"元数据: {req['metadata']}")
            click.echo("-" * 80)
    
    asyncio.run(_list())


@pairing.command()
@click.argument('code')
@click.option('--storage', '-s', help='存储路径', default=None)
@click.option('--operator', '-o', help='操作者', default='cli')
def approve(code: str, storage: Optional[str], operator: str):
    """批准配对请求"""
    async def _approve():
        system = get_pairing_system(storage)
        await system.initialize()
        
        success = await system.approve_pairing(code, operator=operator)
        
        if success:
            click.echo(f"✅ 成功批准配对请求: {code}")
        else:
            click.echo(f"❌ 批准失败: 配对请求 {code} 不存在", err=True)
            sys.exit(1)
    
    asyncio.run(_approve())


@pairing.command()
@click.argument('code')
@click.option('--storage', '-s', help='存储路径', default=None)
@click.option('--operator', '-o', help='操作者', default='cli')
def reject(code: str, storage: Optional[str], operator: str):
    """拒绝配对请求"""
    async def _reject():
        system = get_pairing_system(storage)
        await system.initialize()
        
        success = await system.reject_pairing(code, operator=operator)
        
        if success:
            click.echo(f"✅ 成功拒绝配对请求: {code}")
        else:
            click.echo(f"❌ 拒绝失败: 配对请求 {code} 不存在", err=True)
            sys.exit(1)
    
    asyncio.run(_reject())


@pairing.group()
def whitelist():
    """白名单管理"""
    pass


@whitelist.command('list')
@click.argument('channel')
@click.option('--storage', '-s', help='存储路径', default=None)
def whitelist_list(channel: str, storage: Optional[str]):
    """查看通道的白名单"""
    async def _list():
        system = get_pairing_system(storage)
        await system.initialize()
        
        users = system._whitelist.get(channel, [])
        
        if not users:
            click.echo(f"通道 {channel} 的白名单为空。")
            return
        
        click.echo(f"\n通道 {channel} 的白名单 ({len(users)} 个用户):\n")
        click.echo("=" * 80)
        
        for user_id in users:
            click.echo(f"  - {user_id}")
        
        click.echo("=" * 80)
    
    asyncio.run(_list())


@whitelist.command('remove')
@click.argument('channel')
@click.argument('user_id')
@click.option('--storage', '-s', help='存储路径', default=None)
@click.option('--operator', '-o', help='操作者', default='cli')
def whitelist_remove(channel: str, user_id: str, storage: Optional[str], operator: str):
    """从白名单移除用户"""
    async def _remove():
        system = get_pairing_system(storage)
        await system.initialize()
        
        success = await system.remove_from_whitelist(user_id, channel, operator=operator)
        
        if success:
            click.echo(f"✅ 成功从白名单移除用户: {user_id} (通道: {channel})")
        else:
            click.echo(f"❌ 移除失败: 用户 {user_id} 不在通道 {channel} 的白名单中", err=True)
            sys.exit(1)
    
    asyncio.run(_remove())


@pairing.group()
def policy():
    """策略管理"""
    pass


@policy.command('get')
@click.argument('channel')
@click.option('--storage', '-s', help='存储路径', default=None)
def policy_get(channel: str, storage: Optional[str]):
    """获取通道的配对策略"""
    async def _get():
        system = get_pairing_system(storage)
        await system.initialize()
        
        current_policy = system.get_policy(channel)
        
        click.echo(f"\n通道 {channel} 的配对策略: {current_policy}\n")
        
        # 显示策略说明
        policy_desc = {
            "pairing": "需要配对批准",
            "open": "开放模式，所有用户可访问",
            "closed": "关闭模式，只允许白名单用户"
        }
        
        click.echo(f"说明: {policy_desc.get(current_policy, '未知策略')}")
    
    asyncio.run(_get())


@policy.command('set')
@click.argument('channel')
@click.argument('policy_name', type=click.Choice(['pairing', 'open', 'closed']))
@click.option('--storage', '-s', help='存储路径', default=None)
@click.option('--operator', '-o', help='操作者', default='cli')
def policy_set(channel: str, policy_name: str, storage: Optional[str], operator: str):
    """设置通道的配对策略"""
    async def _set():
        system = get_pairing_system(storage)
        await system.initialize()
        
        old_policy = system.get_policy(channel)
        success = system.set_policy(channel, policy_name, operator=operator)
        
        if success:
            click.echo(f"✅ 成功设置策略: {channel}")
            click.echo(f"   旧策略: {old_policy}")
            click.echo(f"   新策略: {policy_name}")
        else:
            click.echo(f"❌ 设置策略失败", err=True)
            sys.exit(1)
    
    asyncio.run(_set())


@pairing.command()
@click.option('--storage', '-s', help='存储路径', default=None)
def cleanup(storage: Optional[str]):
    """清理过期的配对请求"""
    async def _cleanup():
        system = get_pairing_system(storage)
        await system.initialize()
        
        cleaned = await system.cleanup_expired_requests()
        
        if cleaned > 0:
            click.echo(f"✅ 清理了 {cleaned} 个过期的配对请求")
        else:
            click.echo("没有过期的配对请求需要清理。")
    
    asyncio.run(_cleanup())


@pairing.command()
@click.option('--storage', '-s', help='存储路径', default=None)
def status(storage: Optional[str]):
    """显示配对系统状态"""
    async def _status():
        system = get_pairing_system(storage)
        await system.initialize()
        
        # 统计信息
        pending_count = len(await system.list_pending_requests())
        whitelist_count = sum(len(users) for users in system._whitelist.values())
        channels = list(system._whitelist.keys())
        
        click.echo("\n配对系统状态:")
        click.echo("=" * 80)
        click.echo(f"存储路径: {system.storage_path}")
        click.echo(f"默认策略: {system.default_policy}")
        click.echo(f"配对码有效期: {system.code_expiry_hours} 小时")
        click.echo(f"待审批请求: {pending_count} 个")
        click.echo(f"白名单用户: {whitelist_count} 个")
        click.echo(f"已配置通道: {len(channels)} 个")
        
        if channels:
            click.echo("\n通道列表:")
            for channel in channels:
                policy = system.get_policy(channel)
                user_count = len(system._whitelist.get(channel, []))
                click.echo(f"  - {channel}: {user_count} 个用户, 策略: {policy}")
        
        click.echo("=" * 80)
    
    asyncio.run(_status())


if __name__ == '__main__':
    pairing()
