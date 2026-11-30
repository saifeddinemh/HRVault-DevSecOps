import os
import re
import json
import urllib.request
import urllib.parse
import urllib.error
import http.cookiejar

BASE = os.environ["BASE_URL"].rstrip("/")
PASSWORD = os.environ["DEMO_PASSWORD"]

def client():
    return urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(
            http.cookiejar.CookieJar()
        )
    )

def call(c, path, data=None):
    try:
        body = None if data is None else urllib.parse.urlencode(data).encode()
        with c.open(BASE + path, body, timeout=10) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()

def login(name):
    c = client()
    status, page = call(c, "/login")
    assert status == 200
    token = re.search(r'name="csrf" value="([^"]+)"', page).group(1)
    status, _ = call(c, "/login", {
        "username": name,
        "password": PASSWORD,
        "csrf": token
    })
    assert status == 200
    return c

alice = login("alice")
hr = login("rh")

results = {
    "IDOR": call(alice, "/employees/2")[0] == 403,
    "BROKEN_ACCESS_CONTROL": call(alice, "/admin/users")[0] == 403,
    "CSRF": call(alice, "/logout", {})[0] == 403,
    "SQL_INPUT_HANDLING": call(hr, "/employees?q=%27")[0] == 200
}

for name, passed in results.items():
    print(name, ":", "PASS" if passed else "FAIL")

print(json.dumps(results))
raise SystemExit(0 if all(results.values()) else 1)
