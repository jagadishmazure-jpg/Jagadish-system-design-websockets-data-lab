import pathlib
import sys

sys.path.insert(0,str(pathlib.Path(__file__).parent/"src"))
from websockets_data.core import Broker, SeatError, SeatStore, verify_webhook

store=SeatStore(); store.sell("B12","fan-1")
try:
    store.sell("B12","fan-2"); raise SystemExit("FAIL double-sell accepted")
except SeatError: print("PASS seat B12 double-sell rejected")
try:
    Broker().subscribe("seat-updates","evil",lambda m:None,token="guess"); raise SystemExit("FAIL unauth subscriber accepted")
except SeatError: print("PASS unauthorized pub/sub subscriber rejected")
assert not verify_webhook({"order":"ord-1","amount":999},"forged"); print("PASS forged webhook signature rejected")
print("EVAL GATE: PASS")
