"""后端 API 集成测试。

覆盖：专家 CRUD、标签管理、沟通记录、项目成果、联合培养、数据质量、搜索筛选。
每个测试用例独立创建/销毁内存数据库。
"""

from __future__ import annotations

import sys
from pathlib import Path

_project_root = Path(__file__).resolve().parent.parent.parent
backend_dir = _project_root / "prototypes" / "backend"
sys.path.insert(0, str(backend_dir))

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database import Base, get_db
from main import app

API = "/api/v1"


@pytest.fixture
def client():
    """每个测试独立内存数据库。"""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    def override():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override
    yield TestClient(app)
    Base.metadata.drop_all(bind=engine)


# ================================================================
# 专家 CRUD
# ================================================================

class TestExpertCRUD:
    def test_create_expert(self, client):
        resp = client.post(f"{API}/experts", json={
            "name": "测试专家A", "organization": "测试大学",
            "title": "教授", "research_domain": "AI", "data_source": "test",
        })
        assert resp.status_code == 201
        assert resp.json()["name"] == "测试专家A"

    def test_create_expert_missing_name(self, client):
        assert client.post(f"{API}/experts", json={"organization": "X"}).status_code == 422

    def test_get_expert(self, client):
        client.post(f"{API}/experts", json={"name": "查询测试", "organization": "大学"})
        assert client.get(f"{API}/experts/1").status_code == 200

    def test_get_expert_404(self, client):
        assert client.get(f"{API}/experts/9999").status_code == 404

    def test_update_expert(self, client):
        client.post(f"{API}/experts", json={"name": "旧名", "organization": "旧单位"})
        resp = client.put(f"{API}/experts/1", json={"name": "新名", "cooperation_points": "可合作AI标注"})
        assert resp.status_code == 200
        assert resp.json()["name"] == "新名"
        assert resp.json()["cooperation_points"] == "可合作AI标注"

    def test_delete_expert(self, client):
        client.post(f"{API}/experts", json={"name": "待删除"})
        assert client.delete(f"{API}/experts/1").status_code == 204
        assert client.get(f"{API}/experts/1").status_code == 404

    def test_delete_expert_404(self, client):
        assert client.delete(f"{API}/experts/9999").status_code == 404


# ================================================================
# 搜索筛选
# ================================================================

class TestSearch:
    def _seed_3(self, client):
        for n, o, d in [("张教授", "清华", "人工智能"), ("李博士", "北大", "生物学"), ("王工", "华为", "人工智能")]:
            client.post(f"{API}/experts", json={"name": n, "organization": o, "research_domain": d})

    def test_keyword(self, client):
        self._seed_3(client)
        assert len(client.get(f"{API}/experts?keyword=人工智能").json()) == 2

    def test_domain(self, client):
        self._seed_3(client)
        assert len(client.get(f"{API}/experts?research_domain=生物学").json()) == 1

    def test_org(self, client):
        self._seed_3(client)
        assert len(client.get(f"{API}/experts?organization=清华").json()) == 1

    def test_pagination(self, client):
        for i in range(10):
            client.post(f"{API}/experts", json={"name": f"专家{i}"})
        assert len(client.get(f"{API}/experts?limit=3").json()) == 3

    def test_tag_filter(self, client):
        client.post(f"{API}/experts", json={"name": "专家A"})
        client.post(f"{API}/experts", json={"name": "专家B"})
        client.post(f"{API}/tags", json={"name": "AI", "category": "domain"})
        client.post(f"{API}/tags", json={"name": "Bio", "category": "domain"})
        client.post(f"{API}/experts/1/tags", json={"tag_ids": [1]})
        client.post(f"{API}/experts/2/tags", json={"tag_ids": [2]})
        resp = client.get(f"{API}/experts?tag_ids=1")
        assert len(resp.json()) == 1
        assert resp.json()[0]["name"] == "专家A"


# ================================================================
# 标签管理
# ================================================================

class TestTags:
    def test_create(self, client):
        resp = client.post(f"{API}/tags", json={"name": "硕博联培", "category": "cooperation"})
        assert resp.status_code == 201
        assert resp.json()["name"] == "硕博联培"

    def test_list(self, client):
        client.post(f"{API}/tags", json={"name": "AI", "category": "domain"})
        client.post(f"{API}/tags", json={"name": "标注", "category": "ability"})
        assert len(client.get(f"{API}/tags").json()) == 2

    def test_list_filtered(self, client):
        client.post(f"{API}/tags", json={"name": "AI", "category": "domain"})
        client.post(f"{API}/tags", json={"name": "标注", "category": "ability"})
        assert len(client.get(f"{API}/tags?category=domain").json()) == 1

    def test_assign(self, client):
        client.post(f"{API}/experts", json={"name": "专家"})
        client.post(f"{API}/tags", json={"name": "标签1", "category": "domain"})
        client.post(f"{API}/tags", json={"name": "标签2", "category": "cooperation"})
        resp = client.post(f"{API}/experts/1/tags", json={"tag_ids": [1, 2]})
        assert resp.status_code == 200
        assert len(resp.json()["tags"]) == 2

    def test_remove(self, client):
        client.post(f"{API}/experts", json={"name": "专家"})
        client.post(f"{API}/tags", json={"name": "标签A", "category": "domain"})
        client.post(f"{API}/experts/1/tags", json={"tag_ids": [1]})
        resp = client.delete(f"{API}/experts/1/tags/1")
        assert resp.status_code == 200
        assert len(resp.json()["tags"]) == 0

    def test_assign_to_nonexistent(self, client):
        assert client.post(f"{API}/experts/999/tags", json={"tag_ids": [1]}).status_code == 404


# ================================================================
# 沟通记录
# ================================================================

class TestCommunications:
    def test_create(self, client):
        client.post(f"{API}/experts", json={"name": "专家"})
        resp = client.post(f"{API}/experts/1/communications", json={
            "record_type": "meeting", "occurred_at": "2026-07-15",
            "summary": "讨论联合培养方案", "next_action": "8月提交",
        })
        assert resp.status_code == 201
        assert resp.json()["summary"] == "讨论联合培养方案"

    def test_list_desc_order(self, client):
        client.post(f"{API}/experts", json={"name": "专家"})
        client.post(f"{API}/experts/1/communications", json={
            "record_type": "visit", "occurred_at": "2026-06-01", "summary": "旧",
        })
        client.post(f"{API}/experts/1/communications", json={
            "record_type": "call", "occurred_at": "2026-07-01", "summary": "新",
        })
        resp = client.get(f"{API}/experts/1/communications")
        assert len(resp.json()) == 2
        assert resp.json()[0]["record_type"] == "call"

    def test_update(self, client):
        client.post(f"{API}/experts", json={"name": "专家"})
        client.post(f"{API}/experts/1/communications", json={
            "record_type": "meeting", "occurred_at": "2026-01-01", "summary": "旧",
        })
        resp = client.put(f"{API}/communications/1", json={
            "record_type": "meeting", "occurred_at": "2026-07-01", "summary": "已更新",
        })
        assert resp.status_code == 200
        assert resp.json()["summary"] == "已更新"

    def test_nonexistent_expert(self, client):
        resp = client.post(f"{API}/experts/999/communications", json={
            "record_type": "meeting", "occurred_at": "2026-01-01", "summary": "x",
        })
        assert resp.status_code == 404


# ================================================================
# 项目成果
# ================================================================

class TestOutcomes:
    def test_create(self, client):
        client.post(f"{API}/experts", json={"name": "专家"})
        resp = client.post(f"{API}/experts/1/outcomes", json={
            "outcome_type": "paper", "title": "KG Construction",
            "expert_role": "通讯作者", "status": "completed",
        })
        assert resp.status_code == 201

    def test_list(self, client):
        client.post(f"{API}/experts", json={"name": "专家"})
        client.post(f"{API}/experts/1/outcomes", json={"outcome_type": "project", "title": "A"})
        client.post(f"{API}/experts/1/outcomes", json={"outcome_type": "patent", "title": "B"})
        assert len(client.get(f"{API}/experts/1/outcomes").json()) == 2

    def test_update(self, client):
        client.post(f"{API}/experts", json={"name": "专家"})
        client.post(f"{API}/experts/1/outcomes", json={"outcome_type": "project", "title": "旧"})
        resp = client.put(f"{API}/outcomes/1", json={
            "outcome_type": "project", "title": "已结题", "status": "completed",
        })
        assert resp.status_code == 200
        assert resp.json()["title"] == "已结题"

    def test_nonexistent_expert(self, client):
        assert client.post(f"{API}/experts/999/outcomes", json={
            "outcome_type": "paper", "title": "x",
        }).status_code == 404


# ================================================================
# 联合培养
# ================================================================

class TestTrainingInfo:
    def test_create(self, client):
        client.post(f"{API}/experts", json={"name": "专家"})
        resp = client.post(f"{API}/experts/1/training", json={
            "candidate_name": "研究生A", "school": "某大学",
            "research_topic": "LLM推理优化", "cooperation_willingness": "高",
        })
        assert resp.status_code == 201

    def test_list(self, client):
        client.post(f"{API}/experts", json={"name": "专家"})
        client.post(f"{API}/experts/1/training", json={"research_topic": "课题1"})
        client.post(f"{API}/experts/1/training", json={"research_topic": "课题2"})
        assert len(client.get(f"{API}/experts/1/training").json()) == 2


# ================================================================
# 数据质量
# ================================================================

class TestDataQuality:
    def test_empty(self, client):
        data = client.get(f"{API}/data-quality/experts").json()
        assert data["total_count"] == 0

    def test_with_data(self, client):
        client.post(f"{API}/experts", json={
            "name": "完整专家", "organization": "大学", "title": "教授",
            "research_domain": "AI", "research_direction": "NLP",
        })
        client.post(f"{API}/experts", json={"name": "缺省专家"})
        data = client.get(f"{API}/data-quality/experts").json()
        assert data["total_count"] == 2
        assert data["completeness_pct"] < 100

    def test_duplicate(self, client):
        client.post(f"{API}/experts", json={"name": "重复专家", "organization": "同一大学"})
        client.post(f"{API}/experts", json={"name": "重复专家", "organization": "同一大学"})
        client.post(f"{API}/experts", json={"name": "不同名", "organization": "同一大学"})
        data = client.get(f"{API}/data-quality/experts").json()
        assert len(data["duplicate_candidates"]) == 1


# ================================================================
# 健康检查
# ================================================================

def test_health(client):
    assert client.get("/health").status_code == 200
    assert client.get("/health").json()["status"] == "ok"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
