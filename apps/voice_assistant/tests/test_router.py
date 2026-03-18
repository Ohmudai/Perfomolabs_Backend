from command_router.router import CommandRouter


def test_router_has_unknown_fallback() -> None:
    router = CommandRouter()
    result = router.route("something_else")
    assert result.action == "fallback"
