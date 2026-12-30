"""Download daily weather data for Bremen from the German Weather Service (DWD)."""

import io
import re
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

import pandas as pd

URL = ("https://opendata.dwd.de/climate_environment/CDC/observations_germany/"
       "climate/daily/kl/historical/")
FILE = Path(__file__).parent / "data" / "bremen_daily.csv.gz"
COLUMNS = {"MESS_DATUM": "date", "TMK": "t_mean", "TXK": "t_max", "TNK": "t_min", "RSK": "rain"}


def download():
    """Fetch the historical file for station 691 (Bremen) and keep four variables."""
    listing = urlopen(URL, timeout=60).read().decode()
    name = re.search(r"tageswerte_KL_00691_\d+_\d+_hist\.zip", listing).group()
    archive = ZipFile(io.BytesIO(urlopen(URL + name, timeout=60).read()))
    product = next(n for n in archive.namelist() if n.startswith("produkt"))
    df = pd.read_csv(archive.open(product), sep=";", skipinitialspace=True, na_values=[-999])
    df = df.rename(columns=str.strip)[list(COLUMNS)].rename(columns=COLUMNS)
    df["date"] = pd.to_datetime(df["date"].astype(str), format="%Y%m%d").dt.strftime("%Y-%m-%d")
    FILE.parent.mkdir(exist_ok=True)
    df.to_csv(FILE, index=False)
    return df


if __name__ == "__main__":
    print(download().describe().round(1))
