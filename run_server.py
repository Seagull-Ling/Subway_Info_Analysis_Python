import uvicorn
import sys
from pathlib import Path

project_root = Path(__file__).resolve().parent
sys.path.insert(0, str(project_root))

if __name__ == "__main__":
    print("=" * 60)
    print("中国城市轨道交通数据可视化分析系统")
    print("China Urban Rail Transit Data Visualization System")
    print("=" * 60)
    print()
    print("正在启动服务器...")
    print("Server starting...")
    print()
    print("访问地址 / Access URL:")
    print("  - 本地访问: http://localhost:8000")
    print("  - 网络访问: http://0.0.0.0:8000")
    print()
    print("API文档 / API Documentation:")
    print("  - Swagger UI: http://localhost:8000/docs")
    print("  - ReDoc: http://localhost:8000/redoc")
    print()
    print("=" * 60)
    
    uvicorn.run(
        "web.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
