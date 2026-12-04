FROM python:3.12-slim

WORKDIR /app

# Dependencies first: this layer is cached until requirements.txt changes,
# so editing tests does not reinstall packages.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# ENTRYPOINT = the executable; CMD = default arguments, overridable:
#   docker run tests -m regression
# Old results are removed before the run. Not with --clean-alluredir: it deletes the dir itself,
# and allure-results is a docker-compose mount point, which cannot be deleted - so only its contents.
# "$@" = the CMD arguments (or the ones given to docker run); exec makes pytest PID 1 for signals.
ENTRYPOINT ["sh", "-c", "rm -rf allure-results/* && exec pytest \"$@\"", "--"]
CMD ["-m", "smoke", "--alluredir=allure-results"]
