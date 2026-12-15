"""Minimal HTTPS client with exact-host allowlists and public-IP pinning."""

from __future__ import annotations

import http.client
import ipaddress
import socket
import ssl
from urllib.parse import urlsplit


class NetworkDenied(PermissionError):
    pass


class RestrictedHTTPS:
    def __init__(self, allowed_hosts: frozenset[str] = frozenset(), *, timeout: float = 5, max_response_bytes: int = 1_000_000) -> None:
        self.allowed_hosts = frozenset(host.lower().rstrip(".") for host in allowed_hosts)
        self.timeout = timeout
        self.max_response_bytes = max_response_bytes

    def request(self, method: str, url: str, body: bytes | None = None) -> tuple[int, bytes]:
        parsed = urlsplit(url)
        host = (parsed.hostname or "").lower().rstrip(".")
        if parsed.scheme != "https" or not host or host not in self.allowed_hosts:
            raise NetworkDenied("only HTTPS requests to explicitly allowed hosts are permitted")
        if parsed.username or parsed.password or parsed.fragment:
            raise NetworkDenied("credentials and URL fragments are not allowed")
        if method not in {"GET", "POST", "PUT", "DELETE"}:
            raise NetworkDenied("HTTP method is not permitted")
        if body is not None and (not isinstance(body, bytes) or len(body) > 64_000):
            raise NetworkDenied("request body exceeds limit")
        port = parsed.port or 443
        try:
            addresses = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
        except OSError as exc:
            raise NetworkDenied("host resolution failed") from exc
        ips = list(dict.fromkeys(item[4][0] for item in addresses))
        if not ips or any(not ipaddress.ip_address(ip).is_global for ip in ips):
            raise NetworkDenied("host resolves to a non-public address")

        # Connect to the validated address directly to prevent a second DNS
        # lookup from redirecting the connection to a private address.
        raw = socket.create_connection((ips[0], port), timeout=self.timeout)
        tls = ssl.create_default_context().wrap_socket(raw, server_hostname=host)
        connection = http.client.HTTPSConnection(host, port, timeout=self.timeout, context=ssl.create_default_context())
        connection.sock = tls
        path = parsed.path or "/"
        if parsed.query:
            path += "?" + parsed.query
        try:
            connection.putrequest(method, path)
            connection.putheader("Host", host)
            connection.putheader("Connection", "close")
            if body is not None:
                connection.putheader("Content-Length", str(len(body)))
                connection.putheader("Content-Type", "application/json")
            connection.endheaders(body)
            response = connection.getresponse()
            data = response.read(self.max_response_bytes + 1)
            if len(data) > self.max_response_bytes:
                raise NetworkDenied("response exceeds configured limit")
            # Redirects are returned as responses and are never followed.
            return response.status, data
        finally:
            connection.close()
