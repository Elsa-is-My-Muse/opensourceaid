## Summary
When a persistent MQTT v5.0 client (`Clean Start = 0`, `Session Expiry Interval = 120`) establishes `Topic Alias = 1` on `conn1`, disconnects cleanly, and then resumes the session on `conn2` (`Clean Start = 0`, `Session Expiry Interval = 0`, `Session Present = 1`) and sends a QoS 1 `PUBLISH` with an empty Topic Name (`""`) and `Topic Alias = 1` without establishing any alias on `conn2`, NanoMQ does not reject it as a Protocol Error or close `conn2`. Instead, NanoMQ acknowledges it with `PUBACK (0x00)` and routes the payload (`b'leaked'`) to `conn1`'s topic.

Reproduced 3/3 on NanoMQ `0.25.7` (`mirror.gcr.io/emqx/nanomq:0.25.7`, Image ID `sha256:ed5a9bb892f58e59aa4e47a9932fb7e056f5ae57ba201414c793b8c961587784`) and 3/3 on `0.25.6`. Comparison brokers (EMQX 6.3.0 and Eclipse Mosquitto 2.1.2) did not reproduce the issue (0/3 each, closing `conn2` without routing the message).

## Specification
OASIS MQTT v5.0:
- Section 3.3.2.3.4 (`[MQTT-3.3.2-7]`):
  > Topic Alias mappings exist only within a Network Connection and last only for the lifetime of that Network Connection. A receiver MUST NOT carry forward any Topic Alias mappings from one Network Connection to another [MQTT-3.3.2-7].
- Section 3.3.4 (PUBLISH Actions, item 3(a)):
  > 3) If the receiver does not already have a mapping for this Topic Alias
  >    a) If the packet has a zero length Topic Name field it is a Protocol Error and the receiver uses DISCONNECT with Reason Code of 0x82 (Protocol Error) as described in section 4.13.
- Section 4.13.1 (`[MQTT-4.13.1-1]`):
  > When a Server detects a Malformed Packet or Protocol Error, and a Reason Code is given in the specification, it MUST close the Network Connection [MQTT-4.13.1-1].

## Steps to Reproduce
1. Run NanoMQ `0.25.7` with default configuration on container port `1883` (in local verification mapped to `127.0.0.1:19913`).
2. Run the self-contained Python 3 standard-library reproducer (`repro_nanomq_inbound_topic_alias_persists.py`, substituting `19913` for the local port mapping above):
   ```bash
   python3 repro_nanomq_inbound_topic_alias_persists.py 127.0.0.1 1883
   ```
   Exit codes: `1` = reproduced (`RESULT: REPRODUCED`), `0` = not reproduced, `2` = precondition/control failure.

## Actual vs Control
Verbatim Run 1 trace on NanoMQ `0.25.7`:

```text
  [obs] --> CONNECT id=obs-a543ec8eb6 cs=1 sei=0             102000044d5154540502003c051100000000000e6f62732d61353433656338656236
  [obs] <-- CONNACK sp=0 rc=0x00                              20160000132a012901280111000000002204002710000000
  [obs] --> SUBSCRIBE 'repro/ta/a543ec8eb6' qos=1            82190001000013726570726f2f74612f6135343365633865623601
  [obs] <-- SUBACK pid=1 codes=['0x1']                       900400010001
  [conn1] --> CONNECT id=ta-a543ec8eb6 cs=0 sei=120            101f00044d5154540500003c051100000078000d74612d61353433656338656236
  [conn1] <-- CONNACK sp=0 rc=0x00                              20160000132a012901280111000000782204002710000000
  [conn1] --> PUBLISH 'repro/ta/a543ec8eb6' alias=1 b'setup'   32200013726570726f2f74612f613534336563386562360001032300017365747570
  [conn1] <-- PUBACK pid=1 rc=0x00 props={}          40020001
  [obs] <-- PUBLISH qos=1 dup=0 ret=0 pid=1 topic='repro/ta/a543ec8eb6' pay=b'setup' 321d0013726570726f2f74612f613534336563386562360001007365747570
  [obs] --> PUBACK pid=1                                     40020001
  [conn1] --> PUBLISH '' alias=1 b'same-conn' (control)        3211000000020323000173616d652d636f6e6e
  [conn1] <-- PUBACK pid=2 rc=0x00 props={}          40020002
  [obs] <-- PUBLISH qos=1 dup=0 ret=0 pid=2 topic='repro/ta/a543ec8eb6' pay=b'same-conn' 32210013726570726f2f74612f6135343365633865623600020073616d652d636f6e6e
  [obs] --> PUBACK pid=2                                     40020002
  [conn1] --> DISCONNECT rc=0x00                               e000
  [conn2] --> CONNECT id=ta-a543ec8eb6 cs=0 sei=0              101f00044d5154540500003c051100000000000d74612d61353433656338656236
  [conn2] <-- CONNACK sp=1 rc=0x00                              20160100132a012901280111000000002204002710000000
  [conn2] --> PUBLISH '' alias=1 b'leaked' (MUST fail)         320e00000003032300016c65616b6564
  [conn2] <-- PUBACK pid=3 rc=0x00 props={}          40020003
  [obs] <-- PUBLISH qos=1 dup=0 ret=0 pid=3 topic='repro/ta/a543ec8eb6' pay=b'leaked' 321e0013726570726f2f74612f613534336563386562360003006c65616b6564
  [obs] --> PUBACK pid=3                                     40020003
control (same-conn alias=1): delivered=True (srv_tam=1024)
arm (conn2 stale alias=1)  : sp=1 c2_closed=False c2_pkts=[(4, 0)] leaked_to_obs=True
RESULT: REPRODUCED (conn1 Topic Alias mapping persisted to conn2 and routed message)
  [conn2] --> DISCONNECT rc=0x00 sei=0                         e00700051100000000
  [obs] --> DISCONNECT rc=0x00                               e000
```

## Environment
- NanoMQ: `0.25.7` (`mirror.gcr.io/emqx/nanomq:0.25.7`, Image ID `sha256:ed5a9bb892f58e59aa4e47a9932fb7e056f5ae57ba201414c793b8c961587784`) and `0.25.6`
- OS: Ubuntu 22.04.5 LTS (`x86_64`, Docker Engine 29.4.3)

<details>
<summary>repro_nanomq_inbound_topic_alias_persists.py</summary>

```python
#!/usr/bin/env python3
"""Self-contained MQTT v5.0 reproducer: Client-to-server Topic Alias mapping persists across Network Connections.

Target: NanoMQ 0.25.7 (and 0.25.6)
OASIS Clauses: [MQTT-3.3.2-7], [MQTT-4.13.1-1], Section 3.3.2.3.4
Standard library only, no external dependencies.
Usage: python3 repro_nanomq_inbound_topic_alias_persists.py [host] [port]

Exit codes:
  1 = reproduced (conn2 with empty topic + stale Topic Alias=1 succeeded and routed message to conn1's topic)
  0 = not reproduced (conn2 rejected stale Topic Alias=1 without routing message)
  2 = precondition/control failure"""
import socket
import struct
import sys
import time
import uuid


def enc_vbi(n):
    out = bytearray()
    while True:
        b = n % 128
        n //= 128
        if n > 0:
            b |= 0x80
        out.append(b)
        if n == 0:
            return bytes(out)


def dec_vbi(buf, pos):
    mult, val = 1, 0
    for _ in range(4):
        b = buf[pos]
        pos += 1
        val += (b & 0x7F) * mult
        if (b & 0x80) == 0:
            return val, pos
        mult *= 128
    raise ValueError("malformed VBI")


def enc_utf8(s):
    b = s.encode("utf-8")
    return struct.pack("!H", len(b)) + b


def dec_utf8(buf, pos):
    ln = struct.unpack("!H", buf[pos:pos + 2])[0]
    return buf[pos + 2:pos + 2 + ln].decode("utf-8", "replace"), pos + 2 + ln


def enc_bin(b):
    return struct.pack("!H", len(b)) + b


def dec_bin(buf, pos):
    ln = struct.unpack("!H", buf[pos:pos + 2])[0]
    return buf[pos + 2:pos + 2 + ln], pos + 2 + ln


def enc_props(props):
    if not props:
        return b"\x00"
    body = bytearray()
    for pid, val in props:
        body.extend(enc_vbi(pid))
        if pid in (0x01, 0x17, 0x19, 0x24, 0x25, 0x28, 0x29, 0x2A):
            body.append(int(val))
        elif pid in (0x13, 0x21, 0x22, 0x23):
            body.extend(struct.pack("!H", int(val)))
        elif pid in (0x02, 0x11, 0x18, 0x27):
            body.extend(struct.pack("!I", int(val)))
        elif pid == 0x0B:
            body.extend(enc_vbi(int(val)))
        elif pid in (0x09, 0x16):
            body.extend(enc_bin(val))
        elif pid == 0x26:
            body.extend(enc_utf8(val[0]) + enc_utf8(val[1]))
        else:
            body.extend(enc_utf8(val))
    return enc_vbi(len(body)) + bytes(body)


def dec_props(buf, pos, end):
    out = {}
    while pos < end:
        pid, pos = dec_vbi(buf, pos)
        if pid in (0x01, 0x17, 0x19, 0x24, 0x25, 0x28, 0x29, 0x2A):
            val, pos = buf[pos], pos + 1
            out[pid] = val
        elif pid in (0x13, 0x21, 0x22, 0x23):
            val, pos = struct.unpack("!H", buf[pos:pos + 2])[0], pos + 2
            out[pid] = val
        elif pid in (0x02, 0x11, 0x18, 0x27):
            val, pos = struct.unpack("!I", buf[pos:pos + 4])[0], pos + 4
            out[pid] = val
        elif pid == 0x0B:
            val, pos = dec_vbi(buf, pos)
            out.setdefault(0x0B, []).append(val)
        elif pid in (0x09, 0x16):
            val, pos = dec_bin(buf, pos)
            out[pid] = val
        elif pid == 0x26:
            k, pos = dec_utf8(buf, pos)
            v, pos = dec_utf8(buf, pos)
            out.setdefault(0x26, []).append((k, v))
        else:
            val, pos = dec_utf8(buf, pos)
            out[pid] = val
    return out


def build_connect(cid, clean_start=True, keepalive=60, props=None, will=None):
    flags = 0x02 if clean_start else 0x00
    payload = bytearray(enc_utf8(cid))
    if will is not None:
        wtopic, wpay, wqos, wprops = will
        flags |= 0x04 | ((wqos & 3) << 3)
        payload.extend(enc_props(wprops) + enc_utf8(wtopic) + enc_bin(wpay))
    vh = enc_utf8("MQTT") + bytes([5, flags]) + struct.pack("!H", keepalive) + enc_props(props)
    body = vh + bytes(payload)
    return bytes([0x10]) + enc_vbi(len(body)) + body


def build_subscribe(pid, topic, qos=1, opts_extra=0, props=None):
    body = struct.pack("!H", pid) + enc_props(props) + enc_utf8(topic) + bytes([(qos & 3) | opts_extra])
    return bytes([0x82]) + enc_vbi(len(body)) + body


def build_publish(topic, payload, qos=1, retain=False, dup=False, pid=1, props=None):
    flags = (0x08 if dup else 0) | ((qos & 3) << 1) | (1 if retain else 0)
    body = enc_utf8(topic)
    if qos > 0:
        body += struct.pack("!H", pid)
    body += enc_props(props) + payload
    return bytes([0x30 | flags]) + enc_vbi(len(body)) + body


def build_ack(ptype, pid, rc=0x00):
    flags = 0x02 if ptype == 6 else 0x00
    body = struct.pack("!H", pid) if rc == 0x00 else struct.pack("!HB", pid, rc)
    return bytes([(ptype << 4) | flags]) + enc_vbi(len(body)) + body


def build_disconnect(rc=0x00, props=None):
    if rc == 0x00 and not props:
        return b"\xe0\x00"
    body = bytes([rc]) + enc_props(props)
    return bytes([0xE0]) + enc_vbi(len(body)) + body


class Conn:
    def __init__(self, host, port, label):
        self.label = label
        self.sock = socket.create_connection((host, port), timeout=5.0)
        self.buf = bytearray()
        self.eof = False
        self.closed = False

    def send(self, desc, raw):
        if self.closed:
            return
        hx = raw.hex() if len(raw) <= 80 else raw[:36].hex() + f"...({len(raw)}B)"
        print(f"  [{self.label}] --> {desc:<48s} {hx}")
        self.sock.sendall(raw)

    def recv_pkt(self, timeout=2.0):
        deadline = time.monotonic() + timeout
        while True:
            pkt = self._try_parse()
            if pkt is not None:
                return pkt
            if self.eof or self.closed:
                return None
            rem = deadline - time.monotonic()
            if rem <= 0:
                return None
            self.sock.settimeout(rem)
            try:
                chunk = self.sock.recv(4096)
            except socket.timeout:
                return None
            except OSError:
                self.eof = True
                return None
            if not chunk:
                self.eof = True
                return None
            self.buf.extend(chunk)

    def _try_parse(self):
        if len(self.buf) < 2:
            return None
        mult, rl, pos = 1, 0, 1
        while True:
            if pos >= len(self.buf):
                return None
            b = self.buf[pos]
            pos += 1
            rl += (b & 0x7F) * mult
            if (b & 0x80) == 0:
                break
            mult *= 128
            if pos > 5:
                raise ValueError("bad remaining length")
        total = pos + rl
        if len(self.buf) < total:
            return None
        raw = bytes(self.buf[:total])
        del self.buf[:total]
        ptype = raw[0] >> 4
        flags = raw[0] & 0x0F
        body = raw[pos:]
        info = {"type": ptype, "flags": flags, "raw": raw, "props": {}}
        hx = raw.hex() if len(raw) <= 80 else raw[:36].hex() + f"...({len(raw)}B)"
        if ptype == 2:
            sp, rc = body[0] & 1, body[1]
            plen, p = dec_vbi(body, 2) if len(body) > 2 else (0, 2)
            props = dec_props(body, p, p + plen) if plen else {}
            info.update({"sp": sp, "rc": rc, "props": props})
            print(f"  [{self.label}] <-- CONNACK sp={sp} rc=0x{rc:02x}                              {hx}")
        elif ptype == 3:
            dup, qos, ret = (flags >> 3) & 1, (flags >> 1) & 3, flags & 1
            topic, p = dec_utf8(body, 0)
            pid = None
            if qos > 0:
                pid = struct.unpack("!H", body[p:p + 2])[0]
                p += 2
            plen, p = dec_vbi(body, p)
            props = dec_props(body, p, p + plen) if plen else {}
            payload = body[p + plen:]
            info.update({"dup": dup, "qos": qos, "retain": ret, "topic": topic, "pid": pid, "props": props, "payload": payload})
            ps = repr(payload) if len(payload) <= 24 else f"<{len(payload)}B>"
            print(f"  [{self.label}] <-- PUBLISH qos={qos} dup={dup} ret={ret} pid={pid} topic={topic!r} pay={ps} {hx}")
        elif ptype in (4, 5, 6, 7):
            names = {4: "PUBACK", 5: "PUBREC", 6: "PUBREL", 7: "PUBCOMP"}
            pid = struct.unpack("!H", body[0:2])[0]
            rc = body[2] if len(body) >= 3 else 0x00
            props = {}
            if len(body) > 3:
                plen, p = dec_vbi(body, 3)
                props = dec_props(body, p, p + plen) if plen else {}
            info.update({"pid": pid, "rc": rc, "props": props})
            print(f"  [{self.label}] <-- {names[ptype]} pid={pid} rc=0x{rc:02x} props={props}          {hx}")
        elif ptype == 9:
            pid = struct.unpack("!H", body[0:2])[0]
            plen, p = dec_vbi(body, 2)
            codes = list(body[p + plen:])
            info.update({"pid": pid, "codes": codes})
            print(f"  [{self.label}] <-- SUBACK pid={pid} codes={[hex(c) for c in codes]}                       {hx}")
        elif ptype == 14:
            rc = body[0] if len(body) >= 1 else 0x00
            info["rc"] = rc
            print(f"  [{self.label}] <-- DISCONNECT rc=0x{rc:02x}                                {hx}")
        return info

    def abort_rst(self):
        if self.closed:
            return
        print(f"  [{self.label}] --- TCP RST abort (no DISCONNECT)")
        try:
            self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0))
            self.sock.close()
        except OSError:
            pass
        self.closed = True
        self.eof = True

    def clean_close(self, sei=None):
        if not self.closed and not self.eof:
            try:
                props = [(0x11, sei)] if sei is not None else None
                self.send("DISCONNECT rc=0x00" + (f" sei={sei}" if sei is not None else ""), build_disconnect(0x00, props))
            except OSError:
                pass
        self.close()

    def close(self):
        if not self.closed:
            try:
                self.sock.close()
            except OSError:
                pass
            self.closed = True
            self.eof = True


def main():
    host = sys.argv[1] if len(sys.argv) > 1 else "127.0.0.1"
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 1883
    tag = uuid.uuid4().hex[:10]
    cid = f"ta-{tag}"
    topic = f"repro/ta/{tag}"

    obs = Conn(host, port, "obs")
    c1 = Conn(host, port, "conn1")
    c2 = None
    try:
        obs.send(f"CONNECT id=obs-{tag} cs=1 sei=0", build_connect(f"obs-{tag}", True, props=[(0x11, 0)]))
        if not obs.recv_pkt(3.0):
            return 2
        obs.send(f"SUBSCRIBE '{topic}' qos=1", build_subscribe(1, topic, qos=1))
        sa = obs.recv_pkt(3.0)
        if not sa or sa["type"] != 9 or not sa["codes"] or sa["codes"][0] > 2:
            return 2

        c1.send(f"CONNECT id={cid} cs=0 sei=120", build_connect(cid, False, props=[(0x11, 120)]))
        ca1 = c1.recv_pkt(3.0)
        if not ca1 or ca1["type"] != 2 or ca1["rc"] != 0:
            return 2
        srv_tam = ca1["props"].get(0x22, 0)
        if srv_tam < 1:
            print(f"PRECONDITION FAILED: server Topic Alias Maximum={srv_tam}")
            return 2

        # Establish Topic Alias=1 on conn1 and verify same-conn alias works (control)
        c1.send(f"PUBLISH '{topic}' alias=1 b'setup'", build_publish(topic, b"setup", qos=1, pid=1, props=[(0x23, 1)]))
        a1 = c1.recv_pkt(3.0)
        if not a1 or a1["type"] != 4 or a1["rc"] >= 0x80:
            return 2
        p_setup = obs.recv_pkt(2.0)
        if not p_setup or p_setup["type"] != 3 or p_setup["payload"] != b"setup":
            print("PRECONDITION FAILED: setup publish not observed")
            return 2
        obs.send(f"PUBACK pid={p_setup['pid']}", build_ack(4, p_setup["pid"]))

        c1.send("PUBLISH '' alias=1 b'same-conn' (control)", build_publish("", b"same-conn", qos=1, pid=2, props=[(0x23, 1)]))
        a2 = c1.recv_pkt(3.0)
        if not a2 or a2["type"] != 4 or a2["rc"] >= 0x80:
            print("PRECONDITION FAILED: same-conn alias PUBACK failed")
            return 2
        p_same = obs.recv_pkt(2.0)
        if not p_same or p_same["type"] != 3 or p_same["payload"] != b"same-conn":
            print("PRECONDITION FAILED: same-conn alias not observed")
            return 2
        obs.send(f"PUBACK pid={p_same['pid']}", build_ack(4, p_same["pid"]))

        c1.clean_close()
        time.sleep(0.25)

        # Bug arm: conn2 resumes session and sends empty topic + alias=1 WITHOUT setting mapping
        c2 = Conn(host, port, "conn2")
        c2.send(f"CONNECT id={cid} cs=0 sei=0", build_connect(cid, False, props=[(0x11, 0)]))
        ca2 = c2.recv_pkt(3.0)
        if not ca2 or ca2["type"] != 2 or ca2["rc"] != 0 or ca2["sp"] != 1:
            print(f"PRECONDITION FAILED: conn2 CONNACK={ca2}")
            return 2

        c2.send("PUBLISH '' alias=1 b'leaked' (MUST fail)", build_publish("", b"leaked", qos=1, pid=3, props=[(0x23, 1)]))
        c2_pkts = []
        deadline = time.monotonic() + 1.5
        while time.monotonic() < deadline and not c2.eof:
            rp = c2.recv_pkt(max(0.1, deadline - time.monotonic()))
            if rp:
                c2_pkts.append((rp["type"], rp.get("rc")))
                if rp["type"] == 4:
                    break

        p_leak = obs.recv_pkt(1.5)
        leaked = bool(p_leak and p_leak["type"] == 3 and p_leak["payload"] == b"leaked")
        if leaked and p_leak["qos"] == 1:
            obs.send(f"PUBACK pid={p_leak['pid']}", build_ack(4, p_leak["pid"]))

        print(f"control (same-conn alias=1): delivered=True (srv_tam={srv_tam})")
        print(f"arm (conn2 stale alias=1)  : sp={ca2['sp']} c2_closed={c2.eof} c2_pkts={c2_pkts} leaked_to_obs={leaked}")
        if leaked:
            print("RESULT: REPRODUCED (conn1 Topic Alias mapping persisted to conn2 and routed message)")
            return 1
        print("RESULT: NOT REPRODUCED (stale Topic Alias did not route across connections)")
        return 0
    finally:
        c1.close()
        if c2:
            c2.clean_close(sei=0)
        obs.clean_close()


if __name__ == "__main__":
    sys.exit(main())
```

</details>
