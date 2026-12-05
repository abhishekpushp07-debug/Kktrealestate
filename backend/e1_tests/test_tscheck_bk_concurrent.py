import threading
from _cxbk import B, body, cust, free_flats, kkt, seq, ts7101  # noqa: F401
def test_concurrent_same_flat_one_wins_no_gap():
    c = ts7101(); fl = free_flats(c); assert len(fl) >= 3, "need 3 free flats in TS7101"
    a = c.post("/bookings", json=body(c,"bk595",fl[0])); assert a.status_code==201, a.text
    bodies=[body(c,"bk595",fl[1]) for _ in range(3)]; out=[None]*3; bar=threading.Barrier(3)
    def run(i): bar.wait(); out[i]=c.post("/bookings", json=bodies[i])
    ts=[threading.Thread(target=run,args=(i,)) for i in range(3)]; [t.start() for t in ts]; [t.join() for t in ts]
    codes=sorted(r.status_code for r in out); print(codes, [r.text[:120] for r in out if r.status_code!=201])
    assert codes==[201,409,409], codes
    assert all(("already booked" in r.text.lower() or "is booked" in r.text.lower()) for r in out if r.status_code==409)
    win=[r.json() for r in out if r.status_code==201][0]
    b = c.post("/bookings", json=body(c,"bk595",fl[2])); assert b.status_code==201, b.text
    na,nw,nb=a.json()["booking_number"],win["booking_number"],b.json()["booking_number"]; print(na,nw,nb)
    assert seq(nw)==seq(na)+1 and seq(nb)==seq(nw)+1
