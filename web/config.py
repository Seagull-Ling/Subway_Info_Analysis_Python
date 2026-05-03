import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
RES_DIR = BASE_DIR / "res"
SRC_DIR = BASE_DIR / "src"
WEB_DIR = BASE_DIR / "web"
STATIC_DIR = WEB_DIR / "static"
TEMPLATES_DIR = WEB_DIR / "templates"
GENERATED_DIR = WEB_DIR / "generated"

for d in [STATIC_DIR, TEMPLATES_DIR, GENERATED_DIR]:
    d.mkdir(parents=True, exist_ok=True)

SUBWAY_CSV = RES_DIR / "subway.csv"
UNIVERSITY_CSV = SRC_DIR / "university.csv"
DB_PATH = RES_DIR / "city_line.db"

CHINA_CITIES = {
    "北京": {"lat": 39.9042, "lng": 116.4074, "lines": [], "stations": []},
    "上海": {"lat": 31.2304, "lng": 121.4737, "lines": [], "stations": []},
    "广州": {"lat": 23.1291, "lng": 113.2644, "lines": [], "stations": []},
    "深圳": {"lat": 22.5431, "lng": 114.0579, "lines": [], "stations": []},
    "武汉": {"lat": 30.5928, "lng": 114.3055, "lines": [], "stations": []},
    "成都": {"lat": 30.5728, "lng": 104.0668, "lines": [], "stations": []},
    "重庆": {"lat": 29.4316, "lng": 106.9123, "lines": [], "stations": []},
    "南京": {"lat": 32.0603, "lng": 118.7969, "lines": [], "stations": []},
    "西安": {"lat": 34.3416, "lng": 108.9398, "lines": [], "stations": []},
    "天津": {"lat": 39.0842, "lng": 117.2009, "lines": [], "stations": []},
    "苏州": {"lat": 31.2989, "lng": 120.5853, "lines": [], "stations": []},
    "杭州": {"lat": 30.2741, "lng": 120.1551, "lines": [], "stations": []},
    "郑州": {"lat": 34.7466, "lng": 113.6254, "lines": [], "stations": []},
    "长沙": {"lat": 28.2282, "lng": 112.9388, "lines": [], "stations": []},
    "沈阳": {"lat": 41.8057, "lng": 123.4315, "lines": [], "stations": []},
    "青岛": {"lat": 36.0671, "lng": 120.3826, "lines": [], "stations": []},
    "大连": {"lat": 38.9140, "lng": 121.6147, "lines": [], "stations": []},
    "长春": {"lat": 43.8171, "lng": 125.3235, "lines": [], "stations": []},
    "哈尔滨": {"lat": 45.8038, "lng": 126.5350, "lines": [], "stations": []},
    "济南": {"lat": 36.6512, "lng": 117.1201, "lines": [], "stations": []},
    "福州": {"lat": 26.0745, "lng": 119.2965, "lines": [], "stations": []},
    "厦门": {"lat": 24.4798, "lng": 118.0894, "lines": [], "stations": []},
    "合肥": {"lat": 31.8206, "lng": 117.2272, "lines": [], "stations": []},
    "南昌": {"lat": 28.6820, "lng": 115.8579, "lines": [], "stations": []},
    "南宁": {"lat": 22.8170, "lng": 108.3665, "lines": [], "stations": []},
    "昆明": {"lat": 25.0389, "lng": 102.7183, "lines": [], "stations": []},
    "贵阳": {"lat": 26.6470, "lng": 106.6302, "lines": [], "stations": []},
    "石家庄": {"lat": 38.0428, "lng": 114.5149, "lines": [], "stations": []},
    "太原": {"lat": 37.8706, "lng": 112.5489, "lines": [], "stations": []},
    "兰州": {"lat": 36.0611, "lng": 103.8343, "lines": [], "stations": []},
    "乌鲁木齐": {"lat": 43.8256, "lng": 87.6168, "lines": [], "stations": []},
    "呼和浩特": {"lat": 40.8414, "lng": 111.7519, "lines": [], "stations": []},
    "包头": {"lat": 40.6522, "lng": 109.8358, "lines": [], "stations": []},
    "洛阳": {"lat": 34.6197, "lng": 112.4540, "lines": [], "stations": []},
    "常州": {"lat": 31.8107, "lng": 119.9739, "lines": [], "stations": []},
    "无锡": {"lat": 31.4912, "lng": 120.3119, "lines": [], "stations": []},
    "宁波": {"lat": 29.8683, "lng": 121.5440, "lines": [], "stations": []},
    "温州": {"lat": 27.9944, "lng": 120.6994, "lines": [], "stations": []},
    "佛山": {"lat": 23.0214, "lng": 113.1213, "lines": [], "stations": []},
    "东莞": {"lat": 23.0207, "lng": 113.7518, "lines": [], "stations": []},
    "惠州": {"lat": 23.1107, "lng": 114.4125, "lines": [], "stations": []},
    "珠海": {"lat": 22.2707, "lng": 113.5767, "lines": [], "stations": []},
    "中山": {"lat": 22.5176, "lng": 113.3927, "lines": [], "stations": []},
}

LINE_COLORS = [
    "#e6194b", "#3cb44b", "#ffe119", "#4363d8", "#f58231",
    "#911eb4", "#46f0f0", "#f032e6", "#bcf60c", "#fabebe",
    "#008080", "#e6beff", "#9a6324", "#fffac8", "#800000",
    "#aaffc3", "#808000", "#ffd8b1", "#000075", "#808080",
    "#000000",
]
