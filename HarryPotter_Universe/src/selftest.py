"""Run the graph checks and regression suite in a disposable local database."""
import unittest
from unittest.mock import patch
from . import check_results, multilang, server
from tests import test_graph, test_regression

def main():
    check_results.main()
    with server.ephemeral() as driver:
        multilang.load_graph(driver)
        with patch.object(driver, "close"), \
             patch.object(test_graph, "connect", return_value=driver), \
             patch.object(test_regression, "connect", return_value=driver):
            suite = unittest.defaultTestLoader.loadTestsFromNames(["tests.test_graph", "tests.test_regression"])
            if not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful():
                raise SystemExit(1)

if __name__ == "__main__":
    main()
