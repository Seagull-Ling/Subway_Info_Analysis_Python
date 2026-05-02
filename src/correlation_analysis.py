import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
matplotlib.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'KaiTi']
matplotlib.rcParams['axes.unicode_minus'] = False
import seaborn as sns
import numpy as np
from scipy import stats
from data_loader import SubwayDataLoader, CityIndicatorLoader
from network_analysis import NetworkTopologyAnalyzer


class CorrelationAnalyzer:
    def __init__(self, subway_loader=None, indicator_loader=None):
        self.subway_loader = subway_loader or SubwayDataLoader()
        self.indicator_loader = indicator_loader or CityIndicatorLoader()
        self.merged_df = None
        self.network_metrics = None
        
    def load_and_merge_data(self):
        """加载并合并地铁数据和城市指标数据"""
        print("正在加载数据...")
        
        network_analyzer = NetworkTopologyAnalyzer(self.subway_loader)
        self.network_metrics = network_analyzer.analyze_all_cities()
        
        city_indicators = self.indicator_loader.load_or_generate()
        
        subway_summary = self.network_metrics[['city', 'num_stations', 'num_lines', 
                                                'num_transfers', 'network_density',
                                                'avg_shortest_path', 'diameter']].copy()
        subway_summary = subway_summary.rename(columns={
            'city': '城市',
            'num_stations': '站点数',
            'num_lines': '线路数',
            'num_transfers': '换乘站数',
            'network_density': '网络密度',
            'avg_shortest_path': '平均最短路径',
            'diameter': '网络直径'
        })
        
        self.merged_df = pd.merge(
            subway_summary,
            city_indicators,
            left_on='城市',
            right_on='city',
            how='inner'
        )
        
        self.merged_df = self.merged_df.drop(columns=['city'])
        self.merged_df['换乘站占比'] = self.merged_df['换乘站数'] / self.merged_df['站点数'] * 100
        
        print(f"成功合并 {len(self.merged_df)} 个城市的数据")
        return self.merged_df
    
    def calculate_correlations(self):
        """计算相关性系数"""
        if self.merged_df is None:
            self.load_and_merge_data()
        
        metro_cols = ['站点数', '线路数', '换乘站数', '网络密度', '换乘站占比']
        city_cols = ['population', 'gdp', 'built_up_area', 'population_density']
        
        city_col_names = {
            'population': '人口(万)',
            'gdp': 'GDP(亿元)',
            'built_up_area': '建成区面积(平方公里)',
            'population_density': '人口密度(人/平方公里)'
        }
        
        correlation_results = {}
        
        for metro_col in metro_cols:
            correlation_results[metro_col] = {}
            for city_col in city_cols:
                valid_data = self.merged_df[[metro_col, city_col]].dropna()
                
                if len(valid_data) > 2:
                    corr, p_value = stats.pearsonr(valid_data[metro_col], valid_data[city_col])
                    correlation_results[metro_col][city_col_names[city_col]] = {
                        'correlation': round(corr, 4),
                        'p_value': round(p_value, 4),
                        'significant': p_value < 0.05
                    }
        
        return correlation_results
    
    def plot_correlation_heatmap(self):
        """绘制相关性热力图"""
        if self.merged_df is None:
            self.load_and_merge_data()
        
        plot_df = self.merged_df.copy()
        plot_df = plot_df.rename(columns={
            'population': '人口(万)',
            'gdp': 'GDP(亿元)',
            'built_up_area': '建成区面积(平方公里)',
            'population_density': '人口密度(人/平方公里)'
        })
        
        numeric_cols = ['站点数', '线路数', '换乘站数', '网络密度', '换乘站占比',
                       '人口(万)', 'GDP(亿元)', '建成区面积(平方公里)', '人口密度(人/平方公里)']
        
        corr_matrix = plot_df[numeric_cols].corr()
        
        plt.figure(figsize=(12, 10))
        mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
        sns.heatmap(corr_matrix, mask=mask, annot=True, cmap='RdBu_r', 
                   center=0, square=True, linewidths=0.5, fmt='.2f',
                   annot_kws={'size': 10})
        plt.title('地铁网络指标与城市指标相关性热力图', fontsize=14, fontweight='bold')
        plt.tight_layout()
        
        return plt.gcf()
    
    def plot_pairwise_relations(self, top_n=6):
        """绘制地铁指标与城市指标的散点图矩阵"""
        if self.merged_df is None:
            self.load_and_merge_data()
        
        plot_df = self.merged_df.copy()
        plot_df = plot_df.rename(columns={
            'population': '人口(万)',
            'gdp': 'GDP(亿元)',
            'built_up_area': '建成区面积',
            'population_density': '人口密度'
        })
        
        key_cols = ['站点数', '线路数', '换乘站数', '人口(万)', 'GDP(亿元)', '建成区面积']
        
        g = sns.pairplot(plot_df[key_cols], kind='reg', plot_kws={'scatter_kws': {'s': 50, 'alpha': 0.7}})
        g.fig.suptitle('地铁网络与城市指标关系散点图矩阵', y=1.02, fontsize=14, fontweight='bold')
        
        return g.fig
    
    def plot_key_correlations(self):
        """绘制关键相关性散点图"""
        if self.merged_df is None:
            self.load_and_merge_data()
        
        fig, axes = plt.subplots(2, 3, figsize=(16, 10))
        axes = axes.flatten()
        
        plot_pairs = [
            ('站点数', 'gdp', '站点数 vs GDP(亿元)'),
            ('站点数', 'population', '站点数 vs 人口(万)'),
            ('线路数', 'gdp', '线路数 vs GDP(亿元)'),
            ('线路数', 'built_up_area', '线路数 vs 建成区面积(平方公里)'),
            ('换乘站数', 'population', '换乘站数 vs 人口(万)'),
            ('网络密度', 'population_density', '网络密度 vs 人口密度(人/平方公里)')
        ]
        
        colors = ['#e74c3c', '#3498db', '#2ecc71', '#f39c12', '#9b59b6', '#1abc9c']
        
        for i, (x_col, y_col, title) in enumerate(plot_pairs):
            ax = axes[i]
            
            valid_data = self.merged_df[[x_col, y_col, '城市']].dropna()
            
            sns.regplot(data=valid_data, x=x_col, y=y_col, ax=ax, 
                       scatter_kws={'s': 100, 'alpha': 0.6, 'color': colors[i]},
                       line_kws={'color': 'red', 'linestyle': '--'})
            
            for idx, row in valid_data.iterrows():
                ax.annotate(row['城市'], (row[x_col], row[y_col]), 
                           fontsize=8, alpha=0.7)
            
            corr, p_value = stats.pearsonr(valid_data[x_col], valid_data[y_col])
            sig_text = '***' if p_value < 0.001 else ('**' if p_value < 0.01 else ('*' if p_value < 0.05 else ''))
            
            ax.set_title(f'{title}\nr={corr:.3f} {sig_text}', fontsize=11)
            ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        return fig
    
    def print_analysis_report(self):
        """打印关联分析报告"""
        print("=" * 80)
        print("轨道交通与城市指标关联分析报告")
        print("=" * 80)
        
        if self.merged_df is None:
            self.load_and_merge_data()
        
        print("\n【数据概览】")
        print(f"  分析城市数量: {len(self.merged_df)}")
        print(f"\n  城市指标描述统计:")
        city_stats = self.merged_df[['population', 'gdp', 'built_up_area', 'population_density']].describe()
        city_stats = city_stats.rename(index={
            'population': '人口(万)',
            'gdp': 'GDP(亿元)',
            'built_up_area': '建成区面积(平方公里)',
            'population_density': '人口密度(人/平方公里)'
        })
        print(city_stats.round(2))
        
        print("\n" + "-" * 80)
        print("\n【相关性分析结果】")
        
        correlations = self.calculate_correlations()
        
        for metro_col, city_corrs in correlations.items():
            print(f"\n  ▶ {metro_col} 与城市指标的相关性:")
            for city_col, result in city_corrs.items():
                sig_mark = '***' if result['significant'] else ''
                print(f"    {city_col}: r = {result['correlation']:.4f}, p = {result['p_value']:.4f} {sig_mark}")
        
        print("\n" + "-" * 80)
        print("\n【相关性强度说明】")
        print("  |r| ≥ 0.8: 强相关")
        print("  0.5 ≤ |r| < 0.8: 中等相关")
        print("  0.3 ≤ |r| < 0.5: 弱相关")
        print("  |r| < 0.3: 几乎无相关")
        print("  ***: p < 0.001, **: p < 0.01, *: p < 0.05 (统计显著性)")
        
        print("\n" + "=" * 80)
    
    def export_results(self, output_path='correlation_results.csv'):
        """导出分析结果"""
        if self.merged_df is None:
            self.load_and_merge_data()
        
        export_df = self.merged_df.copy()
        export_df = export_df.rename(columns={
            'population': '人口(万)',
            'gdp': 'GDP(亿元)',
            'built_up_area': '建成区面积(平方公里)',
            'population_density': '人口密度(人/平方公里)'
        })
        
        export_df.to_csv(output_path, index=False, encoding='utf-8-sig')
        print(f"结果已导出至: {output_path}")
        
        return output_path
