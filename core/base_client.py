"""Base HTTP client: one requests.Session, base URL, request/response logging into Allure.

Tests never call requests directly. If the API changes, only the client is edited.
"""
import json

import allure
import requests


class BaseClient:
    def __init__(self, base_url: str, timeout: int = 10):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"Accept": "application/json", "Content-Type": "application/json"})

    def request(self, method: str, path: str, **kwargs) -> requests.Response:
        url = f"{self.base_url}{path}"
        kwargs.setdefault("timeout", self.timeout)
        with allure.step(f"{method} {path}"):
            response = self.session.request(method, url, **kwargs)
            self._attach(response)
        return response

    @staticmethod
    def _attach(response: requests.Response) -> None:
        body = response.request.body
        if isinstance(body, bytes):
            body = body.decode(errors="replace")
        allure.attach(
            f"{response.request.method} {response.request.url}\n\n{body or ''}",
            name="request",
            attachment_type=allure.attachment_type.TEXT,
        )
        try:
            text = json.dumps(response.json(), indent=2, ensure_ascii=False)
        except ValueError:
            text = response.text
        allure.attach(f"{response.status_code}\n\n{text}", name="response", attachment_type=allure.attachment_type.TEXT)
