from mes_data_service.har_store import HARStore
from mes_data_service.query_service import MESQueryService


def test_har_load_health() -> None:
    store = HARStore()
    info = store.health()
    assert info["loaded"] is True
    assert info["entries"] >= 1


def test_production_bundle() -> None:
    service = MESQueryService(HARStore())
    bundle = service.get_production_status()
    assert isinstance(bundle.summary, dict)
    assert isinstance(bundle.records, list)
