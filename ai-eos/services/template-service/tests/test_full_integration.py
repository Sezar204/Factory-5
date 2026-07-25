"""
اختبار التدفق الكامل (End-to-End) للنظام
يختبر جميع المكونات الرئيسية معاً
"""

import sys
import os

# ✅ إضافة مسار المشروع إلى PYTHONPATH تلقائياً
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
import requests
import time
import json
from uuid import uuid4

# إعدادات الاختبار
BASE_URL = "http://localhost:8001"


def _server_available() -> bool:
    """Check whether a live server is running (these tests require one)."""
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=2)
        return response.status_code == 200
    except Exception:
        return False


pytestmark = pytest.mark.skipif(
    not _server_available(),
    reason="Requires a live server running at http://localhost:8001",
)

# بيانات تسجيل الدخول الافتراضية
TEST_USERNAME = "admin"
TEST_PASSWORD = "admin123"


class TestFullSystem:
    """اختبار التدفق الكامل للنظام."""

    @classmethod
    def setup_class(cls):
        """تهيئة قبل جميع الاختبارات."""
        cls.token = None
        cls.headers = {}
        cls.factory_id = "1"  # Factory ID افتراضي
        cls.decision_id = None
        cls.rule_id = None
        cls.alert_id = None

    def test_01_health_check(self):
        """اختبار 1: فحص صحة النظام."""
        response = requests.get(f"{BASE_URL}/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        print(f"✅ 1. System is healthy: {data['service']} v{data['version']}")

    def test_02_login(self):
        """اختبار 2: تسجيل الدخول والحصول على Token."""
        response = requests.post(
            f"{BASE_URL}/api/v1/auth/login",
            data={"username": TEST_USERNAME, "password": TEST_PASSWORD}
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        
        TestFullSystem.token = data["access_token"]
        TestFullSystem.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }
        print("✅ 2. Login successful, token obtained")

    def test_03_get_factories(self):
        """اختبار 3: جلب قائمة المصانع."""
        response = requests.get(
            f"{BASE_URL}/api/v1/factories",
            headers=self.headers
        )
        assert response.status_code == 200
        factories = response.json()
        assert len(factories) > 0
        print(f"✅ 3. Found {len(factories)} factories")

    def test_04_get_factory_details(self):
        """اختبار 4: جلب تفاصيل مصنع محدد."""
        response = requests.get(
            f"{BASE_URL}/api/v1/factories/{self.factory_id}",
            headers=self.headers
        )
        assert response.status_code == 200
        data = response.json()
        assert data["name"] is not None
        print(f"✅ 4. Factory details: {data['name']}")

    def test_05_get_inventory(self):
        """اختبار 5: جلب المخزون."""
        response = requests.get(
            f"{BASE_URL}/api/v1/factories/{self.factory_id}/inventory",
            headers=self.headers
        )
        assert response.status_code == 200
        inventory = response.json()
        assert len(inventory) > 0
        print(f"✅ 5. Found {len(inventory)} inventory items")

    def test_06_get_production(self):
        """اختبار 6: جلب بيانات الإنتاج."""
        response = requests.get(
            f"{BASE_URL}/api/v1/factories/{self.factory_id}/production/lines",
            headers=self.headers
        )
        assert response.status_code == 200
        lines = response.json()
        assert len(lines) > 0
        print(f"✅ 6. Found {len(lines)} production lines")

    def test_07_create_decision(self):
        """اختبار 7: إنشاء قرار جديد."""
        decision_data = {
            "title": "Test Decision - E2E",
            "description": "Decision created by end-to-end test",
            "priority": "p2",
            "source": "user",
            "confidence_score": 85.0,
            "expected_impact": {"revenue": "+$10,000", "efficiency": "+5%"}
        }
        response = requests.post(
            f"{BASE_URL}/api/v1/factories/{self.factory_id}/decisions",
            json=decision_data,
            headers=self.headers
        )
        assert response.status_code == 200
        decision = response.json()
        assert decision["title"] == decision_data["title"]
        assert "id" in decision
        
        TestFullSystem.decision_id = decision["id"]
        print(f"✅ 7. Decision created: {decision['id']}")

    def test_08_get_decisions(self):
        """اختبار 8: جلب قائمة القرارات."""
        response = requests.get(
            f"{BASE_URL}/api/v1/factories/{self.factory_id}/decisions",
            headers=self.headers
        )
        assert response.status_code == 200
        decisions = response.json()
        assert len(decisions) > 0
        print(f"✅ 8. Found {len(decisions)} decisions")

    def test_09_approve_decision(self):
        """اختبار 9: الموافقة على القرار."""
        if not self.decision_id:
            pytest.skip("No decision created")
        
        response = requests.post(
            f"{BASE_URL}/api/v1/factories/{self.factory_id}/decisions/{self.decision_id}/approve?approved_by=admin",
            headers=self.headers
        )
        assert response.status_code == 200
        print(f"✅ 9. Decision {self.decision_id} approved")

    def test_10_get_recommendations(self):
        """اختبار 10: جلب التوصيات."""
        response = requests.get(
            f"{BASE_URL}/api/v1/factories/{self.factory_id}/recommendations",
            headers=self.headers
        )
        assert response.status_code == 200
        recommendations = response.json()
        print(f"✅ 10. Found {len(recommendations)} recommendations")

    def test_11_create_rule(self):
        """اختبار 11: إنشاء قاعدة جديدة."""
        rule_data = {
            "name": "E2E Test Rule",
            "description": "Rule created by end-to-end test",
            "type": "alert",
            "severity": "medium",
            "status": "active",
            "conditions": [
                {"field": "inventory_level", "operator": "<", "value": 1000, "unit": "units"}
            ],
            "actions": [
                {"type": "create_task", "parameters": {"description": "Test task", "priority": "medium"}}
            ],
            "is_active": True,
            "priority": 1
        }
        response = requests.post(
            f"{BASE_URL}/api/v1/factories/{self.factory_id}/rules",
            json=rule_data,
            headers=self.headers
        )
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Rule created"
        assert "rule_id" in data
        
        TestFullSystem.rule_id = data["rule_id"]
        print(f"✅ 11. Rule created: {data['rule_id']}")

    def test_12_execute_rules(self):
        """اختبار 12: تنفيذ القواعد."""
        context = {
            "inventory_level": 800,
            "quality_score": 85,
            "production_output": 75,
            "machine_uptime": 82
        }
        response = requests.post(
            f"{BASE_URL}/api/v1/factories/{self.factory_id}/rules/execute",
            json=context,
            headers=self.headers
        )
        assert response.status_code == 200
        data = response.json()
        assert "rules_executed" in data
        assert "results" in data
        print(f"✅ 12. Rules executed: {data['rules_executed']} rules triggered")

    def test_13_get_alerts(self):
        """اختبار 13: جلب التنبيهات."""
        response = requests.get(
            f"{BASE_URL}/api/v1/factories/{self.factory_id}/alerts",
            headers=self.headers
        )
        assert response.status_code == 200
        alerts = response.json()
        print(f"✅ 13. Found {len(alerts)} alerts")
        
        if alerts:
            TestFullSystem.alert_id = alerts[0]["id"]

    def test_14_acknowledge_alert(self):
        """اختبار 14: تأكيد التنبيه."""
        if not self.alert_id:
            print("✅ 14. No alerts to acknowledge (skipped)")
            return
        
        response = requests.post(
            f"{BASE_URL}/api/v1/factories/{self.factory_id}/alerts/{self.alert_id}/acknowledge",
            headers=self.headers
        )
        assert response.status_code == 200
        print(f"✅ 14. Alert {self.alert_id} acknowledged")

    def test_15_resolve_alert(self):
        """اختبار 15: حل التنبيه."""
        if not self.alert_id:
            print("✅ 15. No alerts to resolve (skipped)")
            return
        
        response = requests.post(
            f"{BASE_URL}/api/v1/factories/{self.factory_id}/alerts/{self.alert_id}/resolve",
            headers=self.headers
        )
        assert response.status_code == 200
        print(f"✅ 15. Alert {self.alert_id} resolved")

    def test_16_get_tasks(self):
        """اختبار 16: جلب المهام."""
        response = requests.get(
            f"{BASE_URL}/api/v1/factories/{self.factory_id}/tasks",
            headers=self.headers
        )
        assert response.status_code == 200
        tasks = response.json()
        print(f"✅ 16. Found {len(tasks)} tasks")

    def test_17_ai_recommendation(self):
        """اختبار 17: توليد توصية AI."""
        response = requests.post(
            f"{BASE_URL}/api/v1/factories/{self.factory_id}/ai/recommend",
            json={},
            headers=self.headers
        )
        assert response.status_code == 200
        data = response.json()
        assert "recommendation" in data
        assert "confidence" in data
        assert "evidence" in data
        print(f"✅ 17. AI recommendation generated with confidence: {data['confidence']}%")

    def test_18_get_operational_model(self):
        """اختبار 18: جلب النموذج التشغيلي."""
        response = requests.get(
            f"{BASE_URL}/api/v1/factories/{self.factory_id}/operational-model",
            headers=self.headers
        )
        assert response.status_code == 200
        data = response.json()
        assert "demand_profile" in data
        assert "supply_chain" in data
        assert "capacity_profiles" in data
        print("✅ 18. Operational model retrieved")

    def test_19_get_reports(self):
        """اختبار 19: جلب التقارير."""
        response = requests.get(
            f"{BASE_URL}/api/v1/factories/{self.factory_id}/reports",
            headers=self.headers
        )
        assert response.status_code == 200
        reports = response.json()
        print(f"✅ 19. Found {len(reports)} reports")

    def test_20_get_audit_logs(self):
        """اختبار 20: جلب سجل التدقيق."""
        response = requests.get(
            f"{BASE_URL}/api/v1/factories/{self.factory_id}/audit/logs?limit=20",
            headers=self.headers
        )
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        print(f"✅ 20. Found {len(data['items'])} audit logs")

    def test_21_refresh_token(self):
        """اختبار 21: تحديث Token."""
        login_response = requests.post(
            f"{BASE_URL}/api/v1/auth/login",
            data={"username": TEST_USERNAME, "password": TEST_PASSWORD}
        )
        refresh_token = login_response.json()["refresh_token"]
        
        response = requests.post(
            f"{BASE_URL}/api/v1/auth/refresh",
            data={"refresh_token": refresh_token}  # ✅ استخدم data بدلاً من json
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        print("✅ 21. Token refreshed successfully")

    def test_22_logout(self):
        """اختبار 22: تسجيل الخروج."""
        response = requests.post(
            f"{BASE_URL}/api/v1/auth/logout",
            headers=self.headers
        )
        assert response.status_code == 200
        print("✅ 22. Logged out successfully")


if __name__ == "__main__":
    print("\n" + "="*60)
    print("🚀 AI-EOS End-to-End Integration Test")
    print("="*60 + "\n")
    
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=2)
        print("✅ Backend is running\n")
    except:
        print("❌ Backend is not running! Please start the server first:")
        print("   cd D:\\Factory 5\\ai-eos\\services\\template-service")
        print("   python -m uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8001")
        sys.exit(1)
    
    exit_code = pytest.main([
        __file__,
        "-v",
        "--tb=short",
        "-s"
    ])
    
    print("\n" + "="*60)
    if exit_code == 0:
        print("🎉 ALL TESTS PASSED! System is fully integrated.")
    else:
        print("❌ Some tests failed. Check the output above.")
    print("="*60)