from .core import (
    AppServer,
    Broker,
    PollingClient,
    SeatStore,
    choose_store,
    deliver_webhook,
    verify_webhook,
)


def main():
    store=SeatStore(); broker=Broker()
    s1,s2=AppServer("server-1",store,broker),AppServer("server-2",store,broker)
    s1.connect_client("fan-on-server-1"); s2.connect_client("fan-on-server-2")
    poller=PollingClient(store)
    print("poll before sale:",poller.poll("B12"),"requests:",poller.requests)
    print("sold on server-1, pushed to:",s1.sell_and_push("B12","fan-9"))
    print("push received server-2:",s2.pushed)
    print("poll after sale:",poller.poll("B12"),"requests:",poller.requests)
    print("webhook:",deliver_webhook({"order":"ord-1","seat":"B12"},lambda p,sig: verify_webhook(p,sig)))
    print("orders store:",choose_store(needs_joins=True,needs_transactions=True))
    print("clickstream store:",choose_store(flexible_schema=True,huge_write_volume=True,key_value_access_only=True))
if __name__=="__main__": main()
