# cmip7_eei_cs_feedbacks
CMIP7 Hackathon working group on Earth’s energy imbalance (including aerosol forcings), climate sensitivity, and feedbacks. 

## Recommended environment setup

[Pixi](https://pixi.prefix.dev/latest/) is the recommended environment manager, as it is faster and more user-friendly than conda. Follow the instructions on the Pixi website to install `pixi` and the environment.

We use `ruff` to format the code.

Shared path to store intermediate results: `/glade/work/dstiller/cmip7_eei_cs_feedbacks_data`

# List of gotchas

* FGOALS-g3-5 has uneven lat spacing -> use areacella or lat_bnds instead of cos(lat)
