"""Phase 1 — infrastructure layer tests.

Repository round-trips and, most importantly, factory-scoped querying at
the repository level (Factory Independence principle).
"""

import os
import tempfile
from uuid import uuid4

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from src.domain.models.decision import Decision, Recommendation, Task
from src.domain.models.factory import Factory, FactoryStatus
from src.domain.models.operational_model import OperationalModel
from src.domain.models.rules import Alert, Rule, RuleSeverity, RuleStatus, RuleType
from src.infrastructure.database import Base
from src.infrastructure.models import (  # noqa: F401  (register tables)
    AlertRow,
    DecisionRow,
    FactoryRow,
    OperationalModelRow,
    RecommendationRow,
    RuleRow,
    TaskRow,
)
from src.infrastructure.repositories import (
    AlertRepository,
    DecisionRepository,
    FactoryRepository,
    OperationalModelRepository,
    RecommendationRepository,
    RuleRepository,
    TaskRepository,
)

pytestmark = pytest.mark.integration


def _make_factory(name: str, code: str) -> Factory:
    return Factory(
        name=name,
        code=code,
        status=FactoryStatus(
            overall_health="Healthy",
            sales_status="On Target",
            production_status="Running",
            inventory_status="Adequate",
            purchasing_status="On Track",
            maintenance_status="Scheduled",
        ),
        data_quality_score=90.0,
    )


@pytest.fixture()
def session():
    db_path = os.path.join(tempfile.mkdtemp(prefix="ai_eos_repo_test_"), "repo.db")
    engine = create_engine(f"sqlite:///{db_path}", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    s = Session()
    yield s
    s.close()


@pytest.fixture()
def two_factories(session):
    repo = FactoryRepository(session)
    a = repo.add(_make_factory("Factory A", "FA-001"))
    b = repo.add(_make_factory("Factory B", "FB-001"))
    return a, b


def test_factory_repository_roundtrip(session):
    repo = FactoryRepository(session)
    factory = repo.add(_make_factory("Roundtrip", "RT-001"))

    fetched = repo.get(factory.id)
    assert fetched is not None
    assert fetched.id == factory.id
    assert fetched.name == "Roundtrip"
    assert fetched.status.overall_health == "Healthy"

    all_factories = repo.list_all()
    assert any(f.id == factory.id for f in all_factories)


def test_operational_model_repository_upsert(session, two_factories):
    a, _ = two_factories
    repo = OperationalModelRepository(session)

    model = OperationalModel(factory_id=a.id)
    repo.save(model)
    assert repo.get_by_factory(a.id).version == 1

    # Saving again updates the same row instead of duplicating.
    model.version += 1
    repo.save(model)
    fetched = repo.get_by_factory(a.id)
    assert fetched.version == 2
    assert session.query(OperationalModelRow).filter_by(factory_id=a.id).count() == 1


def test_rule_scoping_by_factory(session, two_factories):
    a, b = two_factories
    repo = RuleRepository(session)

    rule_a = Rule(factory_id=a.id, name="Rule A", description="a", type=RuleType.ALERT,
                  status=RuleStatus.ACTIVE)
    rule_b = Rule(factory_id=b.id, name="Rule B", description="b", type=RuleType.ALERT,
                  status=RuleStatus.ACTIVE)
    repo.add(rule_a)
    repo.add(rule_b)

    rules_a = repo.list_by_factory(a.id)
    rules_b = repo.list_by_factory(b.id)
    assert [r.name for r in rules_a] == ["Rule A"]
    assert [r.name for r in rules_b] == ["Rule B"]

    # get_for_factory enforces the factory boundary
    assert repo.get_for_factory(a.id, rule_b.id) is None
    assert repo.get_for_factory(b.id, rule_b.id) is not None

    # active_only filter
    rule_b.is_active = False
    repo.update(rule_b)
    assert repo.list_by_factory(b.id, active_only=True) == []


def test_alert_scoping_and_status_filter(session, two_factories):
    a, b = two_factories
    repo = AlertRepository(session)

    alert_a = Alert(factory_id=a.id, title="A alert", description="d", severity=RuleSeverity.HIGH)
    alert_b = Alert(factory_id=b.id, title="B alert", description="d", severity=RuleSeverity.LOW,
                    status="resolved")
    repo.add(alert_a)
    repo.add(alert_b)

    assert [x.title for x in repo.list_by_factory(a.id)] == ["A alert"]
    assert repo.list_by_factory(a.id, status="resolved") == []
    assert [x.title for x in repo.list_by_factory(b.id, status="resolved")] == ["B alert"]
    assert repo.get_for_factory(a.id, alert_b.id) is None


def test_decision_recommendation_task_scoping(session, two_factories):
    a, b = two_factories
    decisions = DecisionRepository(session)
    recs = RecommendationRepository(session)
    tasks = TaskRepository(session)

    from src.domain.models.decision import Explanation

    d_a = Decision(factory_id=a.id, title="D-A", description="d")
    d_b = Decision(factory_id=b.id, title="D-B", description="d")
    decisions.add(d_a)
    decisions.add(d_b)

    r_a = Recommendation(factory_id=a.id, title="R-A", description="d", confidence=80.0,
                         reasoning="r", explanation=Explanation(why="w", confidence=80.0))
    recs.add(r_a)

    t_a = Task(factory_id=a.id, title="T-A", description="d", decision_id=d_a.id)
    t_b = Task(factory_id=b.id, title="T-B", description="d", decision_id=d_b.id)
    tasks.add(t_a)
    tasks.add(t_b)

    assert [d.title for d in decisions.list_by_factory(a.id)] == ["D-A"]
    assert decisions.get_for_factory(a.id, d_b.id) is None
    assert decisions.get_for_factory(b.id, d_b.id).title == "D-B"

    assert [r.title for r in recs.list_by_factory(a.id)] == ["R-A"]
    assert recs.get_for_factory(b.id, r_a.id) is None

    assert [t.title for t in tasks.list_by_factory(a.id)] == ["T-A"]
    assert [t.title for t in tasks.list_by_factory(b.id, open_only=True)] == ["T-B"]
    assert tasks.get_for_factory(a.id, t_b.id) is None

    # open_only excludes completed/verified
    t_a.status = t_a.status.COMPLETED
    tasks.update(t_a)
    assert tasks.list_by_factory(a.id, open_only=True) == []
