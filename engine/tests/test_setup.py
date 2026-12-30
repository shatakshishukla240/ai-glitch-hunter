import numpy
import pandas
import sklearn

import glitch_hunter


def test_package_is_installed():
    assert glitch_hunter.__version__ == "0.1.0"