"""End-to-end: a real server on a free port, real HTTP requests, a throwaway test database.

The API tests in tests.py use Django's in-process test client. These go through the
real network stack, Basic auth and content negotiation, the way curl or Postman would.
"""

import base64
import json
import urllib.error
import urllib.request

from django.contrib.auth.models import User
from django.test import LiveServerTestCase

PASSWORD = "e2e-only-password"


class ApiEndToEndTests(LiveServerTestCase):
    # "localhost" on Windows tries IPv6 (::1) first and waits ~2 s per request before
    # falling back to IPv4, where the server listens. The IP skips that wait.
    host = "127.0.0.1"

    def setUp(self):
        User.objects.create_user(username="e2e", password=PASSWORD)
        token = base64.b64encode(f"e2e:{PASSWORD}".encode()).decode()
        self.auth = {"Authorization": f"Basic {token}"}

    def call(self, method, path, body=None, headers=None):
        """Send one request; return (status, parsed JSON or None)."""
        data = json.dumps(body).encode() if body is not None else None
        request = urllib.request.Request(
            self.live_server_url + path,
            data=data,
            method=method,
            headers={"Content-Type": "application/json", **(headers or {})},
        )
        try:
            with urllib.request.urlopen(request) as response:
                raw = response.read()
                return response.status, json.loads(raw) if raw else None
        except urllib.error.HTTPError as error:
            return error.code, None

    def test_smoke_school_round_trip(self):
        status, _ = self.call("GET", "/api/v1/schools/")
        self.assertEqual(status, 401)

        status, school = self.call(
            "POST",
            "/api/v1/schools/",
            {"name": "Satit", "short_name": "SATIT"},
            self.auth,
        )
        self.assertEqual(status, 201)

        status, schools = self.call("GET", "/api/v1/schools/", headers=self.auth)
        self.assertEqual(status, 200)
        self.assertEqual([s["short_name"] for s in schools], ["SATIT"])

        status, _ = self.call(
            "DELETE", f"/api/v1/schools/{school['id']}/", headers=self.auth
        )
        self.assertEqual(status, 204)
