"""
model_uncertainty.py

This module provides functions for generating samples from correlated distributions
and piecewise-uniform distributions, useful for modeling uncertainty in simulation models.
"""

import numpy as np
from scipy.stats import norm, logistic



def fit_10_50_90(x_min, p10, p50, p90, x_max, *, rng=None):
    """
    Sample from a piecewise-uniform distribution defined by
    min, 10th, 50th, 90th percentiles, and max.

    The distribution is uniform within each percentile range:
    - 0-10%: [x_min, p10)
    - 10-50%: [p10, p50)
    - 50-90%: [p50, p90)
    - 90-100%: [p90, x_max)

    Parameters
    ----------
    x_min : float
        Minimum value
    p10 : float
        10th percentile value
    p50 : float
        50th percentile (median) value
    p90 : float
        90th percentile value
    x_max : float
        Maximum value
    rng : numpy.random.Generator, optional
        Generator to use for sampling. If omitted, create a new default generator.

    Returns
    -------
    float
        A random sample from the piecewise-uniform distribution
    """
    if rng is None:
        rng = np.random.default_rng()
    u = rng.random()

    if u < 0.1:
        return rng.uniform(x_min, p10)
    elif u < 0.5:
        return rng.uniform(p10, p50)
    elif u < 0.9:
        return rng.uniform(p50, p90)
    else:
        return rng.uniform(p90, x_max)

def sample_correlated_normal(mu1, sigma1, mu2, sigma2, rho, n=1, *, rng=None):
    """
    Generate n samples from two correlated normal distributions.

    Parameters
    ----------
    n : int
        Number of samples
    mu1, sigma1 : float
        Mean and standard deviation of normal 1
    mu2, sigma2 : float
        Mean and standard deviation of normal 2
    rho : float
        Desired Pearson correlation (-1 < rho < 1)
    rng : numpy.random.Generator, optional
        Generator to use for sampling. If omitted, create a new default generator.

    Returns
    -------
    x1, x2 : numpy arrays
        Correlated normal samples
    """
    cov = [[sigma1**2, rho * sigma1 * sigma2],
           [rho * sigma1 * sigma2, sigma2**2]]

    if rng is None:
        rng = np.random.default_rng()
    samples = rng.multivariate_normal(
        mean=[mu1, mu2],
        cov=cov,
        size=n
    )

    return samples[:, 0], samples[:, 1]

def sample_correlated_logistics(loc1, scale1, loc2, scale2, rho, n=1, *, rng=None):
    """
    Generate n samples from two correlated logistic distributions
    using a Gaussian copula.

    Parameters
    ----------
    n : int
        Number of samples
    loc1, scale1 : float
        Mean and scale of logistic distribution 1
    loc2, scale2 : float
        Mean and scale of logistic distribution 2
    rho : float
        Desired correlation coefficient (-1 < rho < 1)
    rng : numpy.random.Generator, optional
        Generator to use for sampling. If omitted, create a new default generator.

    Returns
    -------
    x1, x2 : numpy arrays
        Correlated logistic samples
    """
    # Correlation matrix
    cov = [[1, rho],
           [rho, 1]]

    # Step 1: correlated standard normals
    if rng is None:
        rng = np.random.default_rng()
    z = rng.multivariate_normal(mean=[0, 0], cov=cov, size=n)

    # Step 2: map to uniforms
    u = norm.cdf(z)

    # Step 3: map to logistic marginals
    x1 = logistic.ppf(u[:, 0], loc=loc1, scale=scale1)
    x2 = logistic.ppf(u[:, 1], loc=loc2, scale=scale2)

    return x1, x2
