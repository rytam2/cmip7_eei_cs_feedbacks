# cmip7_eei_cs_feedbacks
CMIP7 Hackathon working group on Earth’s energy imbalance (including aerosol forcings), climate sensitivity, and feedbacks. 

## Recommended environment setup

[Pixi](https://pixi.prefix.dev/latest/) is the recommended environment manager, as it is faster and more user-friendly than conda. Follow the instructions on the Pixi website to install `pixi` and the environment.

We use `ruff` to format the code.

Shared path to store intermediate results: `/glade/work/dstiller/cmip7_eei_cs_feedbacks_data`

## Header for new notebooks

The following lines are probably useful in any notebook:
```
# Automatically reload changed .py files
%load_ext autoreload
%autoreload complete

import matplotlib.pyplot as plt
import xarray as xr

from cmip7_eei_cs_feedbacks.analysis import area_weighted_mean, annual_mean
from cmip7_eei_cs_feedbacks.io import PROJECT_DATA_PATH, load_cmip7_data
from cmip7_eei_cs_feedbacks.plotting import set_plotting_theme

set_plotting_theme()
```

# List of gotchas

* FGOALS-g3-5 has uneven lat spacing -> use areacella or lat_bnds instead of cos(lat)
