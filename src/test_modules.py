# -*- coding: utf-8 -*-
import sys
import os
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("="*80)
print("测试核心功能模块")
print("="*80)

print("\n1. 测试数据加载模块...")
try:
    from data_loader import SubwayDataLoader, CityIndicatorLoader
    
    subway_loader = SubwayDataLoader()
    df = subway_loader.load_data()
    print("   [OK] 成功加载地铁数据")
    print(f"   - 总记录数: {len(df)}")
    print(f"   - 城市数量: {len(subway_loader.get_cities())}")
    print(f"   - 城市列表: {', '.join(subway_loader.get_cities()[:10])}...")
    
    cities = subway_loader.get_cities()
    if cities:
        city = cities[0]
        print(f"\n   测试城市: {city}")
        print(f"   - 线路数: {len(subway_loader.get_lines_by_city(city))}")
        print(f"   - 站点数: {len(subway_loader.get_all_stations_by_city(city))}")
        
        G = subway_loader.generate_network(city)
        print(f"   - 网络图节点数: {len(G.nodes())}")
        print(f"   - 网络图边数: {len(G.edges())}")
        
        metrics = subway_loader.calculate_network_metrics(city)
        print(f"   - 网络指标计算成功")
        print(f"     * 站点数: {metrics['num_stations']}")
        print(f"     * 线路数: {metrics['num_lines']}")
        print(f"     * 换乘站数: {metrics['num_transfers']}")
        print(f"     * 网络密度: {metrics['network_density']}")
    
    print("\n   测试城市指标加载器...")
    indicator_loader = CityIndicatorLoader()
    indicator_df = indicator_loader.load_or_generate()
    print("   [OK] 成功加载城市指标数据")
    print(f"   - 城市数量: {len(indicator_df)}")
    print(f"   - 列名: {list(indicator_df.columns)}")
    
except Exception as e:
    print(f"   [FAIL] 数据加载模块测试失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n2. 测试网络拓扑分析模块...")
try:
    from network_analysis import NetworkTopologyAnalyzer
    
    network_analyzer = NetworkTopologyAnalyzer(subway_loader)
    metrics_df = network_analyzer.analyze_all_cities()
    print("   [OK] 成功分析所有城市网络")
    print(f"   - 分析城市数: {len(metrics_df)}")
    
    summary_df = network_analyzer.get_metrics_summary()
    print(f"\n   指标汇总表:")
    print(summary_df.head().to_string())
    
except Exception as e:
    print(f"   [FAIL] 网络拓扑分析模块测试失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n3. 测试路径规划模块...")
try:
    from path_planning import PathPlanner
    
    path_planner = PathPlanner(subway_loader)
    
    available_cities = path_planner.get_available_cities()
    print("   [OK] 路径规划器初始化成功")
    
    if available_cities:
        test_city = available_cities[0]
        path_planner.set_city(test_city)
        stations = path_planner.get_available_stations()
        print(f"\n   测试城市: {test_city}")
        print(f"   - 可用站点数: {len(stations)}")
        
        if len(stations) >= 2:
            start = stations[0]
            end = stations[min(5, len(stations)-1)]
            print(f"\n   测试路径: {start} -> {end}")
            
            result = path_planner.find_shortest_path(start, end)
            formatted = path_planner.format_path_result(result)
            print(f"\n   查询结果:")
            print(formatted)
            
            print(f"\n   测试站点信息查询...")
            station_info = path_planner.get_station_info(start)
            if station_info:
                print(f"   - 站点: {station_info['station']}")
                print(f"   - 线路: {station_info['lines']}")
                print(f"   - 换乘站: {station_info['is_transfer']}")
    
except Exception as e:
    print(f"   [FAIL] 路径规划模块测试失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n4. 测试关联分析模块...")
try:
    from correlation_analysis import CorrelationAnalyzer
    
    correlation_analyzer = CorrelationAnalyzer(subway_loader, indicator_loader)
    merged_df = correlation_analyzer.load_and_merge_data()
    print("   [OK] 关联分析器初始化成功")
    print(f"   - 合并数据行数: {len(merged_df)}")
    print(f"   - 合并数据列: {list(merged_df.columns)}")
    
    correlations = correlation_analyzer.calculate_correlations()
    print(f"\n   相关性计算结果:")
    for metro_col, city_corrs in correlations.items():
        print(f"\n   {metro_col}:")
        for city_col, result in city_corrs.items():
            sig = " ***" if result['significant'] else ""
            print(f"      {city_col}: r={result['correlation']:.4f}{sig}")
    
except Exception as e:
    print(f"   [FAIL] 关联分析模块测试失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "="*80)
print("所有核心功能模块测试通过!")
print("="*80)

print("""

【新增功能模块说明】

1. data_loader.py - 数据加载与网络构建
   - SubwayDataLoader: 加载地铁数据，构建网络图
   - CityIndicatorLoader: 加载/生成城市指标数据

2. network_analysis.py - 网络拓扑分析
   - 计算网络指标: 站点数、线路数、换乘站数、网络密度等
   - 识别关键枢纽站点(介数中心性)
   - 生成各类统计图表

3. path_planning.py - 出行路径规划
   - 最短路径查询(Dijkstra算法)
   - 换乘分析
   - 站点信息查询

4. correlation_analysis.py - 关联分析
   - 地铁数据与城市指标关联
   - 相关性计算与显著性检验
   - 热力图、散点图可视化

5. main_app.py - 主程序(GUI界面)
   - 整合所有功能
   - 交互式操作

【数据文件】
- res/city_line.db - 地铁站点数据库
- res/city_indicators.csv - 城市指标样例数据
""")
