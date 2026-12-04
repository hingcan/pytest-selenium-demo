"""Settings come from environment variables, so the same tests run locally, in Docker and in CI."""
import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    ui_base_url: str = os.getenv("UI_BASE_URL", "https://www.saucedemo.com")
    api_base_url: str = os.getenv("API_BASE_URL", "https://restful-booker.herokuapp.com")
    # Public demo credentials of the test services. Real secrets go to CI/CD variables, never to git.
    ui_password: str = os.getenv("UI_PASSWORD", "secret_sauce")
    api_user: str = os.getenv("API_USER", "admin")
    api_password: str = os.getenv("API_PASSWORD", "password123")
    # Empty = local Chrome; set to http://selenium:4444/wd/hub to use a Selenium container / Grid
    selenium_url: str = os.getenv("SELENIUM_URL", "")
    headless: bool = os.getenv("HEADLESS", "1") == "1"
    timeout: int = int(os.getenv("TIMEOUT", "10"))


settings = Settings()
