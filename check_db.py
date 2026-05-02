import sqlite3
import pandas as pd

# 检查数据库
conn = sqlite3.connect(r'd:\TREA\Subway_Info_Analysis_Python\res\city_line.db')
cursor = conn.cursor()

# 查看所有表
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
print("Tables in database:", cursor.fetchall())

# 查看表结构
cursor.execute("PRAGMA table_info(info)")
print("\nTable info structure:")
for col in cursor.fetchall():
    print(col)

# 查看数据
print("\nSample data:")
df = pd.read_sql_query("SELECT * FROM info LIMIT 20", conn)
print(df)

conn.close()

# 检查CSV文件
print("\n\nChecking CSV files:")
try:
    # 尝试用不同编码读取
    for encoding in ['gbk', 'utf-8', 'gb2312', 'cp1252']:
        try:
            df_csv = pd.read_csv(r'd:\TREA\Subway_Info_Analysis_Python\res\subway.csv', 
                               header=None, names=['city', 'line', 'station'], 
                               encoding=encoding, nrows=10)
            print(f"\nSuccessfully read with encoding: {encoding}")
            print(df_csv)
            break
        except:
            continue
except Exception as e:
    print(f"Error reading CSV: {e}")

# 检查university.csv
print("\n\nChecking university.csv:")
try:
    for encoding in ['gbk', 'utf-8', 'gb2312', 'cp1252']:
        try:
            df_uni = pd.read_csv(r'd:\TREA\Subway_Info_Analysis_Python\src\university.csv', 
                                header=None, names=['city', 'uni_count'], 
                                encoding=encoding)
            print(f"\nSuccessfully read with encoding: {encoding}")
            print(df_uni.head())
            break
        except:
            continue
except Exception as e:
    print(f"Error reading university.csv: {e}")
