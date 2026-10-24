"""
Genereert de topografiekaarten voor Geobas Groep 7 (Landen van Europa).
Landgrenzen: Natural Earth 1:50m admin-0 (publiek domein), uitgeknipt naar
Europa in europa_landen.geojson.
Projectie: ETRS89 / LAEA Europe (EPSG:3035), dezelfde projectie voor kaart én
stipposities, zodat de stippen in de app exact op de kaart vallen.
Schrijft app/public/maps/g7_les*_*.png en app/src/data/europa.js.
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.patches import Polygon as MplPoly
from pyproj import Transformer
from shapely.geometry import shape, Point
import json, os

BASIS      = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASIS, "app", "public", "maps")
JS_OUT     = os.path.join(BASIS, "app", "src", "data", "europa.js")
GEOJSON    = os.path.join(BASIS, "europa_landen.geojson")

NAAR_KAART = Transformer.from_crs("EPSG:4326", "EPSG:3035", always_xy=True)

ZEE_KLEUR   = "#b8d4e8"
OVERIG_LAND = "#dcdcdc"
OVERIG_RAND = "#9e9e9e"
HOOFD_RAND  = "#1a237e"

with open(GEOJSON, encoding="utf-8") as f:
    LAND_GEOM = {ft["properties"]["naam"]: ft["geometry"] for ft in json.load(f)["features"]}

# ─── Lessen ───────────────────────────────────────────────────────────────────
# land: (naam op kaart, naam in Natural Earth, label-lat, label-lon[, lettergrootte])
# Het label is ook de plek van het oefenvakje op de blanco kaart.
# hoofdstad: (naam, lat, lon, land)
LESSEN = [
  { "id": 701, "nummer": 1, "titel": "Landen van Europa", "kleur": "#7E57C2",
    "bestand": "g7_les1_europa",
    # kaartuitsnede als in Geobas 7 (lon_min, lon_max, lat_min, lat_max)
    "extent": (-24.5, 28.0, 35.0, 71.5),
    "landen": [
      ("IJsland", "IJsland", 64.6, -17.2),
      ("Ierland", "Ierland", 52.7, -8.3),
      ("Verenigd Koninkrijk", "Verenigd Koninkrijk", 53.4, -1.6, 7.5),
      ("Portugal", "Portugal", 40.4, -8.0, 7),
      ("Spanje", "Spanje", 39.3, -3.6),
      ("Frankrijk", "Frankrijk", 46.6, 2.3),
      ("België", "België", 50.25, 4.4, 6.5),
      ("Nederland", "Nederland", 52.85, 5.7, 6.5),
      ("Luxemburg", "Luxemburg", 49.05, 6.2, 6.5),
      ("Zwitserland", "Zwitserland", 46.5, 8.3, 6.5),
      ("Italië", "Italië", 42.8, 12.6),
      ("Duitsland", "Duitsland", 51.0, 10.2),
      ("Denemarken", "Denemarken", 56.1, 9.1, 7.5),
      ("Noorwegen", "Noorwegen", 61.6, 9.0),
      ("Zweden", "Zweden", 63.0, 15.8),
      ("Finland", "Finland", 63.4, 26.5),
      ("Polen", "Polen", 52.0, 19.2),
      ("Tsjechië", "Tsjechië", 49.45, 15.9, 7.5),
      ("Oostenrijk", "Oostenrijk", 47.35, 13.6, 7.5),
    ],
    "hoofdsteden": [
      ("Reykjavik", 64.147, -21.940, "IJsland"),
      ("Dublin", 53.350, -6.260, "Ierland"),
      ("Londen", 51.507, -0.128, "Verenigd Koninkrijk"),
      ("Lissabon", 38.722, -9.139, "Portugal"),
      ("Madrid", 40.417, -3.704, "Spanje"),
      ("Parijs", 48.857, 2.352, "Frankrijk"),
      ("Brussel", 50.850, 4.352, "België"),
      ("Amsterdam", 52.370, 4.895, "Nederland"),
      # stad en land heten allebei Luxemburg; namen moeten uniek zijn in de app
      ("Luxemburg (stad)", 49.612, 6.130, "Luxemburg"),
      ("Bern", 46.948, 7.447, "Zwitserland"),
      ("Rome", 41.903, 12.496, "Italië"),
      ("Berlijn", 52.520, 13.405, "Duitsland"),
      ("Kopenhagen", 55.676, 12.568, "Denemarken"),
      ("Oslo", 59.914, 10.752, "Noorwegen"),
      ("Stockholm", 59.329, 18.069, "Zweden"),
      ("Helsinki", 60.170, 24.938, "Finland"),
      ("Warschau", 52.230, 21.012, "Polen"),
      ("Praag", 50.076, 14.438, "Tsjechië"),
      ("Wenen", 48.208, 16.373, "Oostenrijk"),
    ],
  },
]

# Oefenstip op de blanco kaart staat op de labelplek, behalve als het label
# buiten het land moet (te klein land).
STIP_ANDERS = {"Luxemburg": (50.1, 6.0)}

# hoofdsteden waarvan het label links van de stip moet (anders overlapt het)
LABEL_LINKS = {"Luxemburg (stad)", "Amsterdam", "Bern"}

IMG_B = 9.0   # inch; hoogte volgt uit de verhouding van de uitsnede
DPI   = 110


def kaartgrenzen(ext):
    """Rechthoek in EPSG:3035 die de lon/lat-uitsnede omsluit."""
    lon_min, lon_max, lat_min, lat_max = ext
    xs, ys = [], []
    for i in range(21):
        lon = lon_min + (lon_max - lon_min) * i / 20
        lat = lat_min + (lat_max - lat_min) * i / 20
        for a, b in ((lon, lat_min), (lon, lat_max), (lon_min, lat), (lon_max, lat)):
            x, y = NAAR_KAART.transform(a, b)
            xs.append(x); ys.append(y)
    # De hoeken van een lon/lat-kader liggen in LAEA scheef; neem de binnenste rand
    # zodat er geen lege hoeken ontstaan.
    return (min(xs) + (max(xs) - min(xs)) * 0.04, max(xs) - (max(xs) - min(xs)) * 0.04,
            min(ys), max(ys))


def naar_pct(lat, lon, grenzen):
    xmin, xmax, ymin, ymax = grenzen
    x, y = NAAR_KAART.transform(lon, lat)
    return round((x - xmin) / (xmax - xmin) * 100, 1), round((ymax - y) / (ymax - ymin) * 100, 1)


def teken_land(ax, geom, **stijl):
    polygonen = [geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]
    for poly in polygonen:
        xs, ys = NAAR_KAART.transform([p[0] for p in poly[0]], [p[1] for p in poly[0]])
        ax.add_patch(MplPoly(list(zip(xs, ys)), closed=True, **stijl))


def teken_les(les, met_namen):
    xmin, xmax, ymin, ymax = grenzen = kaartgrenzen(les["extent"])
    hoogte = IMG_B * (ymax - ymin) / (xmax - xmin)
    fig = plt.figure(figsize=(IMG_B, hoogte), dpi=DPI)
    ax = fig.add_axes([0, 0, 1, 1])   # assen = hele afbeelding, zodat % exact klopt
    ax.set_xlim(xmin, xmax); ax.set_ylim(ymin, ymax)
    ax.set_aspect("equal"); ax.set_axis_off()
    fig.patch.set_facecolor(ZEE_KLEUR); ax.set_facecolor(ZEE_KLEUR)

    lesland = {land[1] for land in les["landen"]}
    for naam, geom in LAND_GEOM.items():
        if naam not in lesland:
            teken_land(ax, geom, facecolor=OVERIG_LAND, edgecolor=OVERIG_RAND, linewidth=0.5, zorder=2)
    for naam in lesland:
        teken_land(ax, LAND_GEOM[naam], facecolor="#ffffff", edgecolor=HOOFD_RAND, linewidth=0.9, zorder=3)

    for naam, lat, lon, _ in les["hoofdsteden"]:
        x, y = NAAR_KAART.transform(lon, lat)
        ax.plot(x, y, marker="o", color="#111111", markersize=4.5, zorder=10)
        if met_namen:
            links = naam in LABEL_LINKS
            dx = (xmax - xmin) * 0.006 * (-1 if links else 1)
            t = ax.text(x + dx, y, naam.replace(" (stad)", ""), fontsize=7.5, fontfamily="Arial",
                        color="#0d0d5c", va="center", ha="right" if links else "left", zorder=11)
            t.set_path_effects([pe.withStroke(linewidth=2.5, foreground="white")])

    if met_namen:
        for naam, _, lat, lon, *grootte in les["landen"]:
            x, y = NAAR_KAART.transform(lon, lat)
            ax.text(x, y, naam.upper(), fontsize=grootte[0] if grootte else 8.5, fontfamily="Arial", fontweight="bold",
                    color=HOOFD_RAND, ha="center", va="center", zorder=9,
                    path_effects=[pe.withStroke(linewidth=2.5, foreground="white")])

    # Kompasroos
    cx, cy = xmax - (xmax - xmin) * 0.06, ymin + (ymax - ymin) * 0.04
    ax.annotate("", xy=(cx, cy + (ymax - ymin) * 0.035), xytext=(cx, cy),
                arrowprops=dict(arrowstyle="->", color="#222", lw=1.5), zorder=12)
    ax.text(cx, cy + (ymax - ymin) * 0.04, "N", fontsize=9, ha="center", fontweight="bold", color="#222")

    # Schaalbalk 500 km (LAEA is in meters)
    sx, sy = xmin + (xmax - xmin) * 0.05, ymin + (ymax - ymin) * 0.03
    ax.plot([sx, sx + 500_000], [sy, sy], "k-", lw=2, solid_capstyle="butt", zorder=12)
    ax.text(sx + 250_000, sy - (ymax - ymin) * 0.008, "500 km", ha="center", va="top", fontsize=7, color="#333")

    soort = "namen" if met_namen else "blanco"
    pad = os.path.join(OUTPUT_DIR, f"{les['bestand']}_{soort}.png")
    fig.savefig(pad, dpi=DPI, facecolor=ZEE_KLEUR)
    plt.close(fig)
    print(f"  {os.path.basename(pad)}")
    return grenzen


def js_str(s):
    return json.dumps(s, ensure_ascii=False)


def schrijf_js(regels_per_les):
    regels = ["// Geobas Groep 7 — gegenereerd door generate_europa.py, niet met de hand bewerken",
              "export const lessen = ["]
    for les, grenzen in regels_per_les:
        regels += ["  {",
                   f"    id: {les['id']},",
                   f"    nummer: {les['nummer']},",
                   "    groep: 7,",
                   f"    titel: {js_str(les['titel'])},",
                   f"    afbeeldingNamen: \"maps/{les['bestand']}_namen.png\",",
                   f"    afbeeldingBlanco: \"maps/{les['bestand']}_blanco.png\",",
                   f"    kleur: \"{les['kleur']}\",",
                   "    plaatsen: ["]
        for naam, lat, lon, land in les["hoofdsteden"]:
            x, y = naar_pct(lat, lon, grenzen)
            assert 0 <= x <= 100 and 0 <= y <= 100, naam
            regels.append(f"      {{ naam: {js_str(naam)}, x: {x}, y: {y}, type: \"stad\", land: {js_str(land)} }},")
        for naam, ne, lat, lon, *_ in les["landen"]:
            lat, lon = STIP_ANDERS.get(naam, (lat, lon))
            assert shape(LAND_GEOM[ne]).contains(Point(lon, lat)), f"oefenstip {naam} ligt buiten het land"
            x, y = naar_pct(lat, lon, grenzen)
            assert 0 <= x <= 100 and 0 <= y <= 100, naam
            regels.append(f"      {{ naam: {js_str(naam)}, x: {x}, y: {y}, type: \"land\" }},")
        regels += ["    ]", "  },"]
    regels += ["];", ""]
    with open(JS_OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(regels))
    print("europa.js geschreven")


if __name__ == "__main__":
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    resultaat = []
    for les in LESSEN:
        print(f"Groep 7 les {les['nummer']}: {les['titel']}")
        assert {land[1] for land in les["landen"]} <= LAND_GEOM.keys(), "onbekend land in Natural Earth"
        assert {h[3] for h in les["hoofdsteden"]} <= {l[0] for l in les["landen"]}, "hoofdstad zonder land"
        teken_les(les, met_namen=True)
        resultaat.append((les, teken_les(les, met_namen=False)))
    schrijf_js(resultaat)
