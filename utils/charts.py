# """utils/charts.py — ApexCharts helper — returns HTML strings for st.components.v1.html()"""
# import json

# CDN = "https://cdn.jsdelivr.net/npm/apexcharts"


# def _uid(title, data):
#     return abs(hash(str(title) + str(data))) % 0xFFFFFF


# def apex_bar(categories, data, series_name, colors, title, height=300):
#     uid = _uid(title, data)
#     cfg = {
#         "chart": {
#             "type": "bar", "height": height, "background": "#fff",
#             "fontFamily": "Inter,sans-serif", "toolbar": {"show": False},
#             "animations": {"enabled": True, "speed": 500},
#         },
#         "title": {"text": title, "style": {"color": "#008080", "fontWeight": "700", "fontSize": "14px"}},
#         "series": [{"name": series_name, "data": data}],
#         "xaxis": {"categories": categories, "labels": {"style": {"colors": "#666", "fontSize": "12px"}}},
#         "yaxis": {"labels": {"style": {"colors": "#888", "fontSize": "11px"}}},
#         "colors": colors if isinstance(colors, list) else [colors],
#         "grid":   {"borderColor": "#e8f4f4", "strokeDashArray": 4},
#         "dataLabels": {"enabled": True, "style": {"fontSize": "11px"}},
#         "plotOptions": {"bar": {"borderRadius": 6, "columnWidth": "55%"}},
#         "tooltip": {"theme": "light"},
#     }
#     return (f'<script src="{CDN}"></script>'
#             f'<div id="c{uid}"></div>'
#             f'<script>new ApexCharts(document.getElementById("c{uid}"),{json.dumps(cfg)}).render();</script>')


# def apex_pie(labels, values, colors, title, height=300):
#     uid = _uid(title, values)
#     cfg = {
#         "chart": {
#             "type": "donut", "height": height, "background": "#fff",
#             "fontFamily": "Inter,sans-serif", "toolbar": {"show": False},
#             "animations": {"enabled": True, "speed": 500},
#         },
#         "title": {"text": title, "style": {"color": "#008080", "fontWeight": "700", "fontSize": "14px"}},
#         "series": values,
#         "labels": labels,
#         "colors": colors,
#         "legend": {"position": "bottom", "fontFamily": "Inter,sans-serif", "fontSize": "12px"},
#         "dataLabels": {"enabled": True, "style": {"fontSize": "11px"}},
#         "stroke": {"width": 2},
#         "plotOptions": {"pie": {"donut": {"size": "55%"}}},
#         "tooltip": {"theme": "light"},
#     }
#     return (f'<script src="{CDN}"></script>'
#             f'<div id="c{uid}"></div>'
#             f'<script>new ApexCharts(document.getElementById("c{uid}"),{json.dumps(cfg)}).render();</script>')


# def apex_grouped_bar(categories, series_list, title, height=350):
#     uid = _uid(title, categories)
#     series = [{"name": s["name"], "data": s["data"], "color": s.get("color", "#008080")}
#               for s in series_list]
#     cfg = {
#         "chart": {
#             "type": "bar", "height": height, "background": "#fff",
#             "fontFamily": "Inter,sans-serif", "toolbar": {"show": False},
#             "animations": {"enabled": True, "speed": 500},
#         },
#         "title": {"text": title, "style": {"color": "#008080", "fontWeight": "700", "fontSize": "14px"}},
#         "series": series,
#         "xaxis": {"categories": categories, "labels": {"style": {"colors": "#666", "fontSize": "12px"}}},
#         "yaxis": {"labels": {"style": {"colors": "#888", "fontSize": "11px"}}},
#         "grid":  {"borderColor": "#e8f4f4", "strokeDashArray": 4},
#         "dataLabels": {"enabled": False},
#         "plotOptions": {"bar": {"borderRadius": 4, "columnWidth": "55%"}},
#         "legend": {"position": "top", "fontFamily": "Inter,sans-serif", "fontSize": "12px"},
#         "tooltip": {"theme": "light", "shared": True},
#     }
#     return (f'<script src="{CDN}"></script>'
#             f'<div id="c{uid}"></div>'
#             f'<script>new ApexCharts(document.getElementById("c{uid}"),{json.dumps(cfg)}).render();</script>')


# def apex_radar(series_list, categories, title, height=350):
#     uid = _uid(title, categories)
#     series = [{"name": s["name"], "data": s["data"]} for s in series_list]
#     colors = [s.get("color", "#008080") for s in series_list]
#     cfg = {
#         "chart": {
#             "type": "radar", "height": height, "background": "#fff",
#             "fontFamily": "Inter,sans-serif", "toolbar": {"show": False},
#         },
#         "title": {"text": title, "style": {"color": "#008080", "fontWeight": "700", "fontSize": "14px"}},
#         "series": series, "colors": colors,
#         "xaxis": {"categories": categories},
#         "grid": {"borderColor": "#e8f4f4"},
#     }
#     return (f'<script src="{CDN}"></script>'
#             f'<div id="c{uid}"></div>'
#             f'<script>new ApexCharts(document.getElementById("c{uid}"),{json.dumps(cfg)}).render();</script>')


# def apex_gauge(value, label, color, height=200):
#     uid = _uid(label, value)
#     cfg = {
#         "chart": {
#             "type": "radialBar", "height": height, "background": "#fff",
#             "fontFamily": "Inter,sans-serif", "toolbar": {"show": False},
#         },
#         "series": [round(float(value), 1)],
#         "colors": [color],
#         "plotOptions": {
#             "radialBar": {
#                 "hollow": {"size": "60%"},
#                 "dataLabels": {
#                     "name":  {"show": True,  "offsetY": 20,  "color": "#555", "fontSize": "11px"},
#                     "value": {"show": True,  "offsetY": -10, "color": "#222",
#                               "fontSize": "18px", "fontWeight": "700"},
#                 },
#             }
#         },
#         "labels": [label],
#     }
#     return (f'<script src="{CDN}"></script>'
#             f'<div id="c{uid}"></div>'
#             f'<script>new ApexCharts(document.getElementById("c{uid}"),{json.dumps(cfg)}).render();</script>')
"""utils/charts.py — ApexCharts helper — returns HTML strings for st.components.v1.html()"""
import json

CDN = "https://cdn.jsdelivr.net/npm/apexcharts"


def _uid(title, data):
    return abs(hash(str(title) + str(data))) % 0xFFFFFF


def apex_bar(categories, data, series_name, colors, title, height=300):
    data = [float(v) for v in data]       # fix: numpy float32 → Python float
    uid = _uid(title, data)
    cfg = {
        "chart": {
            "type": "bar", "height": height, "background": "#fff",
            "fontFamily": "Inter,sans-serif", "toolbar": {"show": False},
            "animations": {"enabled": True, "speed": 500},
        },
        "title": {"text": title, "style": {"color": "#008080", "fontWeight": "700", "fontSize": "14px"}},
        "series": [{"name": series_name, "data": data}],
        "xaxis": {"categories": categories, "labels": {"style": {"colors": "#666", "fontSize": "12px"}}},
        "yaxis": {"labels": {"style": {"colors": "#888", "fontSize": "11px"}}},
        "colors": colors if isinstance(colors, list) else [colors],
        "grid":   {"borderColor": "#e8f4f4", "strokeDashArray": 4},
        "dataLabels": {"enabled": True, "style": {"fontSize": "11px"}},
        "plotOptions": {"bar": {"borderRadius": 6, "columnWidth": "55%"}},
        "tooltip": {"theme": "light"},
    }
    return (f'<script src="{CDN}"></script>'
            f'<div id="c{uid}"></div>'
            f'<script>new ApexCharts(document.getElementById("c{uid}"),{json.dumps(cfg)}).render();</script>')


def apex_pie(labels, values, colors, title, height=300):
    values = [float(v) for v in values]   # fix: numpy float32 → Python float
    uid = _uid(title, values)
    cfg = {
        "chart": {
            "type": "donut", "height": height, "background": "#fff",
            "fontFamily": "Inter,sans-serif", "toolbar": {"show": False},
            "animations": {"enabled": True, "speed": 500},
        },
        "title": {"text": title, "style": {"color": "#008080", "fontWeight": "700", "fontSize": "14px"}},
        "series": values,
        "labels": labels,
        "colors": colors,
        "legend": {"position": "bottom", "fontFamily": "Inter,sans-serif", "fontSize": "12px"},
        "dataLabels": {"enabled": True, "style": {"fontSize": "11px"}},
        "stroke": {"width": 2},
        "plotOptions": {"pie": {"donut": {"size": "55%"}}},
        "tooltip": {"theme": "light"},
    }
    return (f'<script src="{CDN}"></script>'
            f'<div id="c{uid}"></div>'
            f'<script>new ApexCharts(document.getElementById("c{uid}"),{json.dumps(cfg)}).render();</script>')


def apex_grouped_bar(categories, series_list, title, height=350):
    uid = _uid(title, categories)
    series = [{"name": s["name"], "data": [float(v) for v in s["data"]], "color": s.get("color", "#008080")}
              for s in series_list]
    cfg = {
        "chart": {
            "type": "bar", "height": height, "background": "#fff",
            "fontFamily": "Inter,sans-serif", "toolbar": {"show": False},
            "animations": {"enabled": True, "speed": 500},
        },
        "title": {"text": title, "style": {"color": "#008080", "fontWeight": "700", "fontSize": "14px"}},
        "series": series,
        "xaxis": {"categories": categories, "labels": {"style": {"colors": "#666", "fontSize": "12px"}}},
        "yaxis": {"labels": {"style": {"colors": "#888", "fontSize": "11px"}}},
        "grid":  {"borderColor": "#e8f4f4", "strokeDashArray": 4},
        "dataLabels": {"enabled": False},
        "plotOptions": {"bar": {"borderRadius": 4, "columnWidth": "55%"}},
        "legend": {"position": "top", "fontFamily": "Inter,sans-serif", "fontSize": "12px"},
        "tooltip": {"theme": "light", "shared": True},
    }
    return (f'<script src="{CDN}"></script>'
            f'<div id="c{uid}"></div>'
            f'<script>new ApexCharts(document.getElementById("c{uid}"),{json.dumps(cfg)}).render();</script>')


def apex_radar(series_list, categories, title, height=350):
    uid = _uid(title, categories)
    series = [{"name": s["name"], "data": s["data"]} for s in series_list]
    colors = [s.get("color", "#008080") for s in series_list]
    cfg = {
        "chart": {
            "type": "radar", "height": height, "background": "#fff",
            "fontFamily": "Inter,sans-serif", "toolbar": {"show": False},
        },
        "title": {"text": title, "style": {"color": "#008080", "fontWeight": "700", "fontSize": "14px"}},
        "series": series, "colors": colors,
        "xaxis": {"categories": categories},
        "grid": {"borderColor": "#e8f4f4"},
    }
    return (f'<script src="{CDN}"></script>'
            f'<div id="c{uid}"></div>'
            f'<script>new ApexCharts(document.getElementById("c{uid}"),{json.dumps(cfg)}).render();</script>')


def apex_gauge(value, label, color, height=200):
    uid = _uid(label, value)
    cfg = {
        "chart": {
            "type": "radialBar", "height": height, "background": "#fff",
            "fontFamily": "Inter,sans-serif", "toolbar": {"show": False},
        },
        "series": [round(float(value), 1)],
        "colors": [color],
        "plotOptions": {
            "radialBar": {
                "hollow": {"size": "60%"},
                "dataLabels": {
                    "name":  {"show": True,  "offsetY": 20,  "color": "#555", "fontSize": "11px"},
                    "value": {"show": True,  "offsetY": -10, "color": "#222",
                              "fontSize": "18px", "fontWeight": "700"},
                },
            }
        },
        "labels": [label],
    }
    return (f'<script src="{CDN}"></script>'
            f'<div id="c{uid}"></div>'
            f'<script>new ApexCharts(document.getElementById("c{uid}"),{json.dumps(cfg)}).render();</script>')