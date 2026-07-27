import os
import unittest
from unittest import mock

from apps.console.app import _normalize_requests_proxy as normalize_console_proxy
import email_register


class ProxyNormalizationTests(unittest.TestCase):
    def test_console_normalizes_socks5(self) -> None:
        self.assertEqual(
            normalize_console_proxy("socks5://127.0.0.1:1080"),
            "socks5h://127.0.0.1:1080",
        )

    def test_console_normalizes_case_insensitive_scheme(self) -> None:
        self.assertEqual(
            normalize_console_proxy("SOCKS5://127.0.0.1:1080"),
            "socks5h://127.0.0.1:1080",
        )

    def test_console_normalizes_socks4(self) -> None:
        self.assertEqual(
            normalize_console_proxy("Socks4://127.0.0.1:1080"),
            "socks4a://127.0.0.1:1080",
        )

    def test_console_leaves_http_unchanged(self) -> None:
        self.assertEqual(
            normalize_console_proxy("http://127.0.0.1:8080"),
            "http://127.0.0.1:8080",
        )

    def test_email_register_normalizes_socks5(self) -> None:
        self.assertEqual(
            email_register._normalize_requests_proxy("SOCKS5://127.0.0.1:1080"),
            "socks5h://127.0.0.1:1080",
        )

    def test_email_register_create_session_uses_normalized_proxy_for_requests(self) -> None:
        fake_session = mock.Mock()
        with mock.patch.object(email_register, "curl_requests", None), \
             mock.patch.object(email_register.requests, "Session", return_value=fake_session), \
             mock.patch.dict(os.environ, {}, clear=False), \
             mock.patch.object(email_register, "PROXY", "SOCKS5://127.0.0.1:1080"):
            session, use_cffi = email_register._create_session()

        self.assertIs(session, fake_session)
        self.assertFalse(use_cffi)
        self.assertEqual(
            fake_session.proxies,
            {"http": "socks5h://127.0.0.1:1080", "https": "socks5h://127.0.0.1:1080"},
        )

    def test_email_register_create_session_uses_normalized_proxy_for_curl_cffi(self) -> None:
        fake_session = mock.Mock()
        fake_curl_requests = mock.Mock()
        fake_curl_requests.Session.return_value = fake_session
        with mock.patch.object(email_register, "curl_requests", fake_curl_requests), \
             mock.patch.object(email_register, "PROXY", "Socks4://127.0.0.1:1080"):
            session, use_cffi = email_register._create_session()

        self.assertIs(session, fake_session)
        self.assertTrue(use_cffi)
        self.assertEqual(
            fake_session.proxies,
            {"http": "socks4a://127.0.0.1:1080", "https": "socks4a://127.0.0.1:1080"},
        )


if __name__ == "__main__":
    unittest.main()
