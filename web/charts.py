import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib
import pandas as pd
import numpy as np
import jieba
from collections import Counter
from pathlib import Path
from typing import Dict, List, Optional
import base64
from io import BytesIO

from web.config import GENERATED_DIR, SRC_DIR
from web.data_loader import data

plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'KaiTi', 'SimSun', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.dpi'] = 100


class ChartGenerator:
    @staticmethod
    def _fig_to_base64(fig):
        buf = BytesIO()
        fig.savefig(buf, format='png', bbox_inches='tight', facecolor='white')
        buf.seek(0)
        img_base64 = base64.b64encode(buf.getvalue()).decode('utf-8')
        plt.close(fig)
        return img_base64

    @staticmethod
    def city_lines_pie() -> str:
        df = data.df
        line_count = df['city'].value_counts()
        
        fig, ax = plt.subplots(figsize=(10, 7))
        wedges, texts, autotexts = ax.pie(
            line_count.values, 
            labels=line_count.index, 
            autopct='%1.1f%%',
            startangle=90
        )
        ax.set_title('各个城市的线路数量的饼状图分布', fontsize=14, fontweight='bold')
        ax.axis('equal')
        
        return ChartGenerator._fig_to_base64(fig)

    @staticmethod
    def city_stations_pie() -> str:
        df_station = data.df_station
        df1 = df_station.groupby(['city']).count().reset_index().sort_values(by='station', ascending=False)
        df1['city_label'] = df1['city'] + '(' + df1['station'].map(str) + '站)'
        
        fig, ax = plt.subplots(figsize=(10, 7))
        wedges, texts, autotexts = ax.pie(
            df1['station'], 
            labels=df1['city_label'], 
            autopct='%1.1f%%',
            startangle=90
        )
        ax.set_title('各个城市的站点数量的饼状图分布', fontsize=14, fontweight='bold')
        ax.axis('equal')
        
        return ChartGenerator._fig_to_base64(fig)

    @staticmethod
    def city_stations_scatter() -> str:
        df_station = data.df_station
        df1 = df_station.groupby(['city']).count().reset_index().sort_values(by='station', ascending=False)
        
        fig, ax = plt.subplots(figsize=(12, 7))
        scatter = ax.scatter(df1['city'], df1['station'], c=df1['station'], 
                             cmap='viridis', s=100, alpha=0.8, marker='*')
        ax.set_title('各个城市的站点数量的散点图分布', fontsize=14, fontweight='bold')
        ax.set_xlabel('城市')
        ax.set_ylabel('站点数量')
        ax.tick_params(axis='x', rotation=45)
        plt.colorbar(scatter, label='站点数量')
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        return ChartGenerator._fig_to_base64(fig)

    @staticmethod
    def top_lines_stations() -> str:
        df_line = data.df_line
        df_top = df_line.sort_values('station', ascending=False).head(12)
        labels = df_top['city'] + ' - ' + df_top['line']
        
        fig, ax = plt.subplots(figsize=(14, 7))
        bars = ax.bar(range(len(labels)), df_top['station'], color='steelblue')
        ax.set_title('各城市各线路的站点数量前12的变化', fontsize=14, fontweight='bold')
        ax.set_xlabel('线路')
        ax.set_ylabel('站点数量')
        ax.set_xticks(range(len(labels)))
        ax.set_xticklabels(labels, rotation=45, ha='right')
        
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{int(height)}',
                   ha='center', va='bottom')
        
        plt.tight_layout()
        return ChartGenerator._fig_to_base64(fig)

    @staticmethod
    def city_max_line_stations() -> str:
        df_line = data.df_line
        df_max = df_line.loc[df_line.groupby('city')['station'].idxmax()]
        df_max = df_max.sort_values('station', ascending=False)
        
        fig, ax = plt.subplots(figsize=(14, 6))
        bars = ax.bar(df_max['city'], df_max['station'], 
                     color=plt.cm.Set3(np.linspace(0, 1, len(df_max))))
        ax.set_title('每个城市哪条线路的站点数最多', fontsize=14, fontweight='bold')
        ax.set_xlabel('城市')
        ax.set_ylabel('站点数量')
        ax.tick_params(axis='x', rotation=45)
        
        for i, (_, row) in enumerate(df_max.iterrows()):
            ax.text(i, row['station'] + 1, f"{row['line']}", 
                   ha='center', va='bottom', fontsize=8, rotation=30)
        
        plt.tight_layout()
        return ChartGenerator._fig_to_base64(fig)

    @staticmethod
    def university_vs_stations() -> str:
        df_uni = data.df_uni
        df_line = data.df_line
        df_max = df_line.loc[df_line.groupby('city')['station'].idxmax()]
        
        df_merged = pd.merge(df_max, df_uni, on='city', how='inner')
        
        fig, axes = plt.subplots(1, 2, figsize=(14, 6))
        
        ax1 = axes[0]
        ax1.scatter(df_merged['uni_count'], df_merged['station'], 
                   c='blue', alpha=0.6, s=100)
        ax1.set_title('大学数量与站点数量关系', fontsize=12, fontweight='bold')
        ax1.set_xlabel('大学数量')
        ax1.set_ylabel('最大线路站点数')
        ax1.grid(True, alpha=0.3)
        
        z = np.polyfit(df_merged['uni_count'], df_merged['station'], 1)
        p = np.poly1d(z)
        ax1.plot(df_merged['uni_count'], p(df_merged['uni_count']), "r--", alpha=0.8)
        
        ax2 = axes[1]
        cities_top = df_merged.head(10)
        x = np.arange(len(cities_top))
        width = 0.35
        
        bars1 = ax2.bar(x - width/2, cities_top['uni_count'], width, label='大学数量', color='skyblue')
        bars2 = ax2.bar(x + width/2, cities_top['station'], width, label='站点数量', color='salmon')
        
        ax2.set_title('大学数量与站点数量对比（前10城市）', fontsize=12, fontweight='bold')
        ax2.set_xlabel('城市')
        ax2.set_xticks(x)
        ax2.set_xticklabels(cities_top['city'], rotation=45)
        ax2.legend()
        
        plt.tight_layout()
        return ChartGenerator._fig_to_base64(fig)

    @staticmethod
    def transfer_stations_analysis() -> str:
        df = data.df
        df_transfer = df.groupby(['city', 'station']).count().reset_index()
        df_transfer = df_transfer[df_transfer['line'] > 1]
        
        transfer_stats = df_transfer.groupby('line').count().reset_index()
        transfer_stats.columns = ['transfer_level', 'city_count', 'station_count']
        
        fig, ax = plt.subplots(figsize=(10, 6))
        bars = ax.bar(transfer_stats['transfer_level'].astype(str), 
                     transfer_stats['station_count'], 
                     color=['#2ecc71', '#3498db', '#9b59b6', '#e74c3c'])
        ax.set_title('全国各城市换乘站点数量分布统计', fontsize=14, fontweight='bold')
        ax.set_xlabel('换乘等级（可换乘线路数）')
        ax.set_ylabel('站点数量')
        
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{int(height)}',
                   ha='center', va='bottom')
        
        plt.tight_layout()
        return ChartGenerator._fig_to_base64(fig)

    @staticmethod
    def city_line_trend(cities: List[str] = None) -> str:
        if cities is None:
            cities = ['北京', '上海', '广州', '深圳', '武汉', '成都']
        
        df = data.df
        fig, axes = plt.subplots(2, 3, figsize=(16, 10))
        axes = axes.flatten()
        
        for idx, city in enumerate(cities[:6]):
            ax = axes[idx]
            city_df = df[df['city'] == city]
            if len(city_df) == 0:
                continue
                
            line_counts = city_df['line'].value_counts().head(8)
            
            bars = ax.bar(line_counts.index, line_counts.values, color=plt.cm.Paired(np.linspace(0, 1, len(line_counts))))
            ax.set_title(f'{city}各线路站点数量分布', fontsize=11, fontweight='bold')
            ax.set_xlabel('线路')
            ax.set_ylabel('站点数量')
            ax.tick_params(axis='x', rotation=45)
            
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{int(height)}',
                       ha='center', va='bottom', fontsize=8)
        
        plt.tight_layout()
        return ChartGenerator._fig_to_base64(fig)

    @staticmethod
    def station_word_analysis() -> Dict:
        df_station = data.df_station
        
        text = ''
        for station in df_station['station']:
            text += ' '.join(jieba.cut(station, cut_all=False)) + ' '
        
        words = jieba.lcut(text)
        words = [w for w in words if len(w) > 1 and w not in [' ', '\n', '\t']]
        word_counts = Counter(words)
        
        chars = []
        for station in df_station['station']:
            chars.extend(list(station))
        char_counts = Counter([c for c in chars if '\u4e00' <= c <= '\u9fff'])
        
        top_words = word_counts.most_common(20)
        top_chars = char_counts.most_common(15)
        
        fig, axes = plt.subplots(1, 2, figsize=(14, 6))
        
        ax1 = axes[0]
        words_list, counts1 = zip(*top_words)
        y_pos1 = np.arange(len(words_list))
        ax1.barh(y_pos1, counts1, color='steelblue')
        ax1.set_yticks(y_pos1)
        ax1.set_yticklabels(words_list)
        ax1.invert_yaxis()
        ax1.set_title('地铁站名常用词TOP20', fontsize=12, fontweight='bold')
        ax1.set_xlabel('出现次数')
        
        ax2 = axes[1]
        chars_list, counts2 = zip(*top_chars)
        y_pos2 = np.arange(len(chars_list))
        ax2.barh(y_pos2, counts2, color='coral')
        ax2.set_yticks(y_pos2)
        ax2.set_yticklabels(chars_list)
        ax2.invert_yaxis()
        ax2.set_title('地铁站名常用字TOP15', fontsize=12, fontweight='bold')
        ax2.set_xlabel('出现次数')
        
        plt.tight_layout()
        return {
            'chart': ChartGenerator._fig_to_base64(fig),
            'top_words': top_words[:10],
            'top_chars': top_chars[:10]
        }

    @staticmethod
    def university_stations() -> str:
        df = data.df
        df_uni = df[df['station'].str.contains('大学', na=False)]
        city_counts = df_uni['city'].value_counts().head(10)
        
        fig, ax = plt.subplots(figsize=(12, 6))
        bars = ax.bar(city_counts.index, city_counts.values, 
                     color=plt.cm.Set2(np.linspace(0, 1, len(city_counts))))
        ax.set_title('名字中带有"大学"的地铁站的城市数量分布', fontsize=14, fontweight='bold')
        ax.set_xlabel('城市')
        ax.set_ylabel('站点数量')
        ax.tick_params(axis='x', rotation=45)
        
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{int(height)}',
                   ha='center', va='bottom')
        
        plt.tight_layout()
        return ChartGenerator._fig_to_base64(fig)

    @staticmethod
    def door_stations() -> str:
        df = data.df
        df_door = df[df['station'].str.contains('门', na=False)]
        city_counts = df_door.groupby('city')['station'].nunique().sort_values(ascending=False).head(10)
        
        fig, ax = plt.subplots(figsize=(12, 6))
        bars = ax.bar(city_counts.index, city_counts.values, color='#e74c3c', alpha=0.7)
        ax.set_title('地铁站最爱用"门"命名的城市', fontsize=14, fontweight='bold')
        ax.set_xlabel('城市')
        ax.set_ylabel('含"门"站点数量')
        ax.tick_params(axis='x', rotation=45)
        
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{int(height)}',
                   ha='center', va='bottom')
        
        plt.tight_layout()
        return ChartGenerator._fig_to_base64(fig)

    @staticmethod
    def line_comparison() -> str:
        df_line = data.df_line
        
        cities = ['北京', '上海', '广州', '深圳', '武汉', '成都']
        line_nums = ['1号线', '2号线', '3号线', '4号线', '5号线', '6号线']
        
        plot_data = {}
        for city in cities:
            city_data = df_line[df_line['city'] == city]
            line_data = {}
            for line in line_nums:
                match = city_data[city_data['line'] == line]
                line_data[line] = match['station'].values[0] if len(match) > 0 else 0
            plot_data[city] = line_data
        
        fig, ax = plt.subplots(figsize=(12, 7))
        
        x = np.arange(len(line_nums))
        width = 0.12
        colors = plt.cm.tab10(np.linspace(0, 1, len(cities)))
        
        for i, (city, line_data) in enumerate(plot_data.items()):
            values = [line_data[ln] for ln in line_nums]
            ax.bar(x + i * width, values, width, label=city, color=colors[i], alpha=0.8)
        
        ax.set_title('主要城市同名线路1-6号线站点数量对比', fontsize=14, fontweight='bold')
        ax.set_xlabel('线路')
        ax.set_ylabel('站点数量')
        ax.set_xticks(x + width * (len(cities) - 1) / 2)
        ax.set_xticklabels(line_nums)
        ax.legend()
        ax.grid(True, alpha=0.3, axis='y')
        
        plt.tight_layout()
        return ChartGenerator._fig_to_base64(fig)


chart_generator = ChartGenerator()
