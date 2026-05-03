from fastapi import FastAPI, Request, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict
import uvicorn
import os
from pathlib import Path

from web.config import STATIC_DIR, TEMPLATES_DIR, GENERATED_DIR, BASE_DIR
from web.data_loader import data
from web.charts import chart_generator

app = FastAPI(
    title="中国城市轨道交通数据可视化分析系统",
    description="基于FastAPI的城市轨道交通数据可视化分析Web应用",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


class LineSearchRequest(BaseModel):
    city: str
    line: str


class StationSearchRequest(BaseModel):
    station: str


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/search/line", response_class=HTMLResponse)
async def search_line_page(request: Request):
    cities = data.get_all_cities()
    return templates.TemplateResponse("search_line.html", {
        "request": request,
        "cities": cities
    })


@app.get("/search/station", response_class=HTMLResponse)
async def search_station_page(request: Request):
    return templates.TemplateResponse("search_station.html", {"request": request})


@app.get("/visualization", response_class=HTMLResponse)
async def visualization_page(request: Request):
    cities = data.get_all_cities()
    return templates.TemplateResponse("visualization.html", {
        "request": request,
        "cities": cities
    })


@app.get("/analysis", response_class=HTMLResponse)
async def analysis_page(request: Request):
    return templates.TemplateResponse("analysis.html", {"request": request})


@app.get("/api/cities")
async def get_cities():
    cities = data.get_all_cities()
    return JSONResponse(content={"cities": cities})


@app.get("/api/cities/{city}/lines")
async def get_city_lines(city: str):
    lines = data.get_city_lines(city)
    if not lines:
        raise HTTPException(status_code=404, detail=f"城市 {city} 不存在")
    return JSONResponse(content={"city": city, "lines": lines})


@app.get("/api/cities/{city}/lines/{line}/stations")
async def get_line_stations(city: str, line: str):
    stations = data.get_line_stations(city, line)
    if not stations:
        raise HTTPException(status_code=404, detail=f"线路 {city} {line} 不存在")
    return JSONResponse(content={"city": city, "line": line, "stations": stations})


@app.post("/api/search/line")
async def search_line_api(request: LineSearchRequest):
    results = data.search_by_line(request.city, request.line)
    return JSONResponse(content={
        "city": request.city,
        "line": request.line,
        "count": len(results),
        "results": results
    })


@app.post("/api/search/station")
async def search_station_api(request: StationSearchRequest):
    results = data.search_by_station(request.station)
    return JSONResponse(content={
        "station": request.station,
        "count": len(results),
        "results": results
    })


@app.get("/api/cities/{city}/info")
async def get_city_info(city: str):
    info = data.get_city_info(city)
    if not info:
        raise HTTPException(status_code=404, detail=f"城市 {city} 不存在")
    return JSONResponse(content=info)


@app.get("/api/stats/summary")
async def get_stats_summary():
    df_city = data.df_city
    df_line = data.df_line
    df_station = data.df_station

    return JSONResponse(content={
        "total_cities": len(df_city),
        "total_lines": len(df_line),
        "total_stations": len(df_station),
        "top_cities_by_lines": df_city.head(5).to_dict('records'),
        "top_lines_by_stations": df_line.sort_values('station', ascending=False).head(5).to_dict('records')
    })


@app.get("/api/stats/city-summary")
async def get_city_summary():
    summary = data.get_city_summary()
    return JSONResponse(content={"data": summary.to_dict('records')})


@app.get("/api/stats/lines-most-stations")
async def get_lines_most_stations(top_n: int = Query(10, ge=1, le=50)):
    lines = data.get_lines_most_stations(top_n)
    return JSONResponse(content={"data": lines.to_dict('records')})


@app.get("/api/stats/transfer-stations")
async def get_transfer_stations():
    transfers = data.get_transfer_stations()
    transfer_stats = transfers.groupby('line').count().reset_index()
    transfer_stats = transfer_stats[['line', 'city']]
    transfer_stats.columns = ['transfer_level', 'count']
    return JSONResponse(content={
        "total_transfers": int(len(transfers)),
        "by_level": transfer_stats.to_dict('records')
    })


@app.get("/api/map/china")
async def get_china_map_data():
    cities_data = data.cities_data
    map_data = []
    for city, info in cities_data.items():
        map_data.append({
            "name": city,
            "lat": info["lat"],
            "lng": info["lng"],
            "line_count": info["line_count"],
            "station_count": info["station_count"]
        })
    return JSONResponse(content={"cities": map_data})


@app.get("/api/map/city/{city}")
async def get_city_map_data(city: str):
    info = data.get_city_info(city)
    if not info:
        raise HTTPException(status_code=404, detail=f"城市 {city} 不存在")

    line_stations = []
    for line, stations in info["line_stations"].items():
        line_stations.append({
            "line": line,
            "stations": stations
        })

    return JSONResponse(content={
        "city": city,
        "lat": info["lat"],
        "lng": info["lng"],
        "line_count": info["line_count"],
        "station_count": info["station_count"],
        "lines": line_stations
    })


@app.get("/api/heatmap/density")
async def get_heatmap_data():
    cities_data = data.cities_data
    heatmap_data = []
    for city, info in cities_data.items():
        heatmap_data.append({
            "name": city,
            "lat": info["lat"],
            "lng": info["lng"],
            "value": info["station_count"]
        })
    return JSONResponse(content={"data": heatmap_data})


@app.get("/generated/{filename}")
async def get_generated_file(filename: str):
    file_path = GENERATED_DIR / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(str(file_path))


@app.get("/api/charts/city-lines-pie")
async def get_city_lines_pie():
    chart = chart_generator.city_lines_pie()
    return JSONResponse(content={"chart": chart})


@app.get("/api/charts/city-stations-pie")
async def get_city_stations_pie():
    chart = chart_generator.city_stations_pie()
    return JSONResponse(content={"chart": chart})


@app.get("/api/charts/city-stations-scatter")
async def get_city_stations_scatter():
    chart = chart_generator.city_stations_scatter()
    return JSONResponse(content={"chart": chart})


@app.get("/api/charts/top-lines-stations")
async def get_top_lines_stations():
    chart = chart_generator.top_lines_stations()
    return JSONResponse(content={"chart": chart})


@app.get("/api/charts/city-max-line-stations")
async def get_city_max_line_stations():
    chart = chart_generator.city_max_line_stations()
    return JSONResponse(content={"chart": chart})


@app.get("/api/charts/university-vs-stations")
async def get_university_vs_stations():
    chart = chart_generator.university_vs_stations()
    return JSONResponse(content={"chart": chart})


@app.get("/api/charts/transfer-stations")
async def get_transfer_stations_chart():
    chart = chart_generator.transfer_stations_analysis()
    return JSONResponse(content={"chart": chart})


@app.get("/api/charts/city-line-trend")
async def get_city_line_trend():
    chart = chart_generator.city_line_trend()
    return JSONResponse(content={"chart": chart})


@app.get("/api/charts/station-word-analysis")
async def get_station_word_analysis():
    result = chart_generator.station_word_analysis()
    return JSONResponse(content=result)


@app.get("/api/charts/university-stations")
async def get_university_stations_chart():
    chart = chart_generator.university_stations()
    return JSONResponse(content={"chart": chart})


@app.get("/api/charts/door-stations")
async def get_door_stations_chart():
    chart = chart_generator.door_stations()
    return JSONResponse(content={"chart": chart})


@app.get("/api/charts/line-comparison")
async def get_line_comparison_chart():
    chart = chart_generator.line_comparison()
    return JSONResponse(content={"chart": chart})


@app.get("/api/analysis/trends")
async def get_trends_analysis():
    df_city = data.df_city
    df_line = data.df_line
    df_station = data.df_station
    
    cities_most_lines = df_city.head(10).to_dict('records')
    
    lines_most_stations = df_line.sort_values('station', ascending=False).head(10).to_dict('records')
    
    city_summary = data.get_city_summary().head(10).to_dict('records')
    
    transfers = data.get_transfer_stations()
    transfer_by_city = transfers.groupby('city').count().sort_values('line', ascending=False).head(10)
    transfer_by_city = transfer_by_city.reset_index()
    transfer_by_city.columns = ['city', 'line_count', 'transfer_count']
    
    return JSONResponse(content={
        "cities_most_lines": cities_most_lines,
        "lines_most_stations": lines_most_stations,
        "city_summary": city_summary,
        "cities_most_transfers": transfer_by_city.to_dict('records')
    })


if __name__ == "__main__":
    uvicorn.run(
        "web.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
