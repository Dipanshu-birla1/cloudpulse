from cloudpulse.backend.monitor import ping_url

def test_ping_invalid_url_returns_down():
    res = ping_url("https://nonexistent.invalid.domain.test", timeout=2)
    assert res["status"] == "DOWN"
    assert res["code"] == 0
