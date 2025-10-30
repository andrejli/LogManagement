import sys
import types
import pytest
from tools import ntp_sync

def test_check_ntp_sync(monkeypatch):
    # Patch ntplib to simulate NTP offset < 5s
    class FakeResponse:
        tx_time = 1000
    class FakeNTPClient:
        def request(self, server, version):
            class Resp: tx_time = 1000
            return Resp()
    monkeypatch.setitem(sys.modules, "ntplib", types.SimpleNamespace(NTPClient=lambda: FakeNTPClient()))
    import time
    monkeypatch.setattr(time, "time", lambda: 1002)
    assert ntp_sync.check_ntp_sync("pool.ntp.org") is True

    # Patch ntplib to simulate NTP offset > 5s
    monkeypatch.setattr(time, "time", lambda: 1010)
    assert ntp_sync.check_ntp_sync("pool.ntp.org") is False
