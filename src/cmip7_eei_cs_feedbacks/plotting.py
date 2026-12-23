import cartopy.crs as ccrs
import matplotlib.pyplot as plt
from cycler import cycler


def set_plotting_theme():
    palette = [
        "#E69F00",
        "#56B4E9",
        "#D55E00",
        "#0072B2",
        "#009E73",
        "#CC79A7",
        "#F0E442",
    ]

    plt.style.use("default")
    plt.rcParams.update(
        {
            "axes.prop_cycle": cycler(color=palette),
            "figure.figsize": (5.5, 2.5),
            "figure.dpi": 300,
            "savefig.dpi": 300,
            "font.size": 8,
            "image.interpolation": "none",
        }
    )


def get_projection():
    return ccrs.EqualEarth(central_longitude=200)
