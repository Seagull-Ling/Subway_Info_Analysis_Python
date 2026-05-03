import pandas as pd
import numpy as np
import os
from typing import Dict, List, Optional, Tuple
from collections import defaultdict

from web.config import SUBWAY_CSV, UNIVERSITY_CSV, CHINA_CITIES, LINE_COLORS


class SubwayData:
    _instance = None
    _df = None
    _df_line = None
    _df_station = None
    _df_city = None
    _df_uni = None
    _cities_data = None
    _initialized = False

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
            cls._instance._load_data()
        return cls._instance

    def _load_data(self):
        if self._initialized:
            return

        try:
            self._df = pd.read_csv(SUBWAY_CSV, header=None, names=['city', 'line', 'station'], encoding='gbk')
        except Exception:
            self._df = pd.read_csv(SUBWAY_CSV, header=None, names=['city', 'line', 'station'], encoding='utf-8')

        self._df_line = self._df.groupby(['city', 'line']).count().reset_index()
        self._df_station = self._df.groupby(['city', 'station']).count().reset_index()
        self._df_city = self._df_line.groupby(['city']).count().reset_index().sort_values(by='line', ascending=False)

        try:
            self._df_uni = pd.read_csv(UNIVERSITY_CSV, header=None, names=['city', 'uni_count'], encoding='gbk')
        except Exception:
            self._df_uni = pd.read_csv(UNIVERSITY_CSV, header=None, names=['city', 'uni_count'], encoding='utf-8')

        self._build_cities_data()
        self._initialized = True

    def _build_cities_data(self):
        self._cities_data = {}

        all_cities = self._df['city'].unique()

        for city in all_cities:
            city_data = CHINA_CITIES.get(city, {
                "lat": 35.0 + np.random.uniform(-10, 10),
                "lng": 110.0 + np.random.uniform(-10, 10),
                "lines": [],
                "stations": []
            })

            city_df = self._df[self._df['city'] == city]
            lines = city_df['line'].unique().tolist()

            line_stations = {}
            for line in lines:
                line_df = city_df[city_df['line'] == line]
                line_stations[line] = line_df['station'].tolist()

            stations = city_df['station'].unique().tolist()

            self._cities_data[city] = {
                "lat": city_data["lat"],
                "lng": city_data["lng"],
                "lines": lines,
                "stations": stations,
                "line_stations": line_stations,
                "line_count": len(lines),
                "station_count": len(stations)
            }

    @property
    def df(self) -> pd.DataFrame:
        return self._df.copy()

    @property
    def df_line(self) -> pd.DataFrame:
        return self._df_line.copy()

    @property
    def df_station(self) -> pd.DataFrame:
        return self._df_station.copy()

    @property
    def df_city(self) -> pd.DataFrame:
        return self._df_city.copy()

    @property
    def df_uni(self) -> pd.DataFrame:
        return self._df_uni.copy()

    @property
    def cities_data(self) -> Dict:
        return self._cities_data.copy()

    def get_all_cities(self) -> List[str]:
        return sorted(self._df['city'].unique().tolist())

    def get_city_lines(self, city: str) -> List[str]:
        if city not in self._cities_data:
            return []
        return self._cities_data[city]["lines"]

    def get_line_stations(self, city: str, line: str) -> List[str]:
        if city not in self._cities_data:
            return []
        return self._cities_data[city]["line_stations"].get(line, [])

    def search_by_line(self, city: str, line: str) -> List[Dict]:
        result = self._df[(self._df['city'] == city) & (self._df['line'] == line)]
        return result.to_dict('records')

    def search_by_station(self, station: str) -> List[Dict]:
        result = self._df[self._df['station'].str.contains(station, na=False)]
        return result.to_dict('records')

    def get_city_info(self, city: str) -> Optional[Dict]:
        return self._cities_data.get(city)

    def get_transfer_stations(self) -> pd.DataFrame:
        df_transfer = self._df_station[self._df_station['line'] > 1]
        return df_transfer

    def get_city_summary(self) -> pd.DataFrame:
        city_stats = self._df_line.groupby('city').agg({
            'line': 'count',
            'station': 'sum'
        }).reset_index()
        city_stats.columns = ['city', 'line_count', 'total_stations']
        city_stats['unique_stations'] = self._df_station.groupby('city')['station'].count().values
        return city_stats.sort_values('line_count', ascending=False)

    def get_lines_most_stations(self, top_n: int = 10) -> pd.DataFrame:
        return self._df_line.sort_values('station', ascending=False).head(top_n)

    def get_stations_with_word(self, word: str) -> pd.DataFrame:
        return self._df_station[self._df_station['station'].str.contains(word, na=False)]


data = SubwayData.get_instance()
