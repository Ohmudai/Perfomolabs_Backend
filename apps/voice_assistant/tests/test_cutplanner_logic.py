from cut_planner_service.utilization_engine import UtilizationEngine


def test_utilization_engine() -> None:
    engine = UtilizationEngine()
    result = engine.compute([{"utilization_pct": 85}, {"utilization_pct": 95}])
    assert result["utilization_pct"] == 90.0
