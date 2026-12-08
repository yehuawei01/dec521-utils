# DECISION 521 utilities

`dec521_utils` is built for Duke University students taking
**DECISION 521: Decision Analytics and Modeling**. It provides tools for
sampling uncertain inputs, summarizing simulation results, and creating charts
so students can focus on building models and interpreting results.

The package will continue to evolve as the course develops, and future versions
may add more functions.

The package requires Python 3.9 or later.

## Citation

If you find this package useful outside DECISION 521, please consider citing it.
Include the version you used when possible.

> Wei, Y. (2026). *dec521_utils* [Python package]. [GitHub repository](https://github.com/yehuawei01/dec521-utils).

## Install

In a local terminal, use the Python environment that runs your notebook.

```bash
python -m pip install https://github.com/yehuawei01/dec521-utils/releases/download/v0.2.0/dec521_utils-0.2.0-py3-none-any.whl
```

In Colab or Jupyter, run this in a code cell. Run it again when you start a fresh
Colab runtime.

```python
%pip install https://github.com/yehuawei01/dec521-utils/releases/download/v0.2.0/dec521_utils-0.2.0-py3-none-any.whl
```

After installation, import the functions you need.

```python
from dec521_utils import basic_statistics, create_simresults_charts, fit_10_50_90
```

The retirement planning notebook also needs `VFISX_VFINX_monthly_returns.csv` in
its working directory.

## Build from source

From this directory, run `python -m pip install .` to install from source or
`python -m pip wheel --no-deps --wheel-dir dist .` to build a wheel.
