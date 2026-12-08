# DECISION 521 utilities

`dec521_utils` provides probability distributions for simulation, plus summary
statistics, confidence intervals, and charts for simulation results saved to CSV.
It requires Python 3.9 or later.

## Install

In a local terminal, use the Python environment that runs your notebook.

```bash
python -m pip install https://github.com/yehuawei01/dec521-utils/releases/download/v0.1.0/dec521_utils-0.1.0-py3-none-any.whl
```

In Colab or Jupyter, run this in a code cell. Repeat the install when you start
a fresh Colab runtime.

```python
%pip install https://github.com/yehuawei01/dec521-utils/releases/download/v0.1.0/dec521_utils-0.1.0-py3-none-any.whl
```

After installation, import the functions you need.

```python
from dec521_utils import basic_statistics, create_simresults_charts, fit_10_50_90
```

The retirement planning notebook also needs `VFISX_VFINX_monthly_returns.csv` in
its working directory.

## Build from source

From this directory, run `python -m pip wheel --no-deps --wheel-dir dist .`.
Install a downloaded or locally built wheel with
`python -m pip install ./dec521_utils-0.1.0-py3-none-any.whl` from the folder
containing the wheel.
