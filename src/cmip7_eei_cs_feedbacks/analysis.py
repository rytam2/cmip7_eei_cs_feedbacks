import xarray as xr


def area_weighted_mean[T: (xr.DataArray, xr.Dataset)](ds: T) -> T:
    return ds.weighted(ds.areacella).mean(["lat", "lon"])


def annual_mean[T: (xr.DataArray, xr.Dataset)](ds: T) -> T:
    """Average monthly data over calendar years, weighted by month length.

    Years without all 12 months are set to NaN.
    """
    days = ds.time.dt.days_in_month
    mean = (ds * days).groupby("time.year").sum() / days.groupby("time.year").sum()
    return mean.where(ds.groupby("time.year").count() == 12)
