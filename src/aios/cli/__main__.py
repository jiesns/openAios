"""AIOS CLI 主入口"""

import click

from .pairing import pairing


@click.group()
def cli():
    """AIOS 命令行工具"""
    pass


# 注册子命令
cli.add_command(pairing)


if __name__ == '__main__':
    cli()
