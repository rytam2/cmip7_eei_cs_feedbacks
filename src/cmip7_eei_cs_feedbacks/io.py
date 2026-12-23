import warnings
from pathlib import Path

import numpy as np
import xarray as xr

from cmip7_eei_cs_feedbacks.constants import EARTH_RADIUS

CMIP7_DIR = Path("/glade/campaign/cgd/cas/CMIP7")
# Cell areas only depend on the grid, so these are used for all experiments and members
AREACELLA_DIR = CMIP7_DIR / "historical/fx/areacella_ti-u-hxy-u"
PROJECT_DATA_PATH = Path("/glade/work/dstiller/cmip7_eei_cs_feedbacks_data")

# Grid to use for models that provide more than one
GRIDS = {"IPSL-CM7A": "g245"}  # regular lat-lon, g243 is unstructured


def cmip6_to_cmip7(name):
    """Return the CMIP7 branded name of a CMIP6 monthly atmosphere variable."""
    return {
        "tas": "tas_tavg-h2m-hxy-u",
        # TOA fluxes
        "rsdt": "rsdt_tavg-u-hxy-u",
        "rsut": "rsut_tavg-u-hxy-u",
        "rlut": "rlut_tavg-u-hxy-u",
        "rsutcs": "rsutcs_tavg-u-hxy-u",
        "rlutcs": "rlutcs_tavg-u-hxy-u",
        # ISCCP simulator
        "albisccp": "albisccp_tavg-u-hxy-cl",
        "clisccp": "clisccp_tavg-p7c-hxy-air",
        "cltisccp": "cltisccp_tavg-u-hxy-u",
        "pctisccp": "pctisccp_tavg-u-hxy-cl",
    }[name]


def load_cmip7_data(model, variables, experiment):
    """Lazily load variables (CMIP6 names) of one model, with an ens dimension.

    Members or times missing for some variables are filled with NaN. For abrupt
    experiments, the branch time of each member is kept as coordinates along ens.
    Cell areas (m2) are added as areacella coordinate, computed from lat_bnds if there is
    no readable areacella file.
    """
    data = []
    for variable in variables:
        branded_name = cmip6_to_cmip7(variable)
        root_name = branded_name.split("_")[0]  # variable name inside the files
        model_dir = CMIP7_DIR / experiment / "Amon" / branded_name / model
        members = {}

        for member_dir in sorted(model_dir.iterdir()):
            files = sorted(member_dir.glob(f"{GRIDS.get(model, '*')}/*.nc"))
            if not files:
                warnings.warn(f"Skipping member without readable files: {member_dir}")
                continue
            members[member_dir.name] = xr.open_mfdataset(
                files,
                combine="nested",
                concat_dim="time",
                data_vars="minimal",
                coords="minimal",
                compat="override",
                chunks="auto",  # on-disk chunks are only about 4 MB
                # Long runs exceed the datetime64 range, so use cftime for all
                decode_times=xr.coders.CFDatetimeCoder(use_cftime=True),
            )

        da = xr.concat(
            [ds[root_name].reset_coords(drop=True) for ds in members.values()],
            dim="ens",
            join="outer",
        )

        if model == "ICON-XPP-1-1" and variable == "rlut":
            da = abs(da)  # wrong sign in files; abs stays correct if they are fixed

        da["ens"] = list(members)
        if experiment.startswith("abrupt"):
            for attr in ["branch_time_in_parent", "parent_time_units"]:
                da[attr] = "ens", [ds.attrs.get(attr) for ds in members.values()]
        da.attrs["branded_variable"] = branded_name
        data.append(da.rename(variable))
    ds = xr.merge(data, join="outer", compat="no_conflicts")

    area_files = sorted((AREACELLA_DIR / model).glob(f"*/{GRIDS.get(model, '*')}/*.nc"))
    if area_files:
        area = xr.open_dataset(area_files[0]).areacella.astype(float)
        area = area.reindex_like(ds, method="nearest", tolerance=1e-3)
    else:
        # Not cos(lat) since some grids are unevenly spaced in latitude
        lat_bnds = next(iter(members.values())).lat_bnds.load()
        sin_lat = np.sin(np.radians(lat_bnds.astype(float)))
        dlon = xr.full_like(ds.lon, 2 * np.pi / ds.lon.size, dtype=float)
        area = EARTH_RADIUS**2 * abs(sin_lat[:, 1] - sin_lat[:, 0]) * dlon
    return ds.assign_coords(areacella=area.reset_coords(drop=True))


def load_cmip7_data_multiple(models, variables, experiment):
    """Load variables for multiple models as a dict of Datasets."""
    return {model: load_cmip7_data(model, variables, experiment) for model in models}
