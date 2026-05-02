import sqlite3
import pandas as pd
import networkx as nx
from collections import defaultdict


class SubwayDataLoader:
    def __init__(self, db_path=None, csv_path=None):
        self.db_path = db_path or r'd:\TREA\Subway_Info_Analysis_Python\res\city_line.db'
        self.csv_path = csv_path or r'd:\TREA\Subway_Info_Analysis_Python\res\subway.csv'
        self.df = None
        self.df_stations = None
        self.networks = {}
        
    def load_data(self):
        """加载地铁数据"""
        try:
            conn = sqlite3.connect(self.db_path)
            self.df = pd.read_sql_query("SELECT * FROM info", conn)
            conn.close()
            self.df.columns = ['city', 'line', 'station']
        except Exception as e:
            print(f"Failed to load from database: {e}")
            try:
                self.df = pd.read_csv(self.csv_path, header=None, 
                                     names=['city', 'line', 'station'], 
                                     encoding='gbk')
            except Exception as e2:
                print(f"Failed to load from CSV: {e2}")
                self.df = pd.DataFrame(columns=['city', 'line', 'station'])
        
        self.df_stations = self.df.groupby(['city', 'station']).agg({
            'line': lambda x: list(x.unique())
        }).reset_index()
        
        return self.df
    
    def get_cities(self):
        """获取所有城市列表"""
        return self.df['city'].unique().tolist()
    
    def get_lines_by_city(self, city):
        """获取指定城市的所有线路"""
        return self.df[self.df['city'] == city]['line'].unique().tolist()
    
    def get_stations_by_line(self, city, line):
        """获取指定城市指定线路的所有站点"""
        return self.df[(self.df['city'] == city) & (self.df['line'] == line)]['station'].tolist()
    
    def get_all_stations_by_city(self, city):
        """获取指定城市的所有站点（去重）"""
        return self.df_stations[self.df_stations['city'] == city]['station'].tolist()
    
    def get_transfer_stations(self, city):
        """获取指定城市的换乘站"""
        city_stations = self.df_stations[self.df_stations['city'] == city]
        transfer_stations = city_stations[city_stations['line'].apply(len) > 1]
        return transfer_stations[['station', 'line']].to_dict('records')
    
    def generate_network(self, city):
        """为指定城市生成地铁网络图"""
        G = nx.Graph()
        
        city_data = self.df[self.df['city'] == city]
        lines = city_data['line'].unique()
        
        for line in lines:
            line_stations = city_data[city_data['line'] == line]['station'].tolist()
            
            for i, station in enumerate(line_stations):
                if not G.has_node(station):
                    station_lines = self.df_stations[
                        (self.df_stations['city'] == city) & 
                        (self.df_stations['station'] == station)
                    ]['line'].iloc[0]
                    is_transfer = len(station_lines) > 1
                    G.add_node(station, lines=station_lines, is_transfer=is_transfer)
                
                if i > 0:
                    prev_station = line_stations[i-1]
                    if not G.has_edge(prev_station, station):
                        G.add_edge(prev_station, station, line=line, weight=1)
        
        self.networks[city] = G
        return G
    
    def get_network(self, city):
        """获取指定城市的地铁网络"""
        if city not in self.networks:
            self.generate_network(city)
        return self.networks.get(city)
    
    def calculate_network_metrics(self, city):
        """计算城市地铁网络的拓扑指标"""
        G = self.get_network(city)
        if G is None or len(G.nodes()) == 0:
            return None
        
        num_stations = len(G.nodes())
        num_edges = len(G.edges())
        
        transfer_stations = [n for n, attr in G.nodes(data=True) if attr.get('is_transfer', False)]
        num_transfers = len(transfer_stations)
        
        lines = self.get_lines_by_city(city)
        num_lines = len(lines)
        
        degrees = [d for n, d in G.degree()]
        avg_degree = sum(degrees) / len(degrees) if degrees else 0
        
        try:
            density = nx.density(G)
        except:
            density = 0
        
        try:
            if nx.is_connected(G):
                avg_shortest_path = nx.average_shortest_path_length(G)
                diameter = nx.diameter(G)
            else:
                largest_cc = max(nx.connected_components(G), key=len)
                subG = G.subgraph(largest_cc)
                avg_shortest_path = nx.average_shortest_path_length(subG)
                diameter = nx.diameter(subG)
        except:
            avg_shortest_path = 0
            diameter = 0
        
        try:
            betweenness = nx.betweenness_centrality(G)
            sorted_betweenness = sorted(betweenness.items(), key=lambda x: x[1], reverse=True)
            key_hubs = [(station, round(score, 4)) for station, score in sorted_betweenness[:10]]
        except:
            key_hubs = []
        
        try:
            clustering = nx.average_clustering(G)
        except:
            clustering = 0
        
        return {
            'city': city,
            'num_stations': num_stations,
            'num_lines': num_lines,
            'num_transfers': num_transfers,
            'num_edges': num_edges,
            'avg_degree': round(avg_degree, 2),
            'network_density': round(density, 4),
            'avg_shortest_path': round(avg_shortest_path, 2),
            'diameter': diameter,
            'avg_clustering': round(clustering, 4),
            'key_hubs': key_hubs,
            'transfer_stations': transfer_stations
        }


class CityIndicatorLoader:
    def __init__(self, data_path=None):
        self.data_path = data_path
        self.df = None
        
    def generate_sample_data(self):
        """生成城市指标样例数据"""
        data = {
            'city': [
                '北京', '上海', '广州', '深圳', '重庆', '天津', '武汉', '成都',
                '南京', '杭州', '西安', '郑州', '长沙', '沈阳', '青岛', '大连',
                '厦门', '苏州', '宁波', '无锡', '合肥', '福州', '南昌', '济南',
                '南宁', '昆明', '贵阳', '兰州', '太原', '哈尔滨', '长春', '石家庄',
                '呼和浩特', '乌鲁木齐', '东莞', '温州'
            ],
            'population': [
                2154, 2428, 1530, 1344, 3124, 1387, 1108, 1658,
                850, 1036, 1020, 1035, 815, 731, 950, 599,
                429, 1052, 783, 659, 819, 780, 560, 870,
                750, 695, 488, 379, 446, 988, 753, 1039,
                310, 355, 846, 730
            ],
            'gdp': [
                36102, 38700, 25367, 27670, 25003, 14104, 16908, 18025,
                14818, 16106, 9003, 11747, 11332, 6782, 12732, 7825,
                6384, 20718, 14153, 12370, 10045, 8753, 5745, 10531,
                4506, 6913, 4134, 3004, 4523, 4828, 5426, 6316,
                3003, 3135, 9482, 6871
            ],
            'built_up_area': [
                1469, 1238, 1300, 923, 1566, 1151, 885, 949,
                868, 802, 548, 589, 443, 563, 758, 505,
                397, 878, 515, 557, 460, 396, 358, 693,
                353, 450, 369, 340, 340, 460, 512, 436,
                260, 487, 1113, 275
            ],
            'population_density': [
                1312, 3826, 2059, 6733, 379, 1300, 1263, 1177,
                1261, 668, 971, 1411, 910, 547, 656, 497,
                2484, 1244, 980, 1411, 789, 698, 799, 888,
                307, 319, 287, 248, 645, 135, 674, 720,
                157, 24, 4394, 778
            ]
        }
        
        self.df = pd.DataFrame(data)
        return self.df
    
    def load_or_generate(self):
        """加载或生成城市指标数据"""
        if self.data_path:
            try:
                self.df = pd.read_csv(self.data_path, encoding='gbk')
                return self.df
            except:
                pass
        
        return self.generate_sample_data()
    
    def get_city_data(self, city):
        """获取指定城市的指标数据"""
        if self.df is None:
            return None
        result = self.df[self.df['city'] == city]
        return result.iloc[0].to_dict() if len(result) > 0 else None
