import pytest
from websockets_data.core import (
    AppServer,
    Broker,
    PollingClient,
    SeatError,
    SeatStore,
    choose_store,
    deliver_webhook,
    sign_webhook,
    verify_webhook,
)


def setup_two():
    store=SeatStore(); broker=Broker()
    s1,s2=AppServer("server-1",store,broker),AppServer("server-2",store,broker)
    s1.connect_client("c1"); s2.connect_client("c2"); return store,broker,s1,s2
def test_push_reaches_other_server():
    _store,_broker,s1,s2=setup_two(); s1.sell_and_push("B12","fan-9")
    assert s2.pushed and s2.pushed[0][1]["seat"]=="B12"
def test_polling_stale_until_next_poll():
    store=SeatStore(); p=PollingClient(store)
    assert p.poll("B12")=="available"; store.sell("B12","fan-9")
    assert p.seen==["available"]
    assert p.poll("B12").startswith("sold") and p.requests==2
def test_double_sell_rejected():
    store=SeatStore(); store.sell("B12","a")
    with pytest.raises(SeatError): store.sell("B12","b")
def test_unauthorized_subscriber_rejected():
    with pytest.raises(SeatError): Broker().subscribe("seat-updates","s1",lambda m:None,token="wrong")
def test_webhook_signature_roundtrip():
    p={"order":"ord-1"}; assert verify_webhook(p,sign_webhook(p))
def test_webhook_bad_signature_rejected():
    assert not verify_webhook({"order":"ord-1"},"deadbeef")
def test_webhook_retry_then_success():
    calls=[0]
    def flaky(p,sig):
        calls[0]+=1; return calls[0]>=3 and verify_webhook(p,sig)
    assert deliver_webhook({"order":"o"},flaky)=={"delivered":True,"attempts":3}
def test_webhook_gives_up():
    assert deliver_webhook({"order":"o"},lambda p,s:False)["delivered"] is False
def test_sql_for_transactions():
    assert choose_store(needs_joins=True,needs_transactions=True)["choice"]=="SQL"
def test_nosql_for_key_value():
    assert choose_store(flexible_schema=True,key_value_access_only=True)["choice"]=="NoSQL"
def test_store_tie_honest():
    assert choose_store()["choice"]=="either"
def test_version_increments():
    store=SeatStore(); assert store.sell("B12","a")==1 and store.sell("B13","b")==2
