import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
matplotlib.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'KaiTi']
matplotlib.rcParams['axes.unicode_minus'] = False
import seaborn as sns
from data_loader import SubwayDataLoader


class NetworkTopologyAnalyzer:
    def __init__(self, data_loader=None):
        self.data_loader = data_loader or SubwayDataLoader()
        self.metrics_df = None
        
    def analyze_all_cities(self):
        """分析所有城市的地铁网络拓扑"""
        cities = self.data_loader.get_cities()
        all_metrics = []
        
        for city in cities:
            metrics = self.data_loader.calculate_network_metrics(city)
            if metrics:
                all_metrics.append(metrics)
        
        self.metrics_df = pd.DataFrame(all_metrics)
        return self.metrics_df
    
    def get_metrics_summary(self):
        """获取网络指标汇总表"""
        if self.metrics_df is None:
            self.analyze_all_cities()
        
        display_df = self.metrics_df[[
            'city', 'num_stations', 'num_lines', 'num_transfers',
            'network_density', 'avg_shortest_path', 'diameter',
            'avg_degree', 'avg_clustering'
        ]].copy()
        
        display_df = display_df.rename(columns={
            'city': '城市',
            'num_stations': '站点数',
            'num_lines': '线路数',
            'num_transfers': '换乘站数',
            'network_density': '网络密度',
            'avg_shortest_path': '平均最短路径',
            'diameter': '网络直径',
            'avg_degree': '平均度',
            'avg_clustering': '平均聚类系数'
        })
        
        return display_df
    
    def get_key_hubs_by_city(self, city):
        """获取指定城市的关键枢纽站点"""
        if self.metrics_df is None:
            self.analyze_all_cities()
        
        city_row = self.metrics_df[self.metrics_df['city'] == city]
        if len(city_row) == 0:
            return None
        
        key_hubs = city_row.iloc[0]['key_hubs']
        transfer_stations = city_row.iloc[0]['transfer_stations']
        
        hubs_df = pd.DataFrame(key_hubs, columns=['站点', '介数中心性'])
        hubs_df['是否换乘站'] = hubs_df['站点'].isin(transfer_stations)
        
        return hubs_df
    
    def plot_city_comparison(self, metric='num_stations', title=None, top_n=15):
        """绘制城市对比柱状图"""
        if self.metrics_df is None:
            self.analyze_all_cities()
        
        metric_names = {
            'num_stations': '站点数',
            'num_lines': '线路数',
            'num_transfers': '换乘站数',
            'network_density': '网络密度',
            'avg_shortest_path': '平均最短路径',
            'diameter': '网络直径'
        }
        
        display_title = title or f'各城市{metric_names.get(metric, metric)}对比'
        
        sorted_df = self.metrics_df.sort_values(by=metric, ascending=False).head(top_n)
        
        plt.figure(figsize=(12, 6))
        bars = plt.bar(sorted_df['city'], sorted_df[metric], color='steelblue')
        
        for bar in bars:
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2., height,
                    f'{height:.2f}' if isinstance(height, float) else f'{height}',
                    ha='center', va='bottom')
        
        plt.title(display_title, fontsize=14, fontweight='bold')
        plt.xlabel('城市', fontsize=12)
        plt.ylabel(metric_names.get(metric, metric), fontsize=12)
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        
        return plt.gcf()
    
    def plot_transfer_station_distribution(self):
        """绘制换乘站数量分布"""
        if self.metrics_df is None:
            self.analyze_all_cities()
        
        fig, axes = plt.subplots(1, 2, figsize=(14, 5))
        
        sorted_df = self.metrics_df.sort_values(by='num_transfers', ascending=False).head(10)
        
        axes[0].bar(sorted_df['city'], sorted_df['num_transfers'], color='coral')
        axes[0].set_title('各城市换乘站数量排名', fontsize=12, fontweight='bold')
        axes[0].set_xlabel('城市')
        axes[0].set_ylabel('换乘站数量')
        axes[0].tick_params(axis='x', rotation=45)
        
        for i, v in enumerate(sorted_df['num_transfers']):
            axes[0].text(i, v, str(v), ha='center', va='bottom')
        
        transfer_ratio = self.metrics_df['num_transfers'] / self.metrics_df['num_stations'] * 100
        ratio_df = pd.DataFrame({
            'city': self.metrics_df['city'],
            'ratio': transfer_ratio
        }).sort_values(by='ratio', ascending=False).head(10)
        
        axes[1].bar(ratio_df['city'], ratio_df['ratio'], color='lightgreen')
        axes[1].set_title('各城市换乘站占比排名(%)', fontsize=12, fontweight='bold')
        axes[1].set_xlabel('城市')
        axes[1].set_ylabel('换乘站占比(%)')
        axes[1].tick_params(axis='x', rotation=45)
        
        for i, v in enumerate(ratio_df['ratio']):
            axes[1].text(i, v, f'{v:.1f}%', ha='center', va='bottom')
        
        plt.tight_layout()
        
        return fig
    
    def plot_network_metrics_correlation(self):
        """绘制网络指标相关性热力图"""
        if self.metrics_df is None:
            self.analyze_all_cities()
        
        numeric_cols = ['num_stations', 'num_lines', 'num_transfers', 
                       'network_density', 'avg_shortest_path', 'diameter',
                       'avg_degree', 'avg_clustering']
        corr_df = self.metrics_df[numeric_cols].corr()
        
        plt.figure(figsize=(10, 8))
        sns.heatmap(corr_df, annot=True, cmap='coolwarm', center=0,
                   square=True, linewidths=0.5)
        plt.title('网络拓扑指标相关性热力图', fontsize=14, fontweight='bold')
        plt.tight_layout()
        
        return plt.gcf()
    
    def print_analysis_report(self, city=None):
        """打印分析报告"""
        if self.metrics_df is None:
            self.analyze_all_cities()
        
        print("=" * 80)
        print("地铁网络拓扑分析报告")
        print("=" * 80)
        
        if city:
            city_metrics = self.metrics_df[self.metrics_df['city'] == city]
            if len(city_metrics) > 0:
                m = city_metrics.iloc[0]
                print(f"\n【{city}地铁网络分析】")
                print(f"  - 站点总数: {m['num_stations']}")
                print(f"  - 线路总数: {m['num_lines']}")
                print(f"  - 换乘站数量: {m['num_transfers']}")
                print(f"  - 网络密度: {m['network_density']:.4f}")
                print(f"  - 平均最短路径: {m['avg_shortest_path']:.2f}")
                print(f"  - 网络直径: {m['diameter']}")
                print(f"  - 平均度: {m['avg_degree']:.2f}")
                print(f"  - 平均聚类系数: {m['avg_clustering']:.4f}")
                
                print(f"\n  【关键枢纽站点（按介数中心性）】")
                hubs_df = self.get_key_hubs_by_city(city)
                if hubs_df is not None:
                    for idx, row in hubs_df.iterrows():
                        transfer_mark = "★" if row['是否换乘站'] else ""
                        print(f"    {idx+1}. {row['站点']} (介数中心性: {row['介数中心性']:.4f}) {transfer_mark}")
            else:
                print(f"\n未找到城市: {city}")
        else:
            print("\n【各城市网络指标汇总】")
            print(self.get_metrics_summary().to_string(index=False))
            
            print("\n【换乘站数量统计】")
            total_transfers = self.metrics_df['num_transfers'].sum()
            total_stations = self.metrics_df['num_stations'].sum()
            print(f"  全国总换乘站数: {total_transfers}")
            print(f"  全国总站点数: {total_stations}")
            print(f"  换乘站占比: {total_transfers/total_stations*100:.2f}%")
        
        print("\n" + "=" * 80)
