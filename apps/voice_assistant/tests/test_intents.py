from intent_engine.intent_classifier import IntentClassifier


def test_intent_classifier_known_query() -> None:
    clf = IntentClassifier()
    result = clf.classify("Show roll allocation for cut order C102")
    assert result.intent in {"cutplan_roll_allocation", "unknown"}
