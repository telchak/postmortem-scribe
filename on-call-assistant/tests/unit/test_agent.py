"""The assistant's own tool. No network involved."""

from app.agent import who_is_on_call


def test_it_says_who_looks_after_a_service():
    assert "#payments-on-call" in who_is_on_call("checkout-api")
    assert "nobody" in who_is_on_call("a-service-that-we-do-not-know")
