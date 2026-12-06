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
  { "id": 703, "nummer": 3, "titel": "Frankrijk, Spanje en Portugal", "kleur": "#26A69A",
    "bestand": "g7_les3_frankrijk",
    "extent": (-10.5, 10.5, 35.7, 53.6),
    "wit": ["België", "Nederland"],   # wit op de kaart, maar geen oefenland
    "landen": [
      ("Frankrijk", "Frankrijk", 46.9, 2.2),
      ("Spanje", "Spanje", 39.2, -4.0),
      ("Portugal", "Portugal", 39.7, -8.1, 7.5),
      ("Andorra", "Andorra", 42.55, 1.57, 6),
      ("Luxemburg", "Luxemburg", 49.95, 6.1, 6),
    ],
    "hoofdsteden": [
      ("Parijs", 48.857, 2.352, "Frankrijk"),
      ("Madrid", 40.417, -3.704, "Spanje"),
      ("Lissabon", 38.722, -9.139, "Portugal"),
      ("Luxemburg (stad)", 49.612, 6.130, "Luxemburg"),
    ],
    # steden zonder hoofdstadvraag: (naam, lat, lon)
    "steden": [
      ("Brussel", 50.850, 4.352), ("Amsterdam", 52.370, 4.895),
      ("Lille", 50.629, 3.057), ("Le Havre", 49.494, 0.108), ("Reims", 49.258, 4.032),
      ("Straatsburg", 48.573, 7.752), ("Dijon", 47.322, 5.041), ("Lyon", 45.764, 4.836),
      ("Grenoble", 45.188, 5.725), ("Bordeaux", 44.838, -0.579), ("Toulouse", 43.605, 1.444),
      ("Marseille", 43.296, 5.370), ("Nice", 43.710, 7.262), ("Monaco", 43.738, 7.424),
      ("Bilbao", 43.263, -2.935), ("Barcelona", 41.385, 2.173), ("Valencia", 39.470, -0.376),
      ("Malaga", 36.721, -4.421), ("Sevilla", 37.389, -5.984), ("Gibraltar", 36.140, -5.353),
      ("Porto", 41.150, -8.611),
    ],
    "eilanden": [("Corsica", 42.15, 9.10), ("Mallorca", 39.62, 2.95)],
    "rivieren": ["Seine", "Loire", "Rhône", "Rijn", "Taag"],
    # labels op de kaart met namen: (naam, lat, lon)
    "water": [
      ("Atlantische Oceaan", 45.5, -7.0), ("Middellandse Zee", 38.6, 5.8),
      ("Noordzee", 53.3, 3.0), ("Het Kanaal", 50.1, -2.3),
      ("Seine", 49.1, 1.7), ("Loire", 47.55, 0.4), ("Rhône", 44.6, 5.15),
      ("Rijn", 50.4, 7.95), ("Taag", 39.5, -6.0),
    ],
    "streek": [
      ("Bretagne", 48.15, -3.0), ("Normandië", 49.0, -0.4), ("Elzas", 48.3, 7.2),
      ("Centraal Massief", 45.3, 2.9), ("Alpen", 45.5, 6.6), ("Pyreneeën", 42.75, -0.4),
      ("Costa Blanca", 38.3, -1.1),
    ],
  },
  { "id": 704, "nummer": 4, "titel": "Duitsland", "kleur": "#8D6E63",
    "bestand": "g7_les4_duitsland",
    "extent": (2.5, 17.0, 45.6, 55.6),
    "wit": ["Nederland"],
    "landen": [("Duitsland", "Duitsland", 50.55, 11.3)],
    "hoofdsteden": [("Berlijn", 52.520, 13.405, "Duitsland")],
    "steden": [
      ("Amsterdam", 52.370, 4.895), ("Hamburg", 53.551, 9.994), ("Bremen", 53.079, 8.801),
      ("Hannover", 52.375, 9.732), ("Magdeburg", 52.120, 11.628), ("Leipzig", 51.340, 12.375),
      ("Dresden", 51.050, 13.738), ("Duisburg", 51.435, 6.763), ("Essen", 51.456, 7.012),
      ("Dortmund", 51.514, 7.468), ("Düsseldorf", 51.227, 6.774), ("Keulen", 50.938, 6.960),
      ("Bonn", 50.737, 7.098), ("Aken", 50.776, 6.084), ("Frankfurt", 50.110, 8.682),
      ("Stuttgart", 48.776, 9.183), ("Neurenberg", 49.452, 11.077), ("München", 48.137, 11.575),
    ],
    "rivieren": ["Rijn", "Moezel", "Elbe"],
    "water": [("Rijn", 49.0, 8.05), ("Moezel", 49.95, 6.8), ("Elbe", 53.15, 11.25)],
    "streek": [
      ("Beieren", 49.0, 12.3), ("Ruhrgebied", 51.72, 7.05), ("Eifel", 50.3, 6.7), ("Harz", 51.75, 10.75),
      ("Sauerland", 51.2, 8.15), ("Zwarte Woud", 48.2, 8.15),
    ],
    "buren": [("Denemarken", 55.4, 9.2), ("Polen", 52.6, 16.3), ("Tsjechië", 49.8, 15.3),
              ("Oostenrijk", 47.35, 14.3), ("Zwitserland", 46.8, 7.9), ("Frankrijk", 47.8, 4.2),
              ("België", 50.6, 4.6), ("Nederland", 52.8, 5.9), ("Italië", 45.95, 10.8)],
  },
  { "id": 705, "nummer": 5, "titel": "Verenigd Koninkrijk en Ierland", "kleur": "#5C6BC0",
    "bestand": "g7_les5_vk",
    "extent": (-11.0, 7.0, 48.0, 61.0),
    "wit": ["Nederland"],
    "landen": [
      ("Ierland", "Ierland", 53.2, -8.0),
      ("Engeland", "Engeland", 52.05, -0.6),
      ("Schotland", "Schotland", 57.0, -4.3),
      ("Wales", "Wales", 52.3, -3.7, 7),
      ("Noord-Ierland", "Noord-Ierland", 54.65, -6.75, 6.5),
    ],
    "hoofdsteden": [
      ("Dublin", 53.350, -6.260, "Ierland"),
      ("Edinburgh", 55.953, -3.189, "Schotland"),
      ("Cardiff", 51.481, -3.179, "Wales"),
      ("Belfast", 54.597, -5.930, "Noord-Ierland"),
      ("Londen", 51.507, -0.128, "Engeland"),
    ],
    "steden": [
      ("Aberdeen", 57.150, -2.094), ("Glasgow", 55.864, -4.252),
      ("Newcastle", 54.978, -1.617), ("Leeds", 53.800, -1.549), ("Manchester", 53.480, -2.242),
      ("Liverpool", 53.408, -2.992), ("Sheffield", 53.381, -1.470), ("Birmingham", 52.486, -1.890),
      ("Southampton", 50.910, -1.404),
    ],
    "rivieren": ["Theems"],
    "water": [("Atlantische Oceaan", 56.5, -10.0), ("Ierse Zee", 53.9, -5.0), ("Het Kanaal", 50.0, -2.5),
              ("Noordzee", 56.0, 2.0), ("Theems", 51.38, -0.8)],
    "buren": [("Frankrijk", 49.0, 2.0), ("België", 50.6, 4.6), ("Nederland", 52.7, 5.6)],
  },
  { "id": 706, "nummer": 6, "titel": "Midden-Europa en Italië", "kleur": "#66BB6A",
    "bestand": "g7_les6_midden_europa",
    "extent": (3.0, 23.5, 35.4, 54.0),
    "wit": ["Nederland"],
    "landen": [
      ("Tsjechië", "Tsjechië", 49.6, 15.6),
      ("Oostenrijk", "Oostenrijk", 47.55, 14.3, 7.5),
      ("Hongarije", "Hongarije", 47.0, 19.6),
      ("Zwitserland", "Zwitserland", 46.75, 8.15, 6.5),
      ("Italië", "Italië", 43.0, 11.6),
      ("Liechtenstein", "Liechtenstein", 47.0, 10.15, 5.5),
      ("San Marino", "San Marino", 43.94, 12.46, 5.5),
      ("Malta", "Malta", 35.88, 14.42, 6),
    ],
    "hoofdsteden": [
      ("Praag", 50.076, 14.438, "Tsjechië"), ("Wenen", 48.208, 16.373, "Oostenrijk"),
      ("Budapest", 47.498, 19.040, "Hongarije"), ("Bern", 46.948, 7.447, "Zwitserland"),
      ("Rome", 41.903, 12.496, "Italië"),
    ],
    "steden": [
      ("Salzburg", 47.809, 13.055), ("Innsbruck", 47.269, 11.404), ("Klagenfurt", 46.624, 14.308),
      ("Graz", 47.071, 15.440), ("Basel", 47.560, 7.589), ("Zürich", 47.377, 8.541),
      ("Davos", 46.802, 9.836), ("Genève", 46.204, 6.143), ("Turijn", 45.070, 7.687),
      ("Milaan", 45.464, 9.190), ("Venetië", 45.441, 12.316), ("Genua", 44.406, 8.934),
      ("Napels", 40.852, 14.268),
    ],
    "eilanden": [("Sicilië", 37.55, 14.2), ("Sardinië", 40.1, 9.0)],
    "rivieren": ["Po", "Rijn", "Donau", "Inn"],
    "water": [("Bodenmeer", 47.62, 9.35), ("Meer van Genève", 46.42, 6.55), ("Balatonmeer", 46.83, 17.73),
              ("Po", 44.95, 10.6), ("Rijn", 50.2, 7.7), ("Donau", 48.35, 15.0), ("Inn", 48.2, 12.6),
              ("Adriatische Zee", 43.0, 15.4)],
    "streek": [("Alpen", 46.55, 10.3), ("St. Gotthardpas", 46.45, 8.6), ("Mont Blanc", 45.83, 6.86),
               ("Apennijnen", 42.3, 13.6)],
    "buren": [("Duitsland", 50.8, 10.3), ("Polen", 52.0, 19.0), ("Frankrijk", 47.2, 4.2)],
  },
  { "id": 708, "nummer": 8, "titel": "Noord-Europa", "kleur": "#29B6F6",
    "bestand": "g7_les8_noord_europa",
    "extent": (3.0, 32.0, 51.5, 71.3),
    "wit": ["Nederland"],
    "landen": [
      ("Noorwegen", "Noorwegen", 61.3, 8.8),
      ("Zweden", "Zweden", 64.0, 16.5),
      ("Finland", "Finland", 63.3, 26.8),
      ("Denemarken", "Denemarken", 55.35, 10.2, 7),
      ("Estland", "Estland", 58.75, 25.8, 7.5),
      ("Letland", "Letland", 56.65, 26.0, 7.5),
      ("Litouwen", "Litouwen", 55.3, 23.9, 7.5),
    ],
    "hoofdsteden": [
      ("Oslo", 59.914, 10.752, "Noorwegen"), ("Stockholm", 59.329, 18.069, "Zweden"),
      ("Helsinki", 60.170, 24.938, "Finland"), ("Kopenhagen", 55.676, 12.568, "Denemarken"),
      ("Tallinn", 59.437, 24.754, "Estland"), ("Riga", 56.949, 24.106, "Letland"),
      ("Vilnius", 54.687, 25.280, "Litouwen"),
    ],
    "steden": [
      ("Bergen", 60.391, 5.322), ("Trondheim", 63.431, 10.395), ("Narvik", 68.438, 17.427),
      ("Hammerfest", 70.663, 23.682), ("Kiruna", 67.856, 20.225), ("Göteborg", 57.709, 11.975),
      ("Malmö", 55.605, 13.004),
    ],
    "water": [("Noordzee", 56.8, 5.6), ("Atlantische Oceaan", 65.0, 5.0), ("Oostzee", 55.9, 17.5),
              ("Sont", 56.05, 12.65), ("Botnische Golf", 62.5, 19.8), ("Finse Golf", 59.85, 26.2),
              ("Barentszzee", 70.8, 30.0)],
    "streek": [("Lapland", 68.4, 25.2), ("Jutland", 56.3, 9.0)],
    "buren": [("Duitsland", 53.0, 10.5), ("Polen", 53.6, 18.0), ("Rusland", 62.5, 31.0)],
  },
  { "id": 709, "nummer": 9, "titel": "Zuidoost-Europa", "kleur": "#FFA726",
    "bestand": "g7_les9_zuidoost_europa",
    "extent": (2.5, 36.0, 34.4, 66.0),
    "wit": ["Nederland", "Kosovo", "Noord-Cyprus"],
    "landen": [
      ("Slowakije", "Slowakije", 48.75, 19.5, 7.5),
      ("Slovenië", "Slovenië", 46.45, 15.1, 5.5),
      ("Kroatië", "Kroatië", 45.35, 17.6, 6),
      ("Bosnië en Herzegovina", "Bosnië en Herzegovina", 44.3, 17.6, 6),
      ("Servië", "Servië", 44.0, 20.8, 7),
      ("Montenegro", "Montenegro", 42.8, 19.3, 6),
      ("Albanië", "Albanië", 40.9, 20.1, 6),
      ("Noord-Macedonië", "Noord-Macedonië", 41.55, 21.75, 5.5),
      ("Roemenië", "Roemenië", 45.9, 24.8),
      ("Bulgarije", "Bulgarije", 43.4, 25.2, 7.5),
      ("Griekenland", "Griekenland", 39.6, 22.0, 7.5),
      ("Turkije", "Turkije", 39.2, 32.0),
      ("Cyprus", "Cyprus", 35.05, 31.3, 6.5),
    ],
    "hoofdsteden": [
      ("Bratislava", 48.148, 17.107, "Slowakije"), ("Ljubljana", 46.056, 14.506, "Slovenië"),
      ("Zagreb", 45.815, 15.982, "Kroatië"), ("Sarajevo", 43.856, 18.413, "Bosnië en Herzegovina"),
      ("Belgrado", 44.787, 20.457, "Servië"), ("Tirana", 41.327, 19.819, "Albanië"),
      ("Skopje", 41.998, 21.425, "Noord-Macedonië"), ("Sofia", 42.698, 23.322, "Bulgarije"),
      ("Boekarest", 44.426, 26.102, "Roemenië"), ("Athene", 37.984, 23.728, "Griekenland"),
    ],
    "steden": [("Split", 43.508, 16.440), ("Thessaloniki", 40.640, 22.944), ("Istanbul", 41.008, 28.978),
               ("Izmir", 38.423, 27.143)],
    "eilanden": [("Kreta", 35.25, 24.9)],
    "water": [("Zwarte Zee", 43.3, 34.0), ("Bosporus", 41.45, 29.4)],
    "streek": [("Karpaten", 47.6, 24.0), ("Balkan", 42.7, 24.8)],
    "buren": [("Italië", 42.5, 12.8), ("Hongarije", 47.1, 19.4), ("Oekraïne", 49.0, 31.0), ("Polen", 52.0, 19.5)],
  },
]

with open(os.path.join(BASIS, "europa_rivieren.geojson"), encoding="utf-8") as f:
    RIVIER_GEOM = {ft["properties"]["naam"]: ft["geometry"] for ft in json.load(f)["features"]}
with open(os.path.join(BASIS, "europa_meren.geojson"), encoding="utf-8") as f:
    MEER_GEOM = [ft["geometry"] for ft in json.load(f)["features"]]
# Engeland, Schotland, Wales, Noord-Ierland: alleen als lesland, anders tekent het VK ze al
with open(os.path.join(BASIS, "europa_deellanden.geojson"), encoding="utf-8") as f:
    GEOM = {**LAND_GEOM, **{ft["properties"]["naam"]: ft["geometry"] for ft in json.load(f)["features"]}}

# Oefenstip op de blanco kaart staat op de labelplek, behalve als het label
# buiten het land moet (te klein land).
STIP_ANDERS = {"Luxemburg": (50.1, 6.0), "Liechtenstein": (47.15, 9.55), "Cyprus": (34.95, 33.0)}

# steden waarvan het label links van de stip moet (anders overlapt het)
LABEL_LINKS = {"Luxemburg (stad)", "Amsterdam", "Bern", "Nice", "Lille", "Le Havre", "Lissabon", "Grenoble",
               "Duisburg", "Düsseldorf", "Aken", "Glasgow", "Liverpool", "Genève", "Basel", "Turijn",
               "Kopenhagen", "Narvik", "Ljubljana", "Tirana"}
# label onder of boven de stip (bij steden die dicht op elkaar liggen)
LABEL_ONDER = {"Essen", "Istanbul", "Athene"}
LABEL_BOVEN = {"Manchester", "Skopje"}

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

    lesland = {land[1] for land in les["landen"]} | set(les.get("wit", []))
    for naam, geom in LAND_GEOM.items():
        if naam not in lesland:
            teken_land(ax, geom, facecolor=OVERIG_LAND, edgecolor=OVERIG_RAND, linewidth=0.5, zorder=2)
    for naam in lesland:
        teken_land(ax, GEOM[naam], facecolor="#ffffff", edgecolor=HOOFD_RAND, linewidth=0.9, zorder=3)

    for geom in MEER_GEOM:
        teken_land(ax, geom, facecolor=ZEE_KLEUR, edgecolor="#4a90c8", linewidth=0.6, zorder=4)

    if met_namen:
        for naam, lat, lon in les.get("buren", []):
            x, y = NAAR_KAART.transform(lon, lat)
            ax.text(x, y, naam.upper(), fontsize=7.5, fontfamily="Arial", color="#757575", ha="center", va="center", zorder=8)

    for naam in les.get("rivieren", []):
        geom = RIVIER_GEOM[naam]
        lijnen = [geom["coordinates"]] if geom["type"] == "LineString" else geom["coordinates"]
        for lijn in lijnen:
            xs, ys = NAAR_KAART.transform([p[0] for p in lijn], [p[1] for p in lijn])
            ax.plot(xs, ys, color="#4a90c8", lw=1.1, zorder=4)

    if met_namen:
        for soort, kleur in (("water", "#1565C0"), ("streek", "#2e7d32"), ("eilanden", "#6a1b9a")):
            for naam, lat, lon in les.get(soort, []):
                x, y = NAAR_KAART.transform(lon, lat)
                ax.text(x, y, naam, fontsize=7.5, fontfamily="Arial", fontstyle="italic", color=kleur,
                        ha="center", va="center", zorder=8,
                        path_effects=[pe.withStroke(linewidth=2.5, foreground="white")])

    steden = les["hoofdsteden"] + [(*s, None) for s in les.get("steden", [])]
    for naam, lat, lon, _ in steden:
        x, y = NAAR_KAART.transform(lon, lat)
        ax.plot(x, y, marker="o", color="#111111", markersize=4.5, zorder=10)
        if met_namen:
            d = (xmax - xmin) * 0.006
            if naam in LABEL_ONDER or naam in LABEL_BOVEN:
                boven = naam in LABEL_BOVEN
                pos = dict(x=x, y=y + 1.5 * d * (1 if boven else -1), ha="center", va="bottom" if boven else "top")
            else:
                links = naam in LABEL_LINKS
                pos = dict(x=x + d * (-1 if links else 1), y=y, va="center", ha="right" if links else "left")
            t = ax.text(s=naam.replace(" (stad)", ""), fontsize=7.5, fontfamily="Arial",
                        color="#0d0d5c", zorder=11, **pos)
            t.set_path_effects([pe.withStroke(linewidth=2.5, foreground="white")])

    if met_namen:
        for naam, _, lat, lon, *grootte in les["landen"]:
            x, y = NAAR_KAART.transform(lon, lat)
            if naam in STIP_ANDERS:   # label staat naast het land: wijs het land aan
                sx, sy = NAAR_KAART.transform(STIP_ANDERS[naam][1], STIP_ANDERS[naam][0])
                ax.plot([x, sx], [y, sy], color=HOOFD_RAND, lw=0.7, zorder=9)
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
        for soort, type_ in (("steden", "stad"), ("eilanden", "eiland"), ("water", "water"), ("streek", "streek")):
            for naam, lat, lon in les.get(soort, []):
                x, y = naar_pct(lat, lon, grenzen)
                assert 0 <= x <= 100 and 0 <= y <= 100, naam
                regels.append(f"      {{ naam: {js_str(naam)}, x: {x}, y: {y}, type: \"{type_}\" }},")
        for naam, ne, lat, lon, *_ in les["landen"]:
            lat, lon = STIP_ANDERS.get(naam, (lat, lon))
            assert shape(GEOM[ne]).contains(Point(lon, lat)), f"oefenstip {naam} ligt buiten het land"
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
        assert {land[1] for land in les["landen"]} <= GEOM.keys(), "onbekend land in Natural Earth"
        assert {h[3] for h in les["hoofdsteden"]} <= {l[0] for l in les["landen"]}, "hoofdstad zonder land"
        namen = [p[0] for k in ("landen", "hoofdsteden", "steden", "eilanden", "water", "streek") for p in les.get(k, [])]
        assert len(namen) == len(set(namen)), "namen moeten uniek zijn in de app"
        teken_les(les, met_namen=True)
        resultaat.append((les, teken_les(les, met_namen=False)))
    schrijf_js(resultaat)
