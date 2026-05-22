import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.main import app


client = TestClient(app)


class TestHealth:
    """健康检查测试"""

    def test_root(self):
        """测试根路径"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["version"] == "1.0.0"

    def test_health(self):
        """测试健康检查"""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"


class TestAuth:
    """认证测试"""

    def test_dev_login(self):
        """测试开发环境登录"""
        response = client.post("/auth/login/dev")
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "user_id" in data


class TestBazi:
    """八字计算测试"""

    # 注意：八字计算测试需要完整数据库和异步支持
    # 此测试在集成测试环境中运行
    pass


class TestSecurityFilter:
    """安全过滤测试"""

    def test_sanitize_input(self):
        """测试输入清理"""
        from app.services.security_filter import get_security_filter
        security = get_security_filter()

        # 测试 HTML 标签移除
        text = "<script>alert('xss')</script>Hello"
        result = security.sanitize_input(text)
        assert "<script>" not in result
        assert "Hello" in result

    def test_valid_query(self):
        """测试正常查询"""
        from app.services.security_filter import get_security_filter
        security = get_security_filter()

        is_valid, msg = security.is_valid_query("请问我的财运如何？")
        assert is_valid is True

    def test_empty_query(self):
        """测试空查询"""
        from app.services.security_filter import get_security_filter
        security = get_security_filter()

        is_valid, msg = security.is_valid_query("")
        assert is_valid is False
        assert "不能为空" in msg

    def test_long_query(self):
        """测试超长查询"""
        from app.services.security_filter import get_security_filter
        security = get_security_filter()

        long_text = "测试" * 1500  # 超过 2000 字
        is_valid, msg = security.is_valid_query(long_text)
        assert is_valid is False
        assert "过长" in msg


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
