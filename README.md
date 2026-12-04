# pytest-selenium-demo

Учебный проект, чтобы освежить стек Python, pytest, Selenium WebDriver, requests, Docker и GitLab CI.
> «pytest, Selenium с Page Object, requests и pydantic для API, фикстуры с teardown, параллельный запуск через xdist, Allure, docker-compose с Selenium-контейнером и пайплайн в GitLab CI».

- **UI:** демо-магазин [saucedemo.com](https://www.saucedemo.com).
- **API:** демо-сервис бронирований [restful-booker](https://restful-booker.herokuapp.com/apidoc/index.html).

## Запуск

```bash
python3.13 -m venv .venv && .venv/bin/pip install -r requirements.txt

.venv/bin/pytest                        # всё
.venv/bin/pytest -m smoke               # только smoke
.venv/bin/pytest tests/api -v           # только API
.venv/bin/pytest -n 4                   # параллельно, 4 воркера (pytest-xdist)
HEADLESS=0 .venv/bin/pytest tests/ui    # смотреть браузер
.venv/bin/pytest --alluredir=allure-results && allure serve allure-results   # отчёт (нужен allure CLI)
.venv/bin/ruff check .                  # линтер
```

В Docker (через Colima или Docker Desktop). Тесты и браузер идут в отдельных контейнерах.

```bash
mkdir -p allure-results     # Colima не может сам создать папку для volume на хосте
docker compose up --build --abort-on-container-exit --exit-code-from tests
docker compose run --rm tests -m regression     # полный регресс вместо smoke, CMD переопределяется
docker compose run --rm tests tests/api -n 4    # только API, в 4 потока
docker compose down                             # остановить и удалить контейнеры
# браузер можно смотреть в noVNC: http://localhost:7900 (пароль secret)
```

В GitLab CI пайплайн описан в `.gitlab-ci.yml`: стадии lint → api → ui, отдельная джоба для карантинных тестов.

## Архитектура

```
config/settings.py     настройки из env: одни и те же тесты локально, в Docker и в CI
core/base_client.py    requests.Session + base URL + логирование запроса и ответа в Allure
core/base_page.py      базовая страница: только explicit waits, локаторы вместо WebElement
api/booking_client.py  один метод на эндпоинт, тест не знает про HTTP
models/booking.py      pydantic DTO: разбор ответа = проверка схемы
data/builders.py       Builder: валидные данные по умолчанию, тест меняет только нужное поле
pages/                 Page Objects: локаторы и действия, без assert
tests/conftest.py      фикстуры: клиенты (scope=session), авторизация один раз,
                       данные с teardown через yield, фабрика-фикстура, драйвер на тест,
                       скриншот и page source в Allure при падении
tests/api, tests/ui    тесты в стиле AAA (Arrange → Act → Assert), маркеры smoke/regression
```

### Почему так

- **Фикстура `auth_client` со `scope="session"`:** авторизация выполняется один раз за прогон, а не в каждом тесте.
- **Фикстура `booking` и фабрика `create_booking`:** каждый тест создаёт свои данные и удаляет их после `yield`, даже если упал на assert. Тесты независимы, поэтому их можно гонять параллельно.
- **Драйвер со `scope="function"`:** свежий браузер на каждый тест, между тестами нет общего состояния.
- **`implicitly_wait(0)` и только `WebDriverWait`:** implicit и explicit waits не смешиваются (иначе таймауты складываются), и нет `time.sleep`.
- **Page Object хранит локаторы, а не `WebElement`:** элемент ищется заново перед каждым действием. Это защита от `StaleElementReferenceException`.
- **`add_to_cart` ждёт появления кнопки «Remove»:** вместо паузы ждём новое состояние UI.
- **`xfail(strict=True)`:** известный баг демо-API (500 вместо 400) задокументирован в тесте. Когда баг починят, тест станет XPASS и упадёт: это напоминание убрать пометку.
- **`artifacts: when: always` в CI:** результаты нужны именно тогда, когда тесты упали.
- **Слой зависимостей в Dockerfile идёт перед `COPY . .`:** правка тестов не переустанавливает пакеты.
- **`depends_on` с `service_healthy`:** обычный `depends_on` не ждёт готовности Selenium.
