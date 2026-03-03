# AIOS v2 部署指南

本指南介绍如何在不同环境中部署 AIOS v2。

## 📋 目录

- [环境要求](#环境要求)
- [本地开发部署](#本地开发部署)
- [生产环境部署](#生产环境部署)
- [Docker 部署](#docker-部署)
- [配置说明](#配置说明)
- [故障排除](#故障排除)

## 环境要求

### 硬件要求

**最低配置**:
- CPU: 2 核
- 内存: 2GB
- 磁盘: 10GB

**推荐配置**:
- CPU: 4 核
- 内存: 8GB
- 磁盘: 50GB
- SSD 存储

### 软件要求

- **操作系统**: Linux (Ubuntu 20.04+), macOS (10.15+), Windows 10+
- **Python**: 3.11 或更高版本
- **数据库**: SQLite (内置) 或 PostgreSQL (可选)
- **浏览器**: Chromium (Playwright 自动安装)

## 本地开发部署

### 1. 克隆项目

```bash
git clone https://github.com/your-org/aios-v2.git
cd aios-v2
```

### 2. 创建虚拟环境

```bash
# Linux/macOS
python3 -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
venv\Scripts\activate
```

### 3. 安装依赖

```bash
# 基础依赖
pip install -r requirements.txt

# 开发依赖
pip install -r requirements-dev.txt

# 额外依赖
pip install croniter  # Cron 定时任务
```

### 4. 安装 Playwright 浏览器

```bash
playwright install chromium
```

### 5. 配置环境

```bash
# 复制配置文件
cp config.example.yaml config.yaml

# 编辑配置
nano config.yaml
```

### 6. 初始化数据库

```bash
python -m aios.scripts.init_db
```

### 7. 运行开发服务器

```bash
# 启动 API 服务器
python -m aios.knowledge_graph.api.app

# 或使用 uvicorn
uvicorn aios.knowledge_graph.api.app:app --reload --host 0.0.0.0 --port 8000
```

### 8. 验证安装

```bash
# 运行测试
pytest

# 检查健康状态
curl http://localhost:8000/health
```

## 生产环境部署

### 1. 系统准备

```bash
# 更新系统
sudo apt update && sudo apt upgrade -y

# 安装依赖
sudo apt install -y python3.11 python3.11-venv python3-pip nginx supervisor

# 创建用户
sudo useradd -m -s /bin/bash aios
sudo su - aios
```

### 2. 部署应用

```bash
# 克隆项目
cd /home/aios
git clone https://github.com/your-org/aios-v2.git
cd aios-v2

# 创建虚拟环境
python3.11 -m venv venv
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
pip install gunicorn

# 安装浏览器
playwright install chromium
```

### 3. 配置应用

```bash
# 复制配置
cp config.example.yaml config.yaml

# 编辑配置（使用生产设置）
nano config.yaml
```

配置示例：

```yaml
# config.yaml
environment: production
debug: false

database:
  type: sqlite
  path: /home/aios/data/aios.db

api:
  host: 127.0.0.1
  port: 8000
  workers: 4

logging:
  level: INFO
  file: /home/aios/logs/aios.log
```

### 4. 配置 Supervisor

创建 `/etc/supervisor/conf.d/aios.conf`:

```ini
[program:aios-api]
command=/home/aios/aios-v2/venv/bin/gunicorn aios.knowledge_graph.api.app:app -w 4 -k uvicorn.workers.UvicornWorker -b 127.0.0.1:8000
directory=/home/aios/aios-v2
user=aios
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/home/aios/logs/aios-api.log
```

启动服务：

```bash
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start aios-api
```

### 5. 配置 Nginx

创建 `/etc/nginx/sites-available/aios`:

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static {
        alias /home/aios/aios-v2/static;
    }
}
```

启用站点：

```bash
sudo ln -s /etc/nginx/sites-available/aios /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### 6. 配置 SSL (可选)

```bash
# 安装 Certbot
sudo apt install -y certbot python3-certbot-nginx

# 获取证书
sudo certbot --nginx -d your-domain.com

# 自动续期
sudo certbot renew --dry-run
```

## Docker 部署

### 1. 创建 Dockerfile

```dockerfile
FROM python:3.11-slim

# 设置工作目录
WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖文件
COPY requirements.txt .

# 安装 Python 依赖
RUN pip install --no-cache-dir -r requirements.txt

# 安装 Playwright 浏览器
RUN playwright install chromium
RUN playwright install-deps chromium

# 复制应用代码
COPY . .

# 创建数据目录
RUN mkdir -p /app/data /app/logs

# 暴露端口
EXPOSE 8000

# 启动命令
CMD ["uvicorn", "aios.knowledge_graph.api.app:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 2. 创建 docker-compose.yml

```yaml
version: '3.8'

services:
  aios:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs
      - ./config.yaml:/app/config.yaml
    environment:
      - PYTHONUNBUFFERED=1
    restart: unless-stopped

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - aios
    restart: unless-stopped
```

### 3. 构建和运行

```bash
# 构建镜像
docker-compose build

# 启动服务
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

## 配置说明

### 主配置文件 (config.yaml)

```yaml
# 环境设置
environment: production  # development, production
debug: false

# 数据库配置
database:
  type: sqlite  # sqlite, postgresql
  path: data/aios.db
  # PostgreSQL 配置（可选）
  # host: localhost
  # port: 5432
  # database: aios
  # username: aios
  # password: password

# API 配置
api:
  host: 0.0.0.0
  port: 8000
  workers: 4
  cors_origins:
    - http://localhost:3000
    - https://your-domain.com

# 日志配置
logging:
  level: INFO  # DEBUG, INFO, WARNING, ERROR, CRITICAL
  file: logs/aios.log
  max_size: 10485760  # 10MB
  backup_count: 5

# 知识图谱配置
knowledge_graph:
  storage_path: data/knowledge_graph
  max_entities: 100000
  max_relations: 500000

# 浏览器配置
browser:
  headless: true
  timeout: 30000
  whitelist:
    - https://example.com
    - https://wikipedia.org

# 监控配置
monitoring:
  enabled: true
  metrics_retention: 24  # 小时
  log_aggregation: true

# 定时任务配置
scheduler:
  enabled: true
  timezone: UTC
  max_concurrent_tasks: 10
```

### 环境变量

```bash
# .env 文件
AIOS_ENV=production
AIOS_DEBUG=false
AIOS_SECRET_KEY=your-secret-key-here

# 数据库
DATABASE_URL=sqlite:///data/aios.db

# API Keys
OPENAI_API_KEY=your-openai-key
ANTHROPIC_API_KEY=your-anthropic-key

# 监控
SENTRY_DSN=your-sentry-dsn
```

## 性能优化

### 1. 数据库优化

```python
# 使用连接池
from sqlalchemy import create_engine
from sqlalchemy.pool import QueuePool

engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=10,
    max_overflow=20
)
```

### 2. 缓存配置

```python
# 使用 Redis 缓存
import redis

cache = redis.Redis(
    host='localhost',
    port=6379,
    db=0,
    decode_responses=True
)
```

### 3. 异步优化

```python
# 使用异步数据库驱动
from databases import Database

database = Database(DATABASE_URL)
```

## 监控和日志

### 1. 日志收集

```bash
# 使用 logrotate
sudo nano /etc/logrotate.d/aios
```

```
/home/aios/logs/*.log {
    daily
    rotate 7
    compress
    delaycompress
    notifempty
    create 0640 aios aios
    sharedscripts
    postrotate
        supervisorctl restart aios-api
    endscript
}
```

### 2. 性能监控

```python
# 集成 Prometheus
from prometheus_client import Counter, Histogram

request_count = Counter('aios_requests_total', 'Total requests')
request_duration = Histogram('aios_request_duration_seconds', 'Request duration')
```

### 3. 错误追踪

```python
# 集成 Sentry
import sentry_sdk

sentry_sdk.init(
    dsn="your-sentry-dsn",
    environment="production"
)
```

## 备份和恢复

### 1. 数据备份

```bash
#!/bin/bash
# backup.sh

BACKUP_DIR="/home/aios/backups"
DATE=$(date +%Y%m%d_%H%M%S)

# 备份数据库
cp /home/aios/data/aios.db "$BACKUP_DIR/aios_$DATE.db"

# 备份配置
tar -czf "$BACKUP_DIR/config_$DATE.tar.gz" /home/aios/aios-v2/config.yaml

# 清理旧备份（保留 7 天）
find "$BACKUP_DIR" -name "*.db" -mtime +7 -delete
find "$BACKUP_DIR" -name "*.tar.gz" -mtime +7 -delete
```

### 2. 自动备份

```bash
# 添加到 crontab
crontab -e

# 每天凌晨 2 点备份
0 2 * * * /home/aios/scripts/backup.sh
```

### 3. 数据恢复

```bash
# 停止服务
sudo supervisorctl stop aios-api

# 恢复数据库
cp /home/aios/backups/aios_20260301_020000.db /home/aios/data/aios.db

# 启动服务
sudo supervisorctl start aios-api
```

## 故障排除

### 常见问题

#### 1. 端口被占用

```bash
# 查找占用端口的进程
sudo lsof -i :8000

# 杀死进程
sudo kill -9 <PID>
```

#### 2. 权限问题

```bash
# 修复文件权限
sudo chown -R aios:aios /home/aios/aios-v2
sudo chmod -R 755 /home/aios/aios-v2
```

#### 3. 依赖问题

```bash
# 重新安装依赖
pip install --force-reinstall -r requirements.txt
```

#### 4. 数据库锁定

```bash
# SQLite 数据库锁定
# 检查是否有其他进程在使用
fuser data/aios.db

# 重启应用
sudo supervisorctl restart aios-api
```

### 日志查看

```bash
# 查看应用日志
tail -f /home/aios/logs/aios.log

# 查看 Supervisor 日志
tail -f /home/aios/logs/aios-api.log

# 查看 Nginx 日志
tail -f /var/log/nginx/access.log
tail -f /var/log/nginx/error.log
```

### 性能诊断

```bash
# 检查系统资源
htop

# 检查磁盘使用
df -h

# 检查内存使用
free -h

# 检查进程
ps aux | grep aios
```

## 安全建议

1. **使用 HTTPS** - 始终使用 SSL/TLS 加密
2. **限制访问** - 使用防火墙限制访问
3. **定期更新** - 保持系统和依赖更新
4. **备份数据** - 定期备份重要数据
5. **监控日志** - 监控异常活动
6. **使用强密码** - 使用复杂的密钥和密码
7. **最小权限** - 使用最小权限原则

## 扩展阅读

- [Python 部署最佳实践](https://docs.python.org/3/using/deployment.html)
- [Nginx 配置指南](https://nginx.org/en/docs/)
- [Docker 最佳实践](https://docs.docker.com/develop/dev-best-practices/)
- [Supervisor 文档](http://supervisord.org/)

---

**更新日期**: 2026-03-01  
**版本**: 2.0
