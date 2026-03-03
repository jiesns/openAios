"""
监控系统测试
"""

import pytest
import asyncio
import time
from datetime import datetime, timedelta
from pathlib import Path
import tempfile

from aios.monitoring import (
    PerformanceMonitor,
    StructuredLogger,
    LogAggregator,
    get_monitor,
    record,
    timer
)


class TestPerformanceMonitor:
    """测试性能监控器"""
    
    def test_init(self):
        """测试初始化"""
        monitor = PerformanceMonitor()
        assert monitor.max_history == 1000
        assert monitor.retention_hours == 24
    
    def test_record(self):
        """测试记录指标"""
        monitor = PerformanceMonitor()
        monitor.record("test_metric", 1.5, {"tag": "value"}, "seconds")
        
        metrics = monitor.get_metrics("test_metric")
        assert len(metrics) == 1
        assert metrics[0].value == 1.5
        assert metrics[0].tags == {"tag": "value"}
        assert metrics[0].unit == "seconds"
    
    def test_timer(self):
        """测试计时器"""
        monitor = PerformanceMonitor()
        
        with monitor.timer("test_timer"):
            time.sleep(0.1)
        
        stats = monitor.get_stats("test_timer")
        assert stats is not None
        assert stats.count == 1
        assert stats.avg >= 0.1
    
    @pytest.mark.asyncio
    async def test_async_timer(self):
        """测试异步计时器"""
        monitor = PerformanceMonitor()
        
        async with monitor.timer("async_timer"):
            await asyncio.sleep(0.1)
        
        stats = monitor.get_stats("async_timer")
        assert stats is not None
        assert stats.count == 1
        assert stats.avg >= 0.1
    
    def test_start_stop_timer(self):
        """测试手动计时"""
        monitor = PerformanceMonitor()
        
        monitor.start_timer("manual_timer")
        time.sleep(0.1)
        monitor.stop_timer("manual_timer")
        
        stats = monitor.get_stats("manual_timer")
        assert stats is not None
        assert stats.count == 1
    
    def test_get_stats(self):
        """测试获取统计"""
        monitor = PerformanceMonitor()
        
        monitor.record("test", 1.0)
        monitor.record("test", 2.0)
        monitor.record("test", 3.0)
        
        stats = monitor.get_stats("test")
        assert stats.count == 3
        assert stats.total == 6.0
        assert stats.min == 1.0
        assert stats.max == 3.0
        assert stats.avg == 2.0
    
    def test_get_metrics_since(self):
        """测试时间过滤"""
        monitor = PerformanceMonitor()
        
        monitor.record("test", 1.0)
        time.sleep(0.1)
        cutoff = datetime.now()
        time.sleep(0.1)
        monitor.record("test", 2.0)
        
        metrics = monitor.get_metrics("test", since=cutoff)
        assert len(metrics) == 1
        assert metrics[0].value == 2.0
    
    def test_callback(self):
        """测试回调"""
        monitor = PerformanceMonitor()
        called = []
        
        def callback(metric):
            called.append(metric)
        
        monitor.add_callback(callback)
        monitor.record("test", 1.0)
        
        assert len(called) == 1
        assert called[0].value == 1.0
    
    def test_reset(self):
        """测试重置"""
        monitor = PerformanceMonitor()
        
        monitor.record("test", 1.0)
        monitor.reset()
        
        assert len(monitor.metrics) == 0
        assert len(monitor.stats) == 0
    
    @pytest.mark.asyncio
    async def test_start_stop(self):
        """测试启动停止"""
        monitor = PerformanceMonitor()
        
        await monitor.start()
        assert monitor._running
        
        await monitor.stop()
        assert not monitor._running


class TestStructuredLogger:
    """测试结构化日志"""
    
    def test_init(self):
        """测试初始化"""
        logger = StructuredLogger("test")
        assert logger.name == "test"
    
    def test_log_levels(self):
        """测试日志级别"""
        logger = StructuredLogger("test")
        
        # 不应该抛出异常
        logger.debug("debug message")
        logger.info("info message")
        logger.warning("warning message")
        logger.error("error message")
        logger.critical("critical message")
    
    def test_structured_data(self):
        """测试结构化数据"""
        logger = StructuredLogger("test")
        
        # 不应该抛出异常
        logger.info("test message", user_id=123, action="login")
    
    def test_file_logging(self):
        """测试文件日志"""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = Path(tmpdir) / "test.log"
            logger = StructuredLogger("test", log_file=log_file)
            
            logger.info("test message")
            
            # 关闭所有处理器以释放文件
            for handler in logger.logger.handlers:
                handler.close()
            logger.logger.handlers.clear()
            
            assert log_file.exists()
            content = log_file.read_text()
            assert "test message" in content


class TestLogAggregator:
    """测试日志聚合器"""
    
    def test_add_log(self):
        """测试添加日志"""
        aggregator = LogAggregator()
        
        aggregator.add_log({
            'timestamp': datetime.now().isoformat(),
            'level': 'INFO',
            'message': 'test'
        })
        
        assert len(aggregator.logs) == 1
    
    def test_get_logs(self):
        """测试获取日志"""
        aggregator = LogAggregator()
        
        aggregator.add_log({
            'timestamp': datetime.now().isoformat(),
            'level': 'INFO',
            'message': 'test1'
        })
        aggregator.add_log({
            'timestamp': datetime.now().isoformat(),
            'level': 'ERROR',
            'message': 'test2'
        })
        
        # 获取所有日志
        logs = aggregator.get_logs()
        assert len(logs) == 2
        
        # 按级别过滤
        error_logs = aggregator.get_logs(level='ERROR')
        assert len(error_logs) == 1
        assert error_logs[0]['message'] == 'test2'
    
    def test_get_stats(self):
        """测试获取统计"""
        aggregator = LogAggregator()
        
        aggregator.add_log({'level': 'INFO', 'message': 'test1'})
        aggregator.add_log({'level': 'INFO', 'message': 'test2'})
        aggregator.add_log({'level': 'ERROR', 'message': 'test3'})
        
        stats = aggregator.get_stats()
        assert stats['total'] == 3
        assert stats['by_level']['INFO'] == 2
        assert stats['by_level']['ERROR'] == 1
    
    def test_clear(self):
        """测试清空"""
        aggregator = LogAggregator()
        
        aggregator.add_log({'level': 'INFO', 'message': 'test'})
        aggregator.clear()
        
        assert len(aggregator.logs) == 0


class TestGlobalFunctions:
    """测试全局函数"""
    
    def test_get_monitor(self):
        """测试获取全局监控器"""
        monitor1 = get_monitor()
        monitor2 = get_monitor()
        
        assert monitor1 is monitor2
    
    def test_record(self):
        """测试全局记录"""
        record("test_metric", 1.0)
        
        monitor = get_monitor()
        stats = monitor.get_stats("test_metric")
        assert stats is not None
    
    def test_timer(self):
        """测试全局计时器"""
        with timer("test_timer"):
            time.sleep(0.1)
        
        monitor = get_monitor()
        stats = monitor.get_stats("test_timer")
        assert stats is not None


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
