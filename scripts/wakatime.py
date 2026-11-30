
import json
import os
import urllib.request
from xml.sax.saxutils import escape

TOKEN = os.environ["WAKATIME_API_KEY"]

url = "https://api.wakatime.com/api/v1/users/current/insights/languages/all_time"

req = urllib.request.Request(url, headers={"Authorization": f"Bearer {TOKEN}"})

with urllib.request.urlopen(req) as response: result = json.loads(response.read())

languages = result["data"].get("languages", [])

# Убираем Other и языки без времени
languages = [
    lang for lang in languages
    if lang["name"].lower() != "other"
    and lang.get("total_seconds", 0) > 0
]

languages.sort(key=lambda lang: lang["total_seconds"], reverse=True)

total = sum(lang["total_seconds"] for lang in languages)

colors = {
    "C++": "#f34b7d",
    "Python": "#3572A5",
    "JavaScript": "#f1e05a",
    "TypeScript": "#3178c6",
    "Rust": "#dea584",
    "C": "#555555",
    "Java": "#b07219",
    "Go": "#00ADD8",
    "HTML": "#e34c26",
    "CSS": "#563d7c",
}

rows = []

for lang in languages:
    name = escape(lang["name"])
    seconds = lang["total_seconds"]
    hours = seconds / 3600
    percent = seconds / total * 100 if total else 0
    color = colors.get(lang["name"], "#8b949e")

    rows.append(f"""
      <text x="20" y="{len(rows)*58+35}"
          fill="#c9d1d9" font-size="14">{name}</text>
      <text x="480" y="{len(rows)*58+35}"
          fill="#c9d1d9" font-size="14"
          text-anchor="end">{hours:.1f}h · {percent:.1f}%</text>
      <rect x="20" y="{len(rows)*58+45}"
          width="460" height="9" rx="4.5"
          fill="#30363d"/>
      <rect x="20" y="{len(rows)*58+45}"
          width="{460*percent/100:.2f}" height="9"
          rx="4.5" fill="{color}"/>
    """)

height = max(100, len(rows) * 58 + 30)

svg = f"""
<svg xmlns="http://www.w3.org/2000/svg"
     width="500" height="{height}" viewBox="0 0 500 {height}">
  <rect width="500" height="{height}" rx="12"
        fill="#0d1117"/>
  <text x="20" y="25" fill="#ffffff"
        font-size="15" font-weight="bold">
    WakaTime · All Time
  </text>
  {''.join(rows)}
</svg>
"""

os.makedirs("assets", exist_ok=True)

with open("assets/wakatime.svg", "w", encoding="utf-8") as file:
    file.write(svg)
