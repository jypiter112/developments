#!/usr/bin/env python3
"""
Minimal local authenticator app (TOTP, RFC 6238). Standard library only.

Works with any service that offers "authenticator application" setup,
including the University of Turku (UTU) MFA, which accepts standard
6-digit, 30-second codes.

Usage:
    python authenticator.py add utu            # paste otpauth:// link or setup key
    python authenticator.py add-qr utu qr.png  # read a QR screenshot (needs opencv-python)
    python authenticator.py code utu           # print the current code
    python authenticator.py code utu --watch   # live code with countdown
    python authenticator.py list
    python authenticator.py remove utu
    python authenticator.py test               # check against official RFC 6238 vectors
"""
import argparse
import base64
import getpass
import hashlib
import hmac
import json
import os
import struct
import sys
import time
from pathlib import Path
from urllib.parse import parse_qs, urlparse

STORE = Path.home() / ".local_authenticator.json"


# ---------------------------------------------------------------- core TOTP

def _decode_secret(secret_b32: str) -> bytes:
    s = secret_b32.replace(" ", "").replace("-", "").upper()
    s += "=" * (-len(s) % 8)
    return base64.b32decode(s)


def totp(secret_b32, for_time=None, digits=6, period=30, algorithm="SHA1"):
    """Return the one-time code for the given moment (default: now)."""
    key = _decode_secret(secret_b32)
    t = time.time() if for_time is None else for_time
    counter = int(t // period)
    digest = hmac.new(
        key, struct.pack(">Q", counter), getattr(hashlib, algorithm.lower())
    ).digest()
    offset = digest[-1] & 0x0F
    value = struct.unpack(">I", digest[offset:offset + 4])[0] & 0x7FFFFFFF
    return str(value % (10 ** digits)).zfill(digits)


# ------------------------------------------------------------------ storage

def load():
    if not STORE.exists():
        return {}
    return json.loads(STORE.read_text())


def save(data):
    # Created with owner-only permissions (0600).
    fd = os.open(STORE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(data, f, indent=2)


def parse_setup_text(text: str) -> dict:
    """Accept either an otpauth://totp/... link or a bare base32 setup key."""
    text = text.strip()
    if text.startswith("otpauth://"):
        q = parse_qs(urlparse(text).query)
        return {
            "secret": q["secret"][0],
            "digits": int(q.get("digits", ["6"])[0]),
            "period": int(q.get("period", ["30"])[0]),
            "algorithm": q.get("algorithm", ["SHA1"])[0].upper(),
        }
    return {"secret": text, "digits": 6, "period": 30, "algorithm": "SHA1"}


def store_account(name, entry):
    _decode_secret(entry["secret"])  # fail early if the secret is invalid
    data = load()
    data[name] = entry
    save(data)
    print(f"Saved '{name}'. Current code: {code_for(entry)}")


def code_for(entry):
    return totp(entry["secret"], digits=entry["digits"],
                period=entry["period"], algorithm=entry["algorithm"])


# ----------------------------------------------------------------- commands

def cmd_add(args):
    text = getpass.getpass("Paste otpauth:// link or setup key (hidden): ")
    store_account(args.name, parse_setup_text(text))


def cmd_add_qr(args):
    try:
        import cv2
    except ImportError:
        sys.exit("QR reading needs OpenCV:  pip install opencv-python")
    img = cv2.imread(args.image)
    if img is None:
        sys.exit(f"Could not open image: {args.image}")
    text, _, _ = cv2.QRCodeDetector().detectAndDecode(img)
    if not text:
        sys.exit("No QR code found in that image.")
    store_account(args.name, parse_setup_text(text))


def cmd_code(args):
    data = load()
    if args.name not in data:
        sys.exit(f"No account named '{args.name}'. Try: list")
    entry = data[args.name]
    if not args.watch:
        print(code_for(entry))
        return
    try:
        while True:
            left = entry["period"] - int(time.time()) % entry["period"]
            print(f"\r{args.name}: {code_for(entry)}  (expires in {left:2d}s) ",
                  end="", flush=True)
            time.sleep(1)
    except KeyboardInterrupt:
        print()


def cmd_list(_args):
    data = load()
    if not data:
        print("No accounts yet.")
    for name in data:
        print(name)


def cmd_remove(args):
    data = load()
    if data.pop(args.name, None) is None:
        sys.exit(f"No account named '{args.name}'.")
    save(data)
    print(f"Removed '{args.name}'.")


def cmd_test(_args):
    # Official SHA-1 test vectors from RFC 6238, Appendix B (8 digits).
    secret = base64.b32encode(b"12345678901234567890").decode()
    vectors = {
        59: "94287082",
        1111111109: "07081804",
        1111111111: "14050471",
        1234567890: "89005924",
        2000000000: "69279037",
        20000000000: "65353130",
    }
    ok = True
    for t, expected in vectors.items():
        got = totp(secret, for_time=t, digits=8)
        status = "OK " if got == expected else "FAIL"
        ok &= got == expected
        print(f"{status} t={t:<12} expected={expected} got={got}")
    sys.exit(0 if ok else 1)


def main():
    p = argparse.ArgumentParser(description="Local TOTP authenticator")
    sub = p.add_subparsers(dest="cmd", required=True)

    a = sub.add_parser("add");    a.add_argument("name");  a.set_defaults(fn=cmd_add)
    q = sub.add_parser("add-qr"); q.add_argument("name"); q.add_argument("image")
    q.set_defaults(fn=cmd_add_qr)
    c = sub.add_parser("code");   c.add_argument("name")
    c.add_argument("--watch", action="store_true"); c.set_defaults(fn=cmd_code)
    sub.add_parser("list").set_defaults(fn=cmd_list)
    r = sub.add_parser("remove"); r.add_argument("name"); r.set_defaults(fn=cmd_remove)
    sub.add_parser("test").set_defaults(fn=cmd_test)

    args = p.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
