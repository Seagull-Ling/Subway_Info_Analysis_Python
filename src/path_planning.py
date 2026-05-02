import networkx as nx
from collections import deque
from data_loader import SubwayDataLoader


class PathPlanner:
    def __init__(self, data_loader=None):
        self.data_loader = data_loader or SubwayDataLoader()
        self.current_city = None
        self.G = None
        
    def set_city(self, city):
        """设置当前城市"""
        if city != self.current_city:
            self.current_city = city
            self.G = self.data_loader.get_network(city)
        return self.G is not None and len(self.G.nodes()) > 0
    
    def get_available_cities(self):
        """获取可用城市列表"""
        return self.data_loader.get_cities()
    
    def get_available_stations(self):
        """获取当前城市的所有站点"""
        if self.G is None:
            return []
        return list(self.G.nodes())
    
    def find_shortest_path(self, start_station, end_station, city=None):
        """
        查找最短路径
        返回: {'path': 站点列表, 'transfers': 换乘信息, 'distance': 站数, 'transfer_count': 换乘次数}
        """
        if city:
            self.set_city(city)
        
        if self.G is None:
            return {'error': '城市网络未初始化'}
        
        if start_station not in self.G.nodes():
            return {'error': f'起点站 {start_station} 不存在'}
        
        if end_station not in self.G.nodes():
            return {'error': f'终点站 {end_station} 不存在'}
        
        if start_station == end_station:
            return {'error': '起点和终点相同'}
        
        try:
            path = nx.shortest_path(self.G, start_station, end_station, weight='weight')
            distance = nx.shortest_path_length(self.G, start_station, end_station, weight='weight')
        except nx.NetworkXNoPath:
            return {'error': '无法找到连通路径'}
        
        transfers = self._analyze_transfers(path)
        
        return {
            'path': path,
            'transfers': transfers,
            'distance': distance,
            'transfer_count': len([t for t in transfers if t['type'] == 'transfer']),
            'success': True
        }
    
    def _analyze_transfers(self, path):
        """分析路径中的换乘情况"""
        transfers = []
        if len(path) < 2:
            return transfers
        
        current_lines = set(self.G.nodes[path[0]]['lines'])
        current_line = list(current_lines)[0] if current_lines else None
        
        for i in range(1, len(path)):
            prev_station = path[i-1]
            curr_station = path[i]
            
            edge_data = self.G.get_edge_data(prev_station, curr_station)
            edge_line = edge_data.get('line') if edge_data else None
            
            prev_lines = set(self.G.nodes[prev_station]['lines'])
            curr_lines = set(self.G.nodes[curr_station]['lines'])
            
            common_lines = prev_lines & curr_lines
            
            if edge_line:
                current_line = edge_line
            elif common_lines:
                if current_line not in common_lines:
                    new_line = next(iter(common_lines - {current_line}), None)
                    if new_line:
                        transfers.append({
                            'type': 'transfer',
                            'station': prev_station,
                            'from_line': current_line,
                            'to_line': new_line
                        })
                        current_line = new_line
            else:
                new_lines = curr_lines - prev_lines
                if new_lines:
                    new_line = next(iter(new_lines))
                    transfers.append({
                        'type': 'transfer',
                        'station': prev_station,
                        'from_line': current_line,
                        'to_line': new_line
                    })
                    current_line = new_line
            
            transfers.append({
                'type': 'ride',
                'from': prev_station,
                'to': curr_station,
                'line': current_line
            })
        
        return transfers
    
    def find_all_shortest_paths(self, start_station, end_station, city=None):
        """查找所有最短路径"""
        if city:
            self.set_city(city)
        
        if self.G is None:
            return {'error': '城市网络未初始化'}
        
        if start_station not in self.G.nodes():
            return {'error': f'起点站 {start_station} 不存在'}
        
        if end_station not in self.G.nodes():
            return {'error': f'终点站 {end_station} 不存在'}
        
        try:
            paths = list(nx.all_shortest_paths(self.G, start_station, end_station, weight='weight'))
            distance = nx.shortest_path_length(self.G, start_station, end_station, weight='weight')
            
            paths_with_transfers = []
            for path in paths:
                transfers = self._analyze_transfers(path)
                transfer_count = len([t for t in transfers if t['type'] == 'transfer'])
                paths_with_transfers.append({
                    'path': path,
                    'transfers': transfers,
                    'transfer_count': transfer_count
                })
            
            paths_with_transfers.sort(key=lambda x: x['transfer_count'])
            
            return {
                'paths': paths_with_transfers,
                'distance': distance,
                'success': True
            }
        except nx.NetworkXNoPath:
            return {'error': '无法找到连通路径'}
    
    def format_path_result(self, result):
        """格式化路径结果为可读文本"""
        if not result.get('success'):
            return f"错误: {result.get('error', '未知错误')}"
        
        path = result['path']
        transfers = result['transfers']
        transfer_count = result['transfer_count']
        distance = result['distance']
        
        lines_used = set()
        output = []
        output.append(f"从 {path[0]} 到 {path[-1]}")
        output.append(f"共 {distance} 站，换乘 {transfer_count} 次\n")
        
        current_segment = []
        current_line = None
        
        for transfer in transfers:
            if transfer['type'] == 'transfer':
                if current_segment:
                    output.append(f"  乘坐 {current_line}，从 {current_segment[0]} 到 {current_segment[-1]}，共 {len(current_segment)} 站")
                output.append(f"  ↓ 在 {transfer['station']} 换乘，从 {transfer['from_line']} 到 {transfer['to_line']}")
                current_segment = []
                current_line = transfer['to_line']
                lines_used.add(transfer['from_line'])
                lines_used.add(transfer['to_line'])
            elif transfer['type'] == 'ride':
                if not current_segment:
                    current_segment.append(transfer['from'])
                current_segment.append(transfer['to'])
                current_line = transfer['line']
                lines_used.add(transfer['line'])
        
        if current_segment:
            output.append(f"  乘坐 {current_line}，从 {current_segment[0]} 到 {current_segment[-1]}，共 {len(current_segment)} 站")
        
        output.append(f"\n使用线路: {', '.join(lines_used)}")
        
        return '\n'.join(output)
    
    def get_station_info(self, station_name, city=None):
        """获取站点信息"""
        if city:
            self.set_city(city)
        
        if self.G is None or station_name not in self.G.nodes():
            return None
        
        node_data = self.G.nodes[station_name]
        neighbors = list(self.G.neighbors(station_name))
        
        return {
            'station': station_name,
            'lines': node_data.get('lines', []),
            'is_transfer': node_data.get('is_transfer', False),
            'connected_stations': neighbors,
            'degree': len(neighbors)
        }
    
    def print_path_demo(self):
        """打印路径规划演示"""
        print("=" * 80)
        print("地铁出行路径规划功能演示")
        print("=" * 80)
        
        cities = self.get_available_cities()
        if not cities:
            print("没有可用的城市数据")
            return
        
        print(f"\n可用城市: {', '.join(cities[:10])}...")
        
        for city in ['北京', '上海', '广州']:
            if city not in cities:
                continue
            
            print(f"\n{'='*60}")
            print(f"【{city}地铁路径规划演示】")
            print(f"{'='*60}")
            
            self.set_city(city)
            stations = self.get_available_stations()
            
            if len(stations) < 2:
                continue
            
            start = stations[0]
            end = stations[min(5, len(stations)-1)] if len(stations) > 5 else stations[-1]
            
            print(f"\n测试路径: {start} → {end}")
            print("-" * 60)
            
            result = self.find_shortest_path(start, end)
            print(self.format_path_result(result))
            
            print(f"\n详细站点序列: {' → '.join(result.get('path', []))}")
            
            print(f"\n【{start}站点信息】")
            station_info = self.get_station_info(start)
            if station_info:
                print(f"  所属线路: {', '.join(station_info['lines'])}")
                print(f"  是否换乘站: {'是' if station_info['is_transfer'] else '否'}")
                print(f"  连接站点: {', '.join(station_info['connected_stations'])}")
        
        print("\n" + "=" * 80)
