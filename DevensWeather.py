import io
import math
from dataclasses import dataclass
from typing import Optional

import requests
from PIL import Image


@dataclass
class WeatherSnapshot:
    short_forecast: str
    precip_probability: Optional[int]
    temperature_f: float
    icon_code: str
    icon_url: str


class DevensOpenWeather:
    """
    Current-weather printer for Devens, MA using OpenWeather.
    Downloads the weather icon and renders it as ASCII art.
    """

    DEVENS_LAT = 42.5447
    DEVENS_LON = -71.6132

    def __init__(self, api_key: str, user_agent: str = "devens-weather-ascii/1.0"):
        self.api_key = api_key
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": user_agent})

    def _get_json(self, url: str, params: Optional[dict] = None) -> dict:
        resp = self.session.get(url, params=params, timeout=10)
        resp.raise_for_status()
        return resp.json()

    def _get_bytes(self, url: str) -> bytes:
        resp = self.session.get(url, timeout=10)
        resp.raise_for_status()
        return resp.content

    def get_current_weather(self) -> WeatherSnapshot:
        url = "https://api.openweathermap.org/data/2.5/weather"
        params = {
            "lat": self.DEVENS_LAT,
            "lon": self.DEVENS_LON,
            "appid": self.api_key,
            "units": "imperial"
        }
        data = self._get_json(url, params=params)

        weather0 = data["weather"][0]
        main = data["main"]
        rain = data.get("rain", {})
        snow = data.get("snow", {})

        # Current Weather API does not always include a direct precip probability.
        # We approximate with 100 if rain/snow volume is present, otherwise None.
        precip_probability = None
        if rain or snow:
            precip_probability = 100

        icon_code = weather0["icon"]
        icon_url = f"https://openweathermap.org/img/wn/{icon_code}@2x.png"

        return WeatherSnapshot(
            short_forecast=weather0["description"],
            precip_probability=precip_probability,
            temperature_f=float(main["temp"]),
            icon_code=icon_code,
            icon_url=icon_url,
        )

    def icon_to_ascii(self, icon_url: str, width: int = 32) -> str:
        img_bytes = self._get_bytes(icon_url)
        img = Image.open(io.BytesIO(img_bytes)).convert("L")

        ramp = "@%#*+=-:. "

        orig_w, orig_h = img.size
        aspect = orig_h / orig_w
        height = max(8, int(width * aspect * 0.5))
        img = img.resize((width, height))

        pixels = list(img.getdata())
        out = []
        for i, px in enumerate(pixels):
            idx = min(len(ramp) - 1, math.floor(px / 256 * len(ramp)))
            out.append(ramp[idx])
            if (i + 1) % width == 0:
                out.append("\n")
        return "".join(out)

    def print_current_weather(self) -> None:
        wx = self.get_current_weather()
        print(self.icon_to_ascii(wx.icon_url))
        print(f"Forecast : {wx.short_forecast}")
        print(
            "Precip   : "
            f"{str(wx.precip_probability) + '%' if wx.precip_probability is not None else 'N/A'}"
        )
        print(f"Temp     : {wx.temperature_f:.1f} F")
        print(f"Icon     : {wx.icon_code}")


if __name__ == "__main__":
    # Replace with your real OpenWeather API key
    API_KEY = "2a3ad76e8924625c08d3856cbe687f08"

    weather = DevensOpenWeather(API_KEY)
    weather.print_current_weather()
