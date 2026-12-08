"""Sample uncertain inputs and analyze simulation results for DECISION 521."""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

__all__ = [
    "basic_statistics",
    "compute_confidence_interval",
    "compute_cumul_probabilities",
    "create_simresults_charts",
    "detailed_statistics",
    "fit_10_50_90",
]

_BASIC_ROWS = ["mean", "standard deviation", "variance", "median", "mean standard error"]


def fit_10_50_90(x_min, p10, p50, p90, x_max, *, rng=None):
    """Draw one sample from a piecewise-uniform distribution.

    The minimum, 10th percentile, median, 90th percentile, and maximum
    define four intervals with probabilities 10%, 40%, 40%, and 10%.
    Pass a seeded NumPy generator as ``rng`` for reproducible draws.
    """
    if rng is None:
        rng = np.random.default_rng()

    u = rng.random()
    if u < 0.1:
        return rng.uniform(x_min, p10)
    if u < 0.5:
        return rng.uniform(p10, p50)
    if u < 0.9:
        return rng.uniform(p50, p90)
    return rng.uniform(p90, x_max)


def _read_numeric_columns(csv_file_path, columns):
    results = pd.read_csv(csv_file_path)
    selected = results.columns if columns is None else columns

    data = {}
    for name in selected:
        if name not in results.columns:
            print(f"Column '{name}' not found in DataFrame. Skipping.")
            continue
        values = pd.to_numeric(results[name], errors="coerce").dropna()
        if values.empty:
            print(f"Column '{name}' has no valid numeric data. Skipping.")
            continue
        data[name] = values
    return data


def _basic_values(values):
    return [values.mean(), values.std(), values.var(), values.median(), values.sem()]


def basic_statistics(csv_file_path, columns=None):
    """Return the mean, standard deviation, variance, median, and mean standard error.

    Pass a list of column names or omit ``columns`` to use all numeric data.
    """
    data = _read_numeric_columns(csv_file_path, columns)
    if not data:
        print("No valid columns to compute statistics for. Returning empty DataFrame.")
        return pd.DataFrame()

    summary = {name: _basic_values(values) for name, values in data.items()}
    return pd.DataFrame(summary, index=_BASIC_ROWS)


def detailed_statistics(csv_file_path, columns=None):
    """Return basic statistics plus the minimum, 10th through 90th percentiles, and maximum."""
    data = _read_numeric_columns(csv_file_path, columns)
    if not data:
        print("No valid columns to compute statistics for. Returning empty DataFrame.")
        return pd.DataFrame()

    percentages = range(10, 100, 10)
    deciles = [percent / 100 for percent in percentages]
    rows = [*_BASIC_ROWS, "min", *(f"{percent}th_percentile" for percent in percentages), "max"]
    summary = {}
    for name, values in data.items():
        summary[name] = [
            *_basic_values(values),
            values.min(),
            *values.quantile(deciles).tolist(),
            values.max(),
        ]
    return pd.DataFrame(summary, index=rows)


def compute_confidence_interval(csv_file_path, columns=None, confidence_level=0.95):
    """Return Student's t confidence intervals for the mean of each selected column."""
    data = _read_numeric_columns(csv_file_path, columns)
    if not data:
        print("No valid columns to compute confidence intervals for. Returning empty DataFrame.")
        return pd.DataFrame()

    tail_quantile = (1 + confidence_level) / 2
    intervals = {}
    for name, values in data.items():
        mean = values.mean()
        margin = stats.sem(values) * stats.t.ppf(tail_quantile, len(values) - 1)
        intervals[name] = [mean - margin, mean + margin]
    return pd.DataFrame(intervals, index=["lower_bound", "upper_bound"])


def compute_cumul_probabilities(csv_file_path, columns=None, val=0):
    """Return the fraction of observations at or below ``val`` for each selected column."""
    data = _read_numeric_columns(csv_file_path, columns)
    if not data:
        print("No valid columns to compute cumulative probabilities for. Returning empty DataFrame.")
        return pd.DataFrame()

    probabilities = {name: (values <= val).mean() for name, values in data.items()}
    return pd.DataFrame(probabilities, index=[f"P(X <= {val})"])


def create_simresults_charts(csv_file_path, columns=None, overlay=False, chart_type="cumulative"):
    """Show empirical CDFs or frequency histograms for selected CSV columns.

    Use ``chart_type="frequency"`` for histograms and ``overlay=True`` to
    compare all selected columns in a single figure.
    """
    if chart_type not in ("cumulative", "frequency"):
        print(f"Unknown chart_type: {chart_type}. Valid options are 'cumulative' or 'frequency'.")
        return

    data = _read_numeric_columns(csv_file_path, columns)
    if not data:
        print("No valid columns to plot. Exiting.")
        return

    cumulative = chart_type == "cumulative"
    title = "Empirical CDF" if cumulative else "Histogram"
    ylabel = "Cumulative Probability" if cumulative else "Frequency"
    groups = [list(data)] if overlay else [[name] for name in data]

    for names in groups:
        _, axis = plt.subplots()
        for name in names:
            values = data[name]
            label = name if overlay else None
            if cumulative:
                sorted_values = np.sort(values)
                probabilities = np.arange(1, len(values) + 1) / len(values)
                axis.plot(sorted_values, probabilities, drawstyle="steps-post", label=label)
            else:
                axis.hist(values, bins=30, alpha=0.7, label=label)

        if overlay:
            axis.set_title(f"{title} (Overlay) for {', '.join(names)}")
            axis.set_xlabel("Value")
            axis.legend()
            axis.grid(True)
        else:
            axis.set_title(f"{title} for {names[0]}")
            axis.set_xlabel(names[0])
        axis.set_ylabel(ylabel)
        plt.show()
