# 最新卫星影像使用说明

在原管理页标题旁点「最新卫星影像」，或在「地图对比」里点「取点查日期」。页面不保存自选坐标。查询会将坐标发送到对应的 Esri 或 Earth Search 公共服务，预览会请求所选图层的瓦片。

## 每日影像

NOAA-20、NOAA-21 各提供真彩色、M11-I2-I1 与 M3-I3-M11。Aqua 提供真彩色和 7-2-1。图层遵循 [NASA GIBS](https://nasa-gibs.github.io/gibs-api-docs/access-basics/) 的 Web Mercator 瓦片网格，最高 Z9。适合看大范围变化，不能保证地面无云。

动态源需验证至少两个区域的不同有效像素，并核对 Layer-Time-Actual。Aqua 与 NOAA 动态源只接受 UTC 当天产品日，过往日期的样本仅供复核。旧 SNPP 允许展示实测历史日期。产品日滞后超过两天时，页面提供提醒，不会将它自动改为当天。未核实日期不参与优选。

每轮联网构建按波段自动选择不超过两天且未使用宽限的候选，优先日期较新者，同日优先动态源、再优先 NOAA-21。若 Aqua 动态源不可用，可以采用同波段已验证的独立固定日期图层。优选包保存在 `dist/satellite-daily.ovmap`，无合格结果时撤下。下载包不会远程改写奥维客户端内的已有图层，固定日期需要重新导入。

## 点位日期与历史对比

使用 WGS84 经纬度。可选两个版本后点「查询」，也可点「分屏对比」再开启取点。拖动平移不会触发查询。仅支持 WGS84 墨卡托底图取点，GCJ-02 图层须先切换。分屏两侧选择不同版本后可用原分割滑块对照。

[Esri 当前影像](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) 先查 3 层、再查 2 层。Wayback 根据[版本目录](https://s3-us-west-2.amazonaws.com/config.maptiles.arcgis.com/waybackconfig.json)查 4 至 7 层。结果采用 SRC_DATE 和 SRC_RES，显示元数据查询层级，不等同于当前屏幕每个像素的时间。超过 365 天提醒，未知日期保持未知。

## Sentinel-2 免费检索

每轮联网构建预取 38 个城市中心近 30 天的 [Earth Search L2A](https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a) 元数据。支持按点位和 UTC 自然日检索，最近 7、15 或 30 天均含当天。不同位置的结果分别计算。整景云量小于等于 5%、10% 或 20% 时进入低云列表，仍须检查目标所在区域是否有云。页面最多请求 100 景，发生截断时提示。离线只显示有索引的同一城市，过期记录不会进入时间窗口。

TIF 链接指向 [公开 COG](https://registry.opendata.aws/sentinel-2-l2a-cogs/) 的 10 米真彩色合成影像。下载整景可能需要较大流量。公开发布须遵守 [Copernicus 数据许可](https://sentinels.copernicus.eu/documents/247904/690755/Sentinel_Data_Legal_Notice)，注明来源、年份和处理情况。

### 奥维 XYZ 切片示例

先用 GIS 将下载的 TCI 影像裁剪到目标范围，保留地理参考并命名为 area.tif。使用支持 [gdal raster tile](https://gdal.org/en/stable/programs/gdal_raster_tile.html) 的 GDAL，在新目录运行下方命令。按需调整范围和层级。

```sh
gdal raster tile --tiling-scheme WebMercatorQuad --convention xyz --min-zoom 8 --max-zoom 14 --format PNG area.tif tiles
```

用可访问的自有静态服务托管 tiles 目录，奥维自定义地图选择 Web Mercator、XYZ、256 像素、PNG，路径示例为 `/tiles/{$z}/{$x}/{$y}.png`。替换为实际主机和路径。本项目不会自动下载、上传或托管整景影像。
