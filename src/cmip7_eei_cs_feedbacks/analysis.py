import xarray as xr


def area_weighted_mean[T: (xr.DataArray, xr.Dataset)](ds: T) -> T:
    return ds.weighted(ds.areacella).mean(["lat", "lon"])


def annual_mean[T: (xr.DataArray, xr.Dataset)](ds: T) -> T:
    """Average monthly data over calendar years, weighted by month length."""
    days = ds.time.dt.days_in_month
    total = (ds * days).groupby("time.year").sum()
    # Count only days with data so that missing months do not bias the mean
    return total / (ds.notnull() * days).groupby("time.year").sum()
