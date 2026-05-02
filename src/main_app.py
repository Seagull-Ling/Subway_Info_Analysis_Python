import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from data_loader import SubwayDataLoader, CityIndicatorLoader
from network_analysis import NetworkTopologyAnalyzer
from path_planning import PathPlanner
from correlation_analysis import CorrelationAnalyzer

import matplotlib
matplotlib.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'KaiTi']
matplotlib.rcParams['axes.unicode_minus'] = False


class SubwayAnalysisApp:
    def __init__(self, root):
        self.root = root
        self.root.title("中国城市轨道交通数据可视化分析系统 v2.0")
        self.root.geometry("1200x800")
        self.root.minsize(1000, 700)
        
        print("正在初始化数据...")
        self.subway_loader = SubwayDataLoader()
        self.subway_loader.load_data()
        self.network_analyzer = NetworkTopologyAnalyzer(self.subway_loader)
        self.path_planner = PathPlanner(self.subway_loader)
        self.indicator_loader = CityIndicatorLoader(
            r'd:\TREA\Subway_Info_Analysis_Python\res\city_indicators.csv'
        )
        self.correlation_analyzer = CorrelationAnalyzer(self.subway_loader, self.indicator_loader)
        
        print("数据初始化完成!")
        
        self.create_menu()
        self.create_status_bar()
        self.create_main_frame()
        
        self.current_canvas = None
        self.current_fig = None
    
    def create_menu(self):
        """创建菜单栏"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="文件", menu=file_menu)
        file_menu.add_command(label="重新加载数据", command=self.reload_data)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.root.quit)
        
        analysis_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="分析功能", menu=analysis_menu)
        analysis_menu.add_command(label="网络拓扑分析", command=lambda: self.show_tab("拓扑分析"))
        analysis_menu.add_command(label="路径规划", command=lambda: self.show_tab("路径规划"))
        analysis_menu.add_command(label="关联分析", command=lambda: self.show_tab("关联分析"))
        analysis_menu.add_separator()
        analysis_menu.add_command(label="运行全部演示", command=self.run_all_demos)
        
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="帮助", menu=help_menu)
        help_menu.add_command(label="使用说明", command=self.show_help)
        help_menu.add_command(label="关于", command=self.show_about)
    
    def create_main_frame(self):
        """创建主界面框架"""
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.tab_topology = ttk.Frame(self.notebook)
        self.tab_path = ttk.Frame(self.notebook)
        self.tab_correlation = ttk.Frame(self.notebook)
        
        self.notebook.add(self.tab_topology, text="  网络拓扑分析  ")
        self.notebook.add(self.tab_path, text="  出行路径规划  ")
        self.notebook.add(self.tab_correlation, text="  关联分析  ")
        
        self.create_topology_tab()
        self.create_path_tab()
        self.create_correlation_tab()
    
    def create_topology_tab(self):
        """创建拓扑分析标签页"""
        main_frame = ttk.Frame(self.tab_topology)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        control_frame = ttk.LabelFrame(main_frame, text="控制面板", padding=10)
        control_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(control_frame, text="选择城市:").grid(row=0, column=0, sticky=tk.W, padx=5)
        
        cities = sorted(self.subway_loader.get_cities())
        self.topology_city_var = tk.StringVar()
        self.topology_city_combo = ttk.Combobox(control_frame, textvariable=self.topology_city_var, 
                                                  values=cities, width=20, state='readonly')
        self.topology_city_combo.grid(row=0, column=1, padx=5, pady=5)
        if cities:
            self.topology_city_combo.current(0)
        
        ttk.Button(control_frame, text="分析该城市", command=self.analyze_city_topology).grid(row=0, column=2, padx=5)
        ttk.Button(control_frame, text="分析所有城市", command=self.analyze_all_cities).grid(row=0, column=3, padx=5)
        
        chart_frame = ttk.LabelFrame(control_frame, text="图表类型", padding=5)
        chart_frame.grid(row=0, column=4, rowspan=2, padx=20)
        
        self.chart_type_var = tk.StringVar(value="stations")
        ttk.Radiobutton(chart_frame, text="站点数对比", variable=self.chart_type_var, 
                       value="stations").pack(anchor=tk.W)
        ttk.Radiobutton(chart_frame, text="线路数对比", variable=self.chart_type_var, 
                       value="lines").pack(anchor=tk.W)
        ttk.Radiobutton(chart_frame, text="换乘站分布", variable=self.chart_type_var, 
                       value="transfers").pack(anchor=tk.W)
        ttk.Radiobutton(chart_frame, text="指标相关性", variable=self.chart_type_var, 
                       value="correlation").pack(anchor=tk.W)
        
        ttk.Button(control_frame, text="生成图表", command=self.generate_topology_chart).grid(row=0, column=5, padx=10)
        
        result_frame = ttk.Frame(main_frame)
        result_frame.pack(fill=tk.BOTH, expand=True)
        
        left_frame = ttk.LabelFrame(result_frame, text="分析结果", padding=5)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        self.topology_result_text = scrolledtext.ScrolledText(left_frame, width=50, height=20)
        self.topology_result_text.pack(fill=tk.BOTH, expand=True)
        
        right_frame = ttk.LabelFrame(result_frame, text="图表展示", padding=5)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        
        self.chart_frame = ttk.Frame(right_frame)
        self.chart_frame.pack(fill=tk.BOTH, expand=True)
    
    def create_path_tab(self):
        """创建路径规划标签页"""
        main_frame = ttk.Frame(self.tab_path)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        control_frame = ttk.LabelFrame(main_frame, text="路径规划设置", padding=10)
        control_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(control_frame, text="选择城市:").grid(row=0, column=0, sticky=tk.W, padx=5)
        
        cities = sorted(self.subway_loader.get_cities())
        self.path_city_var = tk.StringVar()
        self.path_city_combo = ttk.Combobox(control_frame, textvariable=self.path_city_var, 
                                             values=cities, width=20, state='readonly')
        self.path_city_combo.grid(row=0, column=1, padx=5, pady=5)
        if cities:
            self.path_city_combo.current(0)
        self.path_city_combo.bind('<<ComboboxSelected>>', self.on_city_selected)
        
        ttk.Label(control_frame, text="起点站:").grid(row=1, column=0, sticky=tk.W, padx=5)
        self.start_station_var = tk.StringVar()
        self.start_station_combo = ttk.Combobox(control_frame, textvariable=self.start_station_var, 
                                                  width=25, state='readonly')
        self.start_station_combo.grid(row=1, column=1, padx=5, pady=5)
        
        ttk.Label(control_frame, text="终点站:").grid(row=2, column=0, sticky=tk.W, padx=5)
        self.end_station_var = tk.StringVar()
        self.end_station_combo = ttk.Combobox(control_frame, textvariable=self.end_station_var, 
                                                width=25, state='readonly')
        self.end_station_combo.grid(row=2, column=1, padx=5, pady=5)
        
        ttk.Button(control_frame, text="查询最短路径", command=self.find_path).grid(row=1, column=2, padx=20, rowspan=2)
        
        ttk.Button(control_frame, text="查看站点信息", command=self.show_station_info).grid(row=1, column=3, padx=5)
        ttk.Button(control_frame, text="路径规划演示", command=self.run_path_demo).grid(row=2, column=3, padx=5)
        
        result_frame = ttk.Frame(main_frame)
        result_frame.pack(fill=tk.BOTH, expand=True)
        
        left_frame = ttk.LabelFrame(result_frame, text="查询结果", padding=5)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        self.path_result_text = scrolledtext.ScrolledText(left_frame, width=60, height=25)
        self.path_result_text.pack(fill=tk.BOTH, expand=True)
        
        right_frame = ttk.LabelFrame(result_frame, text="站点信息", padding=5)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        
        self.station_info_text = scrolledtext.ScrolledText(right_frame, width=40, height=25)
        self.station_info_text.pack(fill=tk.BOTH, expand=True)
        
        if cities:
            self.on_city_selected(None)
    
    def create_correlation_tab(self):
        """创建关联分析标签页"""
        main_frame = ttk.Frame(self.tab_correlation)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        control_frame = ttk.LabelFrame(main_frame, text="关联分析设置", padding=10)
        control_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(control_frame, text="加载并分析数据", command=self.run_correlation_analysis).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="生成相关性热力图", command=self.plot_correlation_heatmap).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="生成关键关系散点图", command=self.plot_key_correlations).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="导出分析结果", command=self.export_correlation_results).pack(side=tk.LEFT, padx=5)
        
        result_frame = ttk.Frame(main_frame)
        result_frame.pack(fill=tk.BOTH, expand=True)
        
        left_frame = ttk.LabelFrame(result_frame, text="分析结果", padding=5)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        self.correlation_result_text = scrolledtext.ScrolledText(left_frame, width=60, height=25)
        self.correlation_result_text.pack(fill=tk.BOTH, expand=True)
        
        right_frame = ttk.LabelFrame(result_frame, text="图表展示", padding=5)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        
        self.correlation_chart_frame = ttk.Frame(right_frame)
        self.correlation_chart_frame.pack(fill=tk.BOTH, expand=True)
    
    def create_status_bar(self):
        """创建状态栏"""
        self.status_var = tk.StringVar(value="就绪")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def show_tab(self, tab_name):
        """显示指定标签页"""
        tab_index = {"拓扑分析": 0, "路径规划": 1, "关联分析": 2}
        if tab_name in tab_index:
            self.notebook.select(tab_index[tab_name])
    
    def reload_data(self):
        """重新加载数据"""
        self.status_var.set("正在重新加载数据...")
        self.root.update()
        
        self.subway_loader = SubwayDataLoader()
        self.subway_loader.load_data()
        self.network_analyzer = NetworkTopologyAnalyzer(self.subway_loader)
        self.path_planner = PathPlanner(self.subway_loader)
        
        cities = sorted(self.subway_loader.get_cities())
        self.topology_city_combo['values'] = cities
        self.path_city_combo['values'] = cities
        
        if cities:
            self.topology_city_combo.current(0)
            self.path_city_combo.current(0)
            self.on_city_selected(None)
        
        self.status_var.set("数据已重新加载")
        messagebox.showinfo("提示", "数据已重新加载完成!")
    
    def analyze_city_topology(self):
        """分析指定城市的拓扑"""
        city = self.topology_city_var.get()
        if not city:
            messagebox.showwarning("警告", "请先选择城市")
            return
        
        self.status_var.set(f"正在分析 {city} 的地铁网络...")
        self.root.update()
        
        self.topology_result_text.delete(1.0, tk.END)
        
        metrics = self.subway_loader.calculate_network_metrics(city)
        if metrics:
            result = f"""
{'='*60}
{city}地铁网络拓扑分析结果
{'='*60}

【基本指标】
  站点总数: {metrics['num_stations']}
  线路总数: {metrics['num_lines']}
  换乘站数量: {metrics['num_transfers']}
  网络边数: {metrics['num_edges']}

【网络拓扑指标】
  网络密度: {metrics['network_density']:.4f}
  平均最短路径: {metrics['avg_shortest_path']:.2f}
  网络直径: {metrics['diameter']}
  平均度: {metrics['avg_degree']:.2f}
  平均聚类系数: {metrics['avg_clustering']:.4f}

【关键枢纽站点 (按介数中心性)】
"""
            for i, (station, score) in enumerate(metrics['key_hubs'][:10], 1):
                is_transfer = "★换乘站" if station in metrics['transfer_stations'] else ""
                result += f"  {i}. {station} (介数中心性: {score:.4f}) {is_transfer}\n"
            
            result += f"\n{'='*60}\n"
            self.topology_result_text.insert(tk.END, result)
            self.status_var.set(f"{city} 分析完成")
        else:
            self.topology_result_text.insert(tk.END, f"无法分析城市: {city}")
            self.status_var.set("分析失败")
    
    def analyze_all_cities(self):
        """分析所有城市"""
        self.status_var.set("正在分析所有城市...")
        self.root.update()
        
        self.topology_result_text.delete(1.0, tk.END)
        
        self.network_analyzer.analyze_all_cities()
        summary_df = self.network_analyzer.get_metrics_summary()
        
        result = f"""
{'='*80}
全国各城市地铁网络拓扑指标汇总
{'='*80}

{summary_df.to_string(index=False)}

{'='*80}

【统计摘要】
"""
        total_stations = self.network_analyzer.metrics_df['num_stations'].sum()
        total_lines = self.network_analyzer.metrics_df['num_lines'].sum()
        total_transfers = self.network_analyzer.metrics_df['num_transfers'].sum()
        
        result += f"""
  总站点数: {total_stations}
  总线路数: {total_lines}
  总换乘站数: {total_transfers}
  平均换乘站占比: {total_transfers/total_stations*100:.2f}%
"""
        
        self.topology_result_text.insert(tk.END, result)
        self.status_var.set("所有城市分析完成")
    
    def generate_topology_chart(self):
        """生成拓扑分析图表"""
        chart_type = self.chart_type_var.get()
        
        self.status_var.set(f"正在生成 {chart_type} 图表...")
        self.root.update()
        
        if self.network_analyzer.metrics_df is None:
            self.network_analyzer.analyze_all_cities()
        
        if self.current_canvas:
            self.current_canvas.get_tk_widget().destroy()
        
        plt.close('all')
        
        if chart_type == 'stations':
            fig = self.network_analyzer.plot_city_comparison('num_stations', '各城市地铁站数量对比')
        elif chart_type == 'lines':
            fig = self.network_analyzer.plot_city_comparison('num_lines', '各城市地铁线路数量对比')
        elif chart_type == 'transfers':
            fig = self.network_analyzer.plot_transfer_station_distribution()
        elif chart_type == 'correlation':
            fig = self.network_analyzer.plot_network_metrics_correlation()
        else:
            fig = self.network_analyzer.plot_city_comparison('num_stations')
        
        self.current_fig = fig
        self.current_canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
        self.current_canvas.draw()
        self.current_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        self.status_var.set("图表生成完成")
    
    def on_city_selected(self, event):
        """城市选择改变时更新站点列表"""
        city = self.path_city_var.get()
        if not city:
            return
        
        self.status_var.set(f"正在加载 {city} 的站点数据...")
        self.root.update()
        
        self.path_planner.set_city(city)
        stations = sorted(self.path_planner.get_available_stations())
        
        self.start_station_combo['values'] = stations
        self.end_station_combo['values'] = stations
        
        if stations:
            self.start_station_combo.current(0)
            self.end_station_combo.current(min(5, len(stations)-1))
        
        self.status_var.set(f"{city} 数据加载完成")
    
    def find_path(self):
        """查找最短路径"""
        city = self.path_city_var.get()
        start = self.start_station_var.get()
        end = self.end_station_var.get()
        
        if not all([city, start, end]):
            messagebox.showwarning("警告", "请选择城市、起点和终点")
            return
        
        if start == end:
            messagebox.showwarning("警告", "起点和终点不能相同")
            return
        
        self.status_var.set(f"正在查找 {start} 到 {end} 的最短路径...")
        self.root.update()
        
        self.path_result_text.delete(1.0, tk.END)
        
        result = self.path_planner.find_shortest_path(start, end, city)
        formatted_result = self.path_planner.format_path_result(result)
        
        output = f"""
{'='*60}
路径规划结果
{'='*60}

城市: {city}
起点: {start}
终点: {end}

{'='*60}

{formatted_result}

{'='*60}
"""
        
        if result.get('success'):
            output += f"\n详细路径: {' → '.join(result['path'])}\n"
        
        self.path_result_text.insert(tk.END, output)
        self.status_var.set("路径查询完成")
    
    def show_station_info(self):
        """显示站点信息"""
        city = self.path_city_var.get()
        station = self.start_station_var.get()
        
        if not station:
            messagebox.showwarning("警告", "请选择站点")
            return
        
        self.station_info_text.delete(1.0, tk.END)
        
        info = self.path_planner.get_station_info(station, city)
        
        if info:
            output = f"""
{'='*40}
站点信息查询
{'='*40}

站点名称: {info['station']}
所属线路: {', '.join(info['lines'])}
是否换乘站: {'是' if info['is_transfer'] else '否'}
连接站点数: {info['degree']}

连接站点:
"""
            for conn_station in info['connected_stations']:
                output += f"  - {conn_station}\n"
            
            output += f"\n{'='*40}\n"
            self.station_info_text.insert(tk.END, output)
        else:
            self.station_info_text.insert(tk.END, f"无法获取站点: {station} 的信息")
    
    def run_path_demo(self):
        """运行路径规划演示"""
        self.path_result_text.delete(1.0, tk.END)
        
        cities = self.subway_loader.get_cities()
        if not cities:
            self.path_result_text.insert(tk.END, "没有可用的城市数据")
            return
        
        output = f"""
{'='*60}
地铁出行路径规划功能演示
{'='*60}

可用城市: {', '.join(cities[:10])}...

"""
        
        for city in ['北京', '上海', '广州']:
            if city not in cities:
                continue
            
            self.path_planner.set_city(city)
            stations = self.path_planner.get_available_stations()
            
            if len(stations) < 2:
                continue
            
            start = stations[0]
            end = stations[min(5, len(stations)-1)]
            
            output += f"\n{'='*50}\n"
            output += f"【{city}地铁路径规划演示】\n"
            output += f"{'='*50}\n"
            
            result = self.path_planner.find_shortest_path(start, end)
            output += self.path_planner.format_path_result(result) + "\n"
            
            if result.get('success'):
                output += f"\n详细路径: {' → '.join(result['path'])}\n"
            
            output += f"\n【{start}站点信息】\n"
            info = self.path_planner.get_station_info(start)
            if info:
                output += f"  所属线路: {', '.join(info['lines'])}\n"
                output += f"  是否换乘站: {'是' if info['is_transfer'] else '否'}\n"
                output += f"  连接站点: {', '.join(info['connected_stations'])}\n"
        
        output += f"\n{'='*60}\n"
        self.path_result_text.insert(tk.END, output)
    
    def run_correlation_analysis(self):
        """运行关联分析"""
        self.status_var.set("正在运行关联分析...")
        self.root.update()
        
        self.correlation_result_text.delete(1.0, tk.END)
        
        self.correlation_analyzer.load_and_merge_data()
        
        output = f"""
{'='*70}
轨道交通与城市指标关联分析报告
{'='*70}

【数据概览】
  分析城市数量: {len(self.correlation_analyzer.merged_df)}

【合并后的数据前5行】
{self.correlation_analyzer.merged_df.head().to_string()}

{'='*70}

【相关性分析结果】
"""
        
        correlations = self.correlation_analyzer.calculate_correlations()
        
        for metro_col, city_corrs in correlations.items():
            output += f"\n  ▶ {metro_col} 与城市指标的相关性:\n"
            for city_col, result in city_corrs.items():
                sig_mark = '***' if result['significant'] else ''
                output += f"    {city_col}: r = {result['correlation']:.4f}, p = {result['p_value']:.4f} {sig_mark}\n"
        
        output += f"""

{'='*70}

【相关性强度说明】
  |r| ≥ 0.8: 强相关
  0.5 ≤ |r| < 0.8: 中等相关
  0.3 ≤ |r| < 0.5: 弱相关
  |r| < 0.3: 几乎无相关
  ***: p < 0.001, **: p < 0.01, *: p < 0.05 (统计显著性)

{'='*70}
"""
        
        self.correlation_result_text.insert(tk.END, output)
        self.status_var.set("关联分析完成")
    
    def plot_correlation_heatmap(self):
        """绘制相关性热力图"""
        if self.correlation_analyzer.merged_df is None:
            self.correlation_analyzer.load_and_merge_data()
        
        self.status_var.set("正在生成相关性热力图...")
        self.root.update()
        
        for widget in self.correlation_chart_frame.winfo_children():
            widget.destroy()
        
        plt.close('all')
        
        fig = self.correlation_analyzer.plot_correlation_heatmap()
        
        canvas = FigureCanvasTkAgg(fig, master=self.correlation_chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        self.status_var.set("热力图生成完成")
    
    def plot_key_correlations(self):
        """绘制关键关系散点图"""
        if self.correlation_analyzer.merged_df is None:
            self.correlation_analyzer.load_and_merge_data()
        
        self.status_var.set("正在生成关键关系散点图...")
        self.root.update()
        
        for widget in self.correlation_chart_frame.winfo_children():
            widget.destroy()
        
        plt.close('all')
        
        fig = self.correlation_analyzer.plot_key_correlations()
        
        canvas = FigureCanvasTkAgg(fig, master=self.correlation_chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        self.status_var.set("散点图生成完成")
    
    def export_correlation_results(self):
        """导出关联分析结果"""
        if self.correlation_analyzer.merged_df is None:
            messagebox.showwarning("警告", "请先运行关联分析")
            return
        
        output_path = r'd:\TREA\Subway_Info_Analysis_Python\res\correlation_results.csv'
        self.correlation_analyzer.export_results(output_path)
        messagebox.showinfo("成功", f"结果已导出至:\n{output_path}")
    
    def run_all_demos(self):
        """运行所有演示"""
        self.status_var.set("正在运行所有演示...")
        self.root.update()
        
        print("\n" + "="*80)
        print("运行所有功能演示")
        print("="*80)
        
        print("\n【1. 网络拓扑分析】")
        self.network_analyzer.analyze_all_cities()
        self.network_analyzer.print_analysis_report()
        
        print("\n【2. 路径规划演示】")
        self.path_planner.print_path_demo()
        
        print("\n【3. 关联分析】")
        self.correlation_analyzer.print_analysis_report()
        
        print("\n" + "="*80)
        print("所有演示完成!")
        print("="*80)
        
        self.status_var.set("所有演示完成")
        messagebox.showinfo("完成", "所有功能演示已完成，请查看控制台输出")
    
    def show_help(self):
        """显示帮助"""
        help_text = """
中国城市轨道交通数据可视化分析系统 v2.0

【功能模块】
1. 网络拓扑分析
   - 分析单个城市或所有城市的地铁网络结构
   - 计算站点数、线路数、换乘站数、网络密度等指标
   - 识别关键枢纽站点
   - 生成各类对比图表

2. 出行路径规划
   - 查询站点到站点的最短路径
   - 显示换乘信息和站点序列
   - 查看站点详细信息

3. 关联分析
   - 将地铁数据与城市指标关联分析
   - 分析站点数、线路数与人口、GDP等的关系
   - 生成相关性热力图和散点图

【使用方法】
1. 启动程序后，数据会自动加载
2. 在各个标签页中进行相应操作
3. 点击"运行全部演示"可查看所有功能演示

【数据文件】
- res/city_line.db: 地铁站点数据库
- res/subway.csv: 地铁站点CSV数据
- res/city_indicators.csv: 城市指标数据(样例)
"""
        messagebox.showinfo("使用说明", help_text)
    
    def show_about(self):
        """显示关于"""
        about_text = """
中国城市轨道交通数据可视化分析系统 v2.0

基于Python开发的地铁数据分析系统

新增功能:
- 地铁网络拓扑分析
- 出行路径规划
- 轨道交通与城市指标关联分析

核心技术:
- Python 3
- NetworkX (网络分析)
- Tkinter (GUI界面)
- Matplotlib/Seaborn (数据可视化)
- Pandas (数据处理)
"""
        messagebox.showinfo("关于", about_text)


def main():
    """主函数"""
    print("="*80)
    print("中国城市轨道交通数据可视化分析系统 v2.0")
    print("="*80)
    print("\n正在启动系统...")
    
    root = tk.Tk()
    app = SubwayAnalysisApp(root)
    
    print("\n系统启动完成!")
    print("="*80)
    print("\n【功能列表】")
    print("1. 网络拓扑分析 - 分析地铁网络结构特征")
    print("2. 出行路径规划 - 站点间最短路径查询")
    print("3. 关联分析 - 地铁数据与城市指标关联")
    print("\n【运行方式】")
    print("- 方式1: 使用GUI界面操作(已启动)")
    print("- 方式2: 点击菜单栏 '分析功能' -> '运行全部演示'")
    print("\n" + "="*80)
    
    root.mainloop()


if __name__ == '__main__':
    main()
