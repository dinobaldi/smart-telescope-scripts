"""
Your observing site and the position of Sun, Moon and planets seen from there.

Author: Dino Baldi - MIT license
"""
import astropy.units as u
from astropy.coordinates import AltAz, EarthLocation, get_body
from astropy.utils import iers

# Astropy would like to download the latest measurements of the Earth's rotation.
# They change the result by much less than a second: I prefer to work offline.
iers.conf.auto_download = False
iers.conf.iers_degraded_accuracy = "ignore"

# Equatorial radius in km, to work out how large they look
RADIUS = {"sun": 695700, "moon": 1737.4, "mercury": 2439.7, "venus": 6051.8, "mars": 3396.2,
          "jupiter": 71492, "saturn": 60268, "uranus": 25559, "neptune": 24764}
ARCSEC = 206264.8


def add_place_options(parser):
    parser.add_argument("--lat", type=float, required=True, help="latitude in degrees, north positive")
    parser.add_argument("--lon", type=float, required=True, help="longitude in degrees, EAST positive")
    parser.add_argument("--height", type=float, default=100, help="height above sea level in metres")


def place(args):
    return EarthLocation(lat=args.lat * u.deg, lon=args.lon * u.deg, height=args.height * u.m)


def altitude(body, times, site):
    """Height above the horizon in degrees."""
    return get_body(body, times, site).transform_to(AltAz(obstime=times, location=site)).alt.deg


def radius_arcsec(name, position):
    """Apparent radius: real radius divided by the distance."""
    return RADIUS[name] / position.distance.to_value(u.km) * ARCSEC
