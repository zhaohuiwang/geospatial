
As of 05/28/2026 GDALUbuntu’s libgdal-dev is 3.8.4 and `uv add gdal` trys to install `gdal==3.13.0` which are incompatable. So Python 3.12 should be used instead.
```Bash
sudo apt install gdal-bin libgdal-dev

uv python install 3.12

rm -rf .venv
uv venv --python 3.12
source .venv/bin/activate

uv add "gdal==$(gdal-config --version)"
```
