"""The colours of the plain rooms (game/src/district/): everything the station has, and a few of their own.

  python3 art/plain.py      writes palette.bin and rows.json in game/art/plain

What lies inside is lit by lamps, so it looks almost the same at every hour. What lies outside goes through the day like the station.
The sky in the rain is mint and teal: no wall inside a house may come near to that, or one cannot tell where the open begins.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, f"{ROOT}/art")
from hours import bake  # noqa: E402

INK = "#151a17"
# in the light, in shadow, underside, ink
OUTSIDE = {
    "cut": ["#2a3837", "#24302f", "#1c2625", "#0c100f"],                 # what is cut open: almost black, so the way through stands out
    "cut_lip": ["#eadfc6", "#c3bba4", "#8d8877", INK],                    # the edge of every floor
    "street": ["#6d7c76", "#56655f", "#424f4b", INK],
    "flat": ["#7d8a80", "#626f66", "#4c5851", INK],                       # a flat roof
    "house_a": ["#b9ae93", "#8a8270", "#6a6557", INK], "house_b": ["#a78a72", "#7d6757", "#5f5046", INK], "house_c": ["#94a294", "#6f7d71", "#566158", INK],
    "house_d": ["#b3a07f", "#867861", "#665c4c", INK], "house_e": ["#87a099", "#657b75", "#4e605b", INK], "house_f": ["#9d9a94", "#767470", "#5b5a57", INK],
    "row_a": ["#8fb3a6", "#7da196", "#6f9187", "#4f7067"], "row_b": ["#a5c6b9", "#97b9ac", "#8aac9f", "#6a8d81"],      # houses across the canal, and behind them
}
INSIDE = {
    "in_a": ["#c3a878", "#97805b", "#6f5f46", "#2a2117"], "in_b": ["#bb999b", "#8f7276", "#6a545a", "#241719"], "in_c": ["#bf957e", "#926f5e", "#6d5447", "#271a14"],
    "in_d": ["#b7ae94", "#8c8571", "#696454", "#211f18"], "in_e": ["#b4b487", "#898a65", "#66674c", "#20211a"], "in_f": ["#9aa3b0", "#737c89", "#575e69", "#181b20"],
    # the wall of a cellar: cold and dark, with a trace of the house that stands over it
    "deep_a": ["#737d68", "#575f4f", "#43493d", "#161a13"], "deep_b": ["#76747f", "#595862", "#45444c", "#18171b"], "deep_c": ["#7f7669", "#615950", "#4b453e", "#1b1814"],
    "deep_d": ["#657d7a", "#4c615e", "#3a4a48", "#121b1a"], "deep_e": ["#5f7d66", "#475f4d", "#37493c", "#111a14"], "deep_f": ["#5f798a", "#475c6a", "#374751", "#11191e"],
    "in_floor": ["#cdbf9f", "#a0957c", "#7a725f", "#211d16"], "in_stone": ["#8c9c97", "#6b7a75", "#525e5a", "#161d1b"],
    "in_lamp": ["#ffe3a4", "#ffe3a4", "#e6b970", "#3a2c16"], "in_red": ["#d2503c", "#a43d2f", "#7b2f25", "#2a100c"],
    "steel": ["#a9b4ad", "#7f8b84", "#616b65", "#161c1a"], "steel_dark": ["#4b5a57", "#394643", "#2c3634", "#0f1413"],
    "chest": ["#a8683f", "#7c4d31", "#5b3a27", "#20130c"], "chest_band": ["#d9b45e", "#ae8d48", "#846b38", "#2a2010"],
    "car": ["#c9cdbd", "#9aa093", "#747a6f", "#1a201d"], "car_floor": ["#a9957a", "#80715d", "#605547", "#1d1812"], "car_wall": ["#dcc79f", "#aa9a7c", "#80745e", "#2a2217"],
}


def main():
    pal = json.load(open(f"{ROOT}/game/art/station/palette.json"))
    pal["colours"].update(OUTSIDE | INSIDE)
    pal["lights"] = [*pal["lights"], *INSIDE]
    out = f"{ROOT}/game/art/plain"
    os.makedirs(out, exist_ok=True)
    bake(pal, f"{out}/palette.bin")
    json.dump(list(pal["colours"]), open(f"{out}/rows.json", "w"))
    print(len(pal["colours"]), "rows")


if __name__ == "__main__":
    main()
