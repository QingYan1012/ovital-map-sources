# 瓦片路径采集和验证

在独立副本中运行以下命令。构建会改写副本中的 dist 和部分状态文件。

    python -m unittest discover -s tests
    python -m ovital_sources build --no-remote --skip-probe

第二条命令只检查本地构建流程。需要联网采集和测活时，在副本中运行 python -m ovital_sources build 并检查 dist/discovery-report.json，再决定是否发布。

## 配置

在 data/discovery_seeds.json 的 web_feeds 中设置 name、type 和 url。支持 wmts、arcgis、tilejson、geojson、json、qgis_xml 和 text_urls。WMTS 可用 layers 指定图层标识并用 max_sources 控制数量。ArcGIS 需要缓存型 MapServer 的 JSON 元数据地址。只解析兼容的 Web Mercator 栅格矩阵。时间维度使用服务声明的默认值。部分区域有限制的图层仍须逐区域检查。

GitHub 关键词按 UTC 半日轮换，每轮最多十个关键词。仓库名额在新发现和较久未检查的历史仓库之间交替分配。外部清单不导入 MapID。仅对可信的本地订阅回读启用 preserve_ids。

## 统计口径

- collected 是 parsed 和 rejected 之和，按解析器识别的候选计数。上游清单的原始行数、未选中的图层、超出采集上限的记录不在统计范围内。
- reasons 记录各类原因。events 是其中的请求、文件或文档错误等，不计入 rejected。
- parsed 分为 retained、duplicates 和 excluded。去重后仅给胜出的来源记一次测活结果。
- new 按与上次订阅不同的规范化路径计数。previous_pool 为 false 时缺少历史基准，全部保留项均计为新增。
- passed 和 failed 来自测活流程，deferred 表示健康记录触发暂缓，not_tested 表示未测。跳过测活不会计为成功。测活结果与健康宽限期后的发布数量可能不同。
- 路径不同可能对应同一影像。加入正式订阅前需复核服务条款、覆盖范围、坐标和目标网络可用性。
