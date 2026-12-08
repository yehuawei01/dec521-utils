"""Summarize and chart simulation results saved to CSV."""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

def create_simresults_charts(csv_file_path, columns=None, overlay=False, chart_type="cumulative"):
    """
    Reads a CSV file containing simulation results and generates either
    an empirical cumulative distribution function (CDF) chart or a frequency
    (histogram) chart for each specified column in the dataset.

    Parameters
    ----------
    csv_file_path : str
        Path to the CSV file containing the simulation outputs.
        Each column is assumed to be numeric or convertible to numeric.

    columns : list of str, optional
        The list of columns (variable names) in the CSV that you want to plot.
        If None, all columns in the CSV are used.

    overlay : bool, optional
        If True, all specified columns are plotted on a single chart.
        If False, each specified column is plotted on its own chart.
        Default is False.

    chart_type : str, optional
        The type of chart to plot for the data.
        Options are:
          - "cumulative": plots an empirical CDF
          - "frequency": plots a histogram
        Default is "cumulative".

    Returns
    -------
    None
        Displays the charts as specified by the arguments.
    """
    # Load results from the CSV file
    df = pd.read_csv(csv_file_path)

    # If user did not specify which columns to plot, use all columns
    if columns is None:
        columns = df.columns.tolist()

    # Convert selected columns to numeric if possible (e.g., if CSV includes extra text)
    # Non-numeric columns that cannot be converted will produce NaNs and get dropped later.
    df[columns] = df[columns].apply(pd.to_numeric, errors="coerce")

    # Filter out columns that are entirely NaN or do not exist
    valid_columns = []
    for col in columns:
        if col not in df.columns:
            print(f"Column '{col}' not found in DataFrame. Skipping.")
            continue
        # Drop NaN from the column
        col_data = df[col].dropna()
        if col_data.empty:
            print(f"Column '{col}' has no valid data (all NaN or empty). Skipping.")
        else:
            valid_columns.append(col)

    if not valid_columns:
        print("No valid columns to plot. Exiting.")
        return

    # Depending on chart_type, define the plotting function
    def plot_cdf(col_data, label=None):
        """Plot empirical CDF of col_data on the current figure."""
        sorted_data = np.sort(col_data)
        n = len(sorted_data)
        yvals = np.arange(1, n + 1) / float(n)

        # --- add one point before the min and one after the max -----------------
        # span = sorted_data[-1] - sorted_data[0]
        # left  = sorted_data[0] - 0.05 * span         # 5 % left margin
        # right = sorted_data[-1] + 0.05 * span        # 5 % right margin
        # x_plot = np.concatenate(([left],  sorted_data,  [right]))
        # y_plot = np.concatenate(([0.0],    yvals,   [1.0]))
        x_plot = sorted_data
        y_plot = yvals

        #plt.plot(sorted_data, yvals, drawstyle='steps-post', label=label)
        plt.plot(x_plot, y_plot, drawstyle='steps-post', label=label)


    # def plot_cdf(col_data, label=None, show_bounds=True, **line_kw):
    #     # ----- 1. prepare ECDF points -----
    #     data = np.asarray(col_data)
    #     data = data[~np.isnan(data)]          # drop NaNs if any
    #     x = np.sort(data)
    #     y = np.arange(1, len(x) + 1) / len(x)

    #     # --- add one point before the min and one after the max -----------------
    #     span = data[-1] - data[0]
    #     left  = data[0] - 0.05 * span         # 5 % left margin
    #     right = data[-1] + 0.05 * span        # 5 % right margin
    #     x_plot = np.concatenate(([left],  data,  [right]))
    #     y_plot = np.concatenate(([0.0],    y,   [1.0]))

    #     # --- draw the step ECDF --------------------------------------------------
    #     plt.step(x_plot, y_plot, where="post", label=label)

    def plot_histogram(col_data, label=None):
        """Plot histogram of col_data on the current figure."""
        plt.hist(col_data, bins=30, alpha=0.7, label=label)

    # Now handle the overlay logic
    if overlay:
        # Overlay all valid columns on a single chart
        plt.figure()

        if chart_type == "cumulative":
            plt.title(f"Empirical CDF (Overlay) for {', '.join(valid_columns)}")
            plt.xlabel("Value")
            plt.ylabel("Cumulative Probability")
            for col in valid_columns:
                col_data = df[col].dropna()
                plot_cdf(col_data, label=col)

        elif chart_type == "frequency":
            plt.title(f"Histogram (Overlay) for {', '.join(valid_columns)}")
            plt.xlabel("Value")
            plt.ylabel("Frequency")
            for col in valid_columns:
                col_data = df[col].dropna()
                plot_histogram(col_data, label=col)
        else:
            print(f"Unknown chart_type: {chart_type}. Valid options are 'cumulative' or 'frequency'.")
            return

        plt.legend()
        plt.grid(True)
        plt.show()

    else:
        # Plot each valid column on its own separate chart
        for col in valid_columns:
            col_data = df[col].dropna()

            plt.figure()
            if chart_type == "cumulative":
                plt.title(f"Empirical CDF for {col}")
                plt.xlabel(col)
                plt.ylabel("Cumulative Probability")
                plot_cdf(col_data)
            elif chart_type == "frequency":
                plt.title(f"Histogram for {col}")
                plt.xlabel(col)
                plt.ylabel("Frequency")
                plot_histogram(col_data)
            else:
                print(f"Unknown chart_type: {chart_type}. Valid options are 'cumulative' or 'frequency'.")
                return

            plt.show()



def basic_statistics(csv_file_path, columns=None):
    """
    Reads a CSV file containing simulation results and returns a
    table of basic summary statistics for specified columns:
      - mean, standard deviation, variance, median, mean std error

    Parameters
    ----------
    csv_file_path : str
        Path to the CSV file containing the simulation outputs.

    columns : list of str, optional
        The list of columns (variable names) in the CSV that you want to analyze.
        If None, all columns in the CSV will be attempted (non-numeric ignored).

    Returns
    -------
    df_stats : pd.DataFrame
        A DataFrame of shape (5, N) where N is the number of valid columns.
        Rows = [mean, std, var, median, sem]
        Columns = the chosen columns' names
    """
    df = pd.read_csv(csv_file_path)

    # If user did not specify which columns to analyze, use all columns
    if columns is None:
        columns = df.columns.tolist()

    # Convert selected columns to numeric if possible
    df[columns] = df[columns].apply(pd.to_numeric, errors="coerce")

    # Filter out columns that are entirely NaN or do not exist
    valid_columns = []
    for col in columns:
        if col not in df.columns:
            print(f"Column '{col}' not found in DataFrame. Skipping.")
            continue
        # Check if there's at least some valid data
        col_data = df[col].dropna()
        if col_data.empty:
            print(f"Column '{col}' has no valid numeric data. Skipping.")
        else:
            valid_columns.append(col)

    if not valid_columns:
        print("No valid columns to compute statistics for. Returning empty DataFrame.")
        return pd.DataFrame()

    # Prepare dictionary to store results
    stats_dict = {}
    for col in valid_columns:
        col_data = df[col].dropna()
        col_mean = col_data.mean()
        col_std = col_data.std()
        col_var = col_data.var()
        col_median = col_data.median()
        col_sem = col_data.sem()  # std error of the mean

        stats_dict[col] = [
            col_mean,    # mean
            col_std,     # std
            col_var,     # variance
            col_median,  # median
            col_sem      # sem
        ]

    # Create a DataFrame with rows as the statistics, columns as variables
    row_labels = ["mean", "standard deviation", "variance", "median", "mean standard error"]
    df_stats = pd.DataFrame(stats_dict, index=row_labels)
    return df_stats

def detailed_statistics(csv_file_path, columns=None):
    """
    Reads a CSV file containing simulation results and returns a
    table of more extensive summary statistics for specified columns:
      - mean, standard deviation, variance, median, SEM
      - min, max
      - 10th, 20th, 30th, ..., 90th percentiles

    Parameters
    ----------
    csv_file_path : str
        Path to the CSV file containing the simulation outputs.

    columns : list of str, optional
        The list of columns (variable names) in the CSV that you want to analyze.
        If None, all columns in the CSV will be attempted (non-numeric ignored).

    Returns
    -------
    df_stats : pd.DataFrame
        A DataFrame whose rows represent the statistics described above
        and columns represent the chosen columns.
    """
    df = pd.read_csv(csv_file_path)

    # If user did not specify which columns to analyze, use all columns
    if columns is None:
        columns = df.columns.tolist()

    # Convert selected columns to numeric if possible
    df[columns] = df[columns].apply(pd.to_numeric, errors="coerce")

    # Filter out columns that are entirely NaN or do not exist
    valid_columns = []
    for col in columns:
        if col not in df.columns:
            print(f"Column '{col}' not found in DataFrame. Skipping.")
            continue
        # Check if there's at least some valid data
        col_data = df[col].dropna()
        if col_data.empty:
            print(f"Column '{col}' has no valid numeric data. Skipping.")
        else:
            valid_columns.append(col)

    if not valid_columns:
        print("No valid columns to compute statistics for. Returning empty DataFrame.")
        return pd.DataFrame()

    # Define the percentiles we want: 10%, 20%, ..., 90%
    percentile_values = [p / 100.0 for p in range(10, 100, 10)]  # 0.1, 0.2, ..., 0.9

    stats_dict = {}
    for col in valid_columns:
        col_data = df[col].dropna()

        col_mean = col_data.mean()
        col_std = col_data.std()
        col_var = col_data.var()
        col_median = col_data.median()
        col_sem = col_data.sem()
        col_min = col_data.min()
        col_max = col_data.max()

        # Compute requested percentiles
        col_percentiles = col_data.quantile(percentile_values)

        # We'll build a list of statistics, then place them in stats_dict[col]
        # in the desired order:
        # mean, std, var, median, sem, min, (10-90th), max
        stats_for_col = [
            col_mean,
            col_std,
            col_var,
            col_median,
            col_sem,
            col_min
        ]
        # Add the deciles in order
        # col_percentiles is a Series indexed by the quantile (0.1, 0.2, etc.)
        for p in percentile_values:
            stats_for_col.append(col_percentiles[p])

        # Finally the max
        stats_for_col.append(col_max)

        stats_dict[col] = stats_for_col

    # Construct row labels in the same order used above
    row_labels = [
        "mean",
        "standard deviation",
        "variance",
        "median",
        "mean standard error",
        "min"
    ]
    # Add the deciles (in 10% increments)
    row_labels += [f"{int(p*100)}th_percentile" for p in percentile_values]
    # Then max
    row_labels += ["max"]

    df_stats = pd.DataFrame(stats_dict, index=row_labels)
    return df_stats

def compute_confidence_interval(csv_file_path, columns=None, confidence_level=0.95):
    """
    Reads a CSV file containing simulation results and computes
    the confidence interval for the mean of specified columns.

    Parameters
    ----------
    csv_file_path : str
        Path to the CSV file containing the simulation outputs.

    columns : list of str, optional
        The list of columns (variable names) in the CSV that you want to analyze.
        If None, all columns in the CSV will be attempted (non-numeric ignored).

    confidence_level : float, optional
        The desired confidence level for the interval (e.g., 0.95 for 95%).
        Default is 0.95.

    Returns
    -------
    df_ci : pd.DataFrame
        A DataFrame with columns as variable names and two rows:
        'lower_bound' and 'upper_bound' representing the confidence interval.
    """
    from scipy import stats

    df = pd.read_csv(csv_file_path)

    # If user did not specify which columns to analyze, use all columns
    if columns is None:
        columns = df.columns.tolist()

    # Convert selected columns to numeric if possible
    df[columns] = df[columns].apply(pd.to_numeric, errors="coerce")

    # Filter out columns that are entirely NaN or do not exist
    valid_columns = []
    for col in columns:
        if col not in df.columns:
            print(f"Column '{col}' not found in DataFrame. Skipping.")
            continue
        # Check if there's at least some valid data
        col_data = df[col].dropna()
        if col_data.empty:
            print(f"Column '{col}' has no valid numeric data. Skipping.")
        else:
            valid_columns.append(col)

    if not valid_columns:
        print("No valid columns to compute confidence intervals for. Returning empty DataFrame.")
        return pd.DataFrame()

    alpha = 1.0 - confidence_level
    ci_dict = {}
    for col in valid_columns:
        col_data = df[col].dropna()
        n = len(col_data)
        mean = col_data.mean()
        sem = stats.sem(col_data)
        h = sem * stats.t.ppf((1 + confidence_level) / 2., n - 1)  # margin of error

        ci_dict[col] = [mean - h, mean + h]

    df_ci = pd.DataFrame(ci_dict, index=["lower_bound", "upper_bound"])
    return df_ci

def compute_cumul_probabilities(csv_file_path, columns=None, val=0):
    """
    Reads a CSV file containing simulation results and computes
    the cumulative probability P(X <= val) for specified columns.

    Parameters
    ----------
    csv_file_path : str
        Path to the CSV file containing the simulation outputs.

    columns : list of str, optional
        The list of columns (variable names) in the CSV that you want to analyze.
        If None, all columns in the CSV will be attempted (non-numeric ignored).

    val : float, optional
        The value at which to compute the cumulative probability P(X <= val).
        Default is 0.

    Returns
    -------
    df_probs : pd.DataFrame
        A DataFrame with one row containing the cumulative probabilities
        for each valid column.
    """
    df = pd.read_csv(csv_file_path)

    # If user did not specify which columns to analyze, use all columns
    if columns is None:
        columns = df.columns.tolist()

    # Convert selected columns to numeric if possible
    df[columns] = df[columns].apply(pd.to_numeric, errors="coerce")

    # Filter out columns that are entirely NaN or do not exist
    valid_columns = []
    for col in columns:
        if col not in df.columns:
            print(f"Column '{col}' not found in DataFrame. Skipping.")
            continue
        # Check if there's at least some valid data
        col_data = df[col].dropna()
        if col_data.empty:
            print(f"Column '{col}' has no valid numeric data. Skipping.")
        else:
            valid_columns.append(col)

    if not valid_columns:
        print("No valid columns to compute cumulative probabilities for. Returning empty DataFrame.")
        return pd.DataFrame()

    # Compute cumulative probabilities
    probs_dict = {}
    for col in valid_columns:
        col_data = df[col].dropna()
        prob = (col_data <= val).mean()
        probs_dict[col] = prob

    # Create DataFrame with the probabilities
    df_probs = pd.DataFrame(probs_dict, index=[f"P(X <= {val})"])
    return df_probs
