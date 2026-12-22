"""Polling vs push, pub/sub across servers, webhooks, SQL vs NoSQL choice."""
import hashlib
import hmac
import json
from dataclasses import dataclass, field


class SeatError(Exception): pass
@dataclass
class SeatStore:
    seats: dict = field(default_factory=lambda: {"B12":"available","B13":"available"})
    version: int = 0
    def sell(self, seat, buyer):
        if self.seats.get(seat)!="available": raise SeatError(f"seat {seat} not available")
        self.seats[seat]=f"sold:{buyer}"; self.version+=1; return self.version
    def status(self, seat): return self.seats.get(seat)
@dataclass
class Broker:
    subscribers: dict = field(default_factory=dict)
    def subscribe(self, topic, server, callback, token=None):
        if token!="valid-subscriber-token": raise SeatError("unauthorized subscriber rejected")
        self.subscribers.setdefault(topic,[]).append((server,callback))
    def publish(self, topic, message):
        delivered=[]
        for server,cb in self.subscribers.get(topic,[]):
            cb(message); delivered.append(server)
        return delivered
@dataclass
class AppServer:
    name: str; store: SeatStore; broker: Broker
    pushed: list = field(default_factory=list)
    def connect_client(self, client_id):
        self.broker.subscribe("seat-updates",self.name,
            lambda m: self.pushed.append((client_id,m)),token="valid-subscriber-token")
    def sell_and_push(self, seat, buyer):
        v=self.store.sell(seat,buyer)
        return self.broker.publish("seat-updates",{"seat":seat,"status":"sold","version":v})
class PollingClient:
    def __init__(self, store, interval=5):
        self.store,self.interval,self.seen,self.requests=store,interval,[],0
    def poll(self, seat):
        self.requests+=1; s=self.store.status(seat); self.seen.append(s); return s
WEBHOOK_SECRET=b"demo-webhook-secret"
def sign_webhook(payload):
    return hmac.new(WEBHOOK_SECRET,json.dumps(payload,sort_keys=True).encode(),hashlib.sha256).hexdigest()
def verify_webhook(payload, signature):
    return hmac.compare_digest(sign_webhook(payload),signature or "")
def deliver_webhook(payload, receiver, max_attempts=3):
    sig=sign_webhook(payload)
    for attempt in range(1,max_attempts+1):
        if receiver(payload,sig): return {"delivered":True,"attempts":attempt}
    return {"delivered":False,"attempts":max_attempts}
def choose_store(needs_joins=False,needs_transactions=False,flexible_schema=False,
                 huge_write_volume=False,key_value_access_only=False):
    sql=(2 if needs_joins else 0)+(2 if needs_transactions else 0)
    nosql=(2 if flexible_schema else 0)+(1 if huge_write_volume else 0)+(2 if key_value_access_only else 0)
    if sql==nosql: return {"choice":"either","reason":"scores tie; decide on access patterns"}
    if sql>nosql: return {"choice":"SQL","reason":"joins/transactions (orders + seats + payments must agree)"}
    return {"choice":"NoSQL","reason":"flexible schema / key-value access at high write volume"}
