# 优化说明（实现记录）

## 未做：把 dist/ 拆到独立分支

未拆。原因：

- GitHub Pages 当前从本仓库 `docs/` 发布，门户与 CDN/Raw 链接都指向 `main` 上的 `dist/`（如 jsDelivr `@main/dist/...`）。
- 拆分支会打断现有订阅 URL、二维码包链接与 Actions 推送路径，需要同步改 Pages 配置与所有对外链接。
- 已用延迟分桶、稳定多重影像排序、`material_diff` 跳过纯易变字段提交，从源头降低 `dist/` 噪音。

## 天地图 HTTP 418

公开信息表明 418 常见于反爬/区域策略或 key 受限，不能单凭 CI（海外 runner）一次 418 判定源已死。`http_418` 不在硬失败列表；长期失败会走探测降频（backoff）。
