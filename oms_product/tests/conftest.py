import os
import subprocess
import time
import pytest
import logging
from oms_product.logger import logger
from pytest_html import extras


@pytest.fixture(scope="session", autouse=True)
def start_server():
    server_path = os.path.join(os.path.dirname(__file__), "../..", "run_server.py")
    server_path = os.path.abspath(server_path)

    process = subprocess.Popen(["python", server_path])
    time.sleep(4)  # Wait for the server to start

    yield

    process.terminate()
    process.wait()
# Create base log directory
LOG_DIR = "reports"
os.makedirs(LOG_DIR, exist_ok=True)

# Track how many times each test name has been used
test_log_counter = {}

@pytest.fixture(autouse=True)
def per_test_logger(request):
    test_name = request.node.name

    # Increment counter for this test name
    count = test_log_counter.get(test_name, 0) + 1
    test_log_counter[test_name] = count

    # Create unique filename
    log_file = os.path.join(LOG_DIR, f"{test_name}_{count}.log")

    # Reset logging
    logger = logging.getLogger()
    logger.handlers.clear()
    logger.propagate = False

    handler = logging.FileHandler(log_file, mode='w')
    formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.setLevel(logging.DEBUG)

    # Store log path for HTML report
    request.node._log_file_path = log_file

    yield

    for handler in logger.handlers:
        handler.flush()
        handler.close()
    logger.handlers.clear()

def pytest_runtest_makereport(item, call):
    report = pytest.TestReport.from_item_and_call(item, call)
    log_path = getattr(item, "_log_file_path", None)
    if log_path:
        if not hasattr(report, "extra"):
            report.extra = []
        report.extra.append(extras.url(log_path, name="Log File"))
    return report

def pytest_html_results_table_header(cells):
    cells.append("Log")

def pytest_html_results_table_row(report, cells):
    extra = getattr(report, "extra", [])
    log_link = "No log"
    for item in extra:
        if isinstance(item, dict) and item.get("name") == "Log File":
            log_link = item.get("content", "No log")
            break
    cells.append(log_link)

@pytest.hookimpl(trylast=True)
def pytest_runtest_teardown(item, nextitem):
    # Flush logs after each test
    for handler in logger.handlers:
        handler.flush()


def pytest_runtest_logreport(report):
    if report.when == "call":
        if report.passed:
            logger.result("TEST PASSED")
        elif report.failed:
            logger.result("TEST FAILED")
        elif report.skipped:
            logger.result("TEST SKIPPED")