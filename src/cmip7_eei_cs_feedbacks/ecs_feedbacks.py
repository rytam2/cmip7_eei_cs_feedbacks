"""ECS and feedbacks from abrupt-4xCO2, following Zehrung et al. (2025).

Paper: https://doi.org/10.5194/gmd-18-9433-2025
Code: https://doi.org/10.5281/zenodo.15485520
"""

import cftime
import xarray as xr

from cmip7_eei_cs_feedbacks.analysis import annual_mean, area_weighted_mean


def calculate_anomalies(abrupt, picontrol, n_years=150):
    """Return annual global-mean anomalies from the 21-year rolling mean of piControl.

    Takes monthly data of one member per experiment, as returned by load_model. The years are
    aligned using the branch time of abrupt-4xCO2.
    """
    # piControl year that corresponds to the first year of abrupt-4xCO2
    branch_year = cftime.num2date(
        abrupt.branch_time_in_parent.item(),
        abrupt.parent_time_units.item(),
        calendar=picontrol.time.dt.calendar,
    ).year

    if "lat" in abrupt.dims:
        abrupt = area_weighted_mean(abrupt)
    if "lat" in picontrol.dims:
        picontrol = area_weighted_mean(picontrol)
    # Members loaded together are padded with NaN if they cover different years
    abrupt = annual_mean(abrupt).dropna("year", how="all")
    picontrol = annual_mean(picontrol)

    # The window shrinks at the ends of piControl, following Zehrung 2025
    baseline = picontrol.rolling(year=21, center=True, min_periods=1).mean()
    abrupt = abrupt.assign_coords(year=abrupt.year - abrupt.year[0].item() + 1)
    baseline = baseline.assign_coords(year=baseline.year - branch_year + 1)

    # Only years present in both experiments remain after subtracting
    anomalies = (abrupt - baseline).sel(year=slice(1, n_years))
    if anomalies.sizes["year"] < n_years:
        raise ValueError(
            f"Only {anomalies.sizes['year']} of {n_years} years are available in both experiments"
        )
    return anomalies


def _regress(y, x):
    """Return slope and intercept of the OLS regression of y on x over years."""
    slope = xr.cov(x, y, dim="year", ddof=1) / x.var("year", ddof=1)
    return slope, y.mean("year") - slope * x.mean("year")


def calculate_ecs(anomalies):
    """Return ECS (K), net feedback (W/m2/K) and 2xCO2 forcing (W/m2).

    Only valid for anomalies from abrupt-4xCO2, since the regression assumes constant
    forcing and the result is halved to go from 4xCO2 to 2xCO2.
    """
    net = anomalies.rsdt - anomalies.rsut - anomalies.rlut
    feedback, forcing_4x = _regress(net, anomalies.tas)
    return xr.Dataset(
        {
            "ecs": -forcing_4x / feedback / 2,
            "feedback": feedback,
            "forcing_2x": forcing_4x / 2,
        }
    )
