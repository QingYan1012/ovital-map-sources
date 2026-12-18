# ⚡ Cloudflare Workers 谷歌卫星图源国内直连反代（3 分钟免费部署）

通过 Cloudflare Workers（免费版每日 **100,000 次**瓦片请求，自带全球边缘缓存 7 天）+ 绑定一个**自己的域名**，即可让**手机和电脑版奥维互动地图无需代理直接高速加载谷歌卫星影像与路网叠加层**。

> ⚠️ **关键提示**：`*.workers.dev` 默认子域名在中国大陆被阻断，必须绑定你自己的自定义域名（例如 `tiles.yourdomain.com`）才能在国内免代理直连！

---

## 第一步：部署 Worker（网页 2 分钟搞定，无需安装任何工具）

1. 登录 [Cloudflare Dashboard](https://dash.cloudflare.com/) → 左侧菜单 **Workers & Pages** → **Create** → **Create Worker**。
2. 随便起个名字（如 `ovital-google-tile-proxy`）→ 点击 **Deploy** → **Edit Code**。
3. 把本目录的 [`worker.js`](worker.js) 全部内容复制粘贴覆盖进去，点击右上角 **Deploy**。
4. **绑定自定义域名（国内直连关键一步）**：
   - 进入该 Worker 的 **Settings → Domains & Routes → Add → Custom Domain**
   - 填入你在 Cloudflare 托管的域名子域（例如 `tiles.yourdomain.com`），等待 10 秒自动签发 HTTPS 证书。
5. **（必做）设置个人专属访问密钥（默认强鉴权，未配置密钥拒绝服务）**：
   - 本脚本采用 **Fail-Closed（默认关闭开放访问）** 设计：**仓库中不包含任何密钥**，每个部署者必须在自己的 Cloudflare Worker 控制台单独配置 `ACCESS_KEY` 才可使用，确保仅限部署者本人私有访问。
   - 在 **Settings → Variables and Secrets → Add** 中添加一个 Secret：
     - Variable name: `ACCESS_KEY`
     - Value: 你自定义的随机字符串（如 `my888secret`，请勿提交到任何公开仓库）
   - 保存后点击 Deploy。

（如果你本机装有 Node.js，也可以直接在本目录执行 `npx wrangler deploy` 一键部署。）

---

## 第二步：验证部署成功

浏览器访问 `https://tiles.yourdomain.com/health`，看到以下输出即成功：
```json
{"ok":true,"service":"ovital-google-tile-proxy"}
```

---

## 第三步：一键生成你的专属奥维二维码（两种方式任选）

### 方式 A：在线网页直接生成（无需命令行）
打开在线门户 https://qingyan1012.github.io/ovital-map-sources/ → 找到 **「⚡ 自建 Cloudflare Workers 国内直连谷歌专属二维码生成器」** → 填入你的域名（如 `tiles.yourdomain.com`）和 ACCESS_KEY（必填，与 Worker Secret 一致） → 立即生成全部 6 张奥维扫码二维码，用 PC/手机奥维「扫描二维码」即可秒速导入！

### 方式 B：本地命令行一键生成 6 张 PNG 二维码（输出目录已加入 `.gitignore`，绝不会被推送到公开仓库）
```bash
python -m ovital_sources build-proxy-qr --host tiles.yourdomain.com --key 你的个人密钥 --verify
```

生成的 6 张二维码（位于 `dist/qr/custom-proxy/`）：
- **`831` + `830`**：【自建直连】谷歌无偏移 WGS84 卫星 + 谷歌透明路网（自动绑定叠加 `831`）
- **`832`**：【自建直连】谷歌无偏移 WGS84 卫星混合（单层省额度备用）
- **`841` + `840`**：【自建直连】谷歌 GCJ-02 卫星 + **高德国内直连极速透明路网**（自动绑定叠加 `841`，路网直接走高德不消耗 Worker 额度！）
- **`842`**：【自建直连】谷歌 GCJ-02 卫星混合（单层省额度备用）

---

## 支持的瓦片路径

- `/vt`：Google `lyrs=s|y|h|m|p|t` 矢量/卫星瓦片（坐标为纯数字）
- `/kh`：Google Earth khms 卫星瓦片
- `/bing`：Bing 动态/ecn 卫星与混合瓦片（`?q=<quadkey>&it=A|A,G,L|G,L`）
- `/esri`：Esri World Imagery / Clarity / Transportation（`?layer=imagery|clarity|transport&z=&y=&x=`）
- `/health`：健康检查（无需密钥）

## 🔒 安全特性
- **严格路径白名单**：仅允许 `/vt`（`lyrs` 限制为 `s/y/h/m/p/t`，坐标必须纯数字）和 `/kh`，拒绝一切其他路径，杜绝被滥用为开放代理。
- **7 天边缘缓存**：同一区域瓦片命中 Cloudflare 边缘缓存直接秒回，显著加快加载速度并降低回源压力。
