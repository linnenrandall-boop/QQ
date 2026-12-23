# 北京新房项目地图 V1 · 方案 B

这份源码和同包的单文件地图对应同一个版本，含朝阳区中海安缇北京的轮廓修正及全市地铁方案 B。原图项目数据和车站状态沿用本版地图快照。此包未把另做的房懂懂选样资料写入地图。

## 直接打开

解压后，用浏览器打开 [dist/北京新房项目地图V1版.html](dist/北京新房项目地图V1版.html)。仅查看时也可以单独复制这个 HTML，不需要安装软件或启动服务器。联网时页面请求高德卫星或街道瓦片。离线可用内嵌的低分辨率卫星概览及项目、轨道、区界数据，不能获得相同的近景细节。

[桌面示例](docs/desktop.png) · [手机示例](docs/mobile.png) · [本版轮廓核对表](docs/轮廓核对表.csv)

## 修改并生成地图

1. 在编辑器中打开整个工程目录，修改 `src`、`data` 或 `assets` 下对应文件。文本用 UTF-8 保存。
2. 使用 Python 3.9 或更新版本。在 Windows 上双击 `build.cmd`，或在工程根目录执行下方命令。生成地图只使用标准库，不需要下载依赖或申请密钥。
3. 生成结果会替换工程内 `dist` 里的同名 HTML。刷新浏览器即可查看。若只改了成品，下次构建会覆盖这些改动。

```shell
python build.py
python build.py --check
```

第二条命令只比对文件，不写入地图。其他系统上可将 `python` 换成 `python3`。如需通过本机 HTTP 调试，在根目录运行 `python -m http.server 8000 --bind 127.0.0.1 --directory dist`，然后打开 http://127.0.0.1:8000/ 并点击地图文件。公开部署时只需将成品放入自己的静态网站，可改名为 `index.html`。源码包本身未发布到公网。

## 文件导航

| 修改内容 | 文件 | 查找位置 |
|---|---|---|
| 案名、地址、板块、补充来源、中心点、地块 | `data/projects.json` | 按 `i` 或 `name` 搜索 |
| 地铁名称、线路颜色、站名、站位、走向、状态 | `data/rails.json` | 每条线路或区段一项 |
| 市界及行政区分界 | `data/boundaries.json` | 第 1 组市界，第 2 组内部边界 |
| 板块范围、浅金线和文字 | `src/boundaries.js` | `sectors`、`goldLayer`、`plateText` |
| 主界面、按钮、信息面板容器 | `src/index.template.html` | HTML 骨架 |
| 红色案名、控件配色和手机布局 | `src/styles.css` | `.tag`、`.inplot`、媒体查询 |
| 视图状态、坐标投影和项目初始化 | `src/core.js` | `pos`、`pix`、`projects` |
| 蓝色列车、绿色换乘、彩色线路标牌 | `src/metro.js` | `stationArtFor`、`transferAt`、`routeBadge`、`shieldRail` |
| 地铁搜索、单线与车站面板 | `src/rail-panel.js` | `menuAll`、`panelLine`、`panelStation` |
| 底图、缩放、轮廓填色 | `src/map.js` | `tile`、`jump`、`paint` |
| 案名居中、避让、字号 | `src/labels.js` | `plotBox`、`projectLabels` |
| 项目资料卡、目录、拖动、触控 | `src/interface.js` | `choose`、`listing`、指针事件 |
| 项目原图局部放大图 | `assets/thumbs/` | `001.webp` 到 `340.webp` |
| 离线概览图 | `assets/citylow.jpg` | 地理覆盖范围在 `src/core.js` 的 `nw`、`se` |
| 组装和检查 | `build.py` | `MODULES` 的文件顺序与地图依赖一致 |

模板需要先构建。JS 文件按顺序共用一个作用域。请保留 HTML 和 JS 里的双 @ 占位符及其紧邻的 null。脚本会把样式、脚本、JSON、WebP 和 JPEG 内嵌到一个文件。无需前端框架或数据库。

## 数据维护

- 地图含 311 个楼盘类条目和 29 宗已成交地块。项目编号 `i` 从 1 开始，须与数组位置和缩略图编号一致。比如 154 对应中海安缇北京和 `154.webp`。修改现有项目时保留编号，尽量不重排数据。
- `center` 是标签参考点，`rings` 是多段独立地块的顶点数组，均按 GCJ-02 的经度、纬度顺序保存。`xy` 是参考图像素位置，`baidu` 是百度坐标。更改位置时同步核对跳转地址、轮廓及说明。不要用像素坐标替代经纬度。
- `status` 标明匹配轮廓、示意范围或位置待核，`approx` 影响轮廓表现。楼盘类条目中有 53 条标为位置待核。图中边界仅用于参考，核对表记录原有依据，不会在常规构建时自动改写。
- 新增项目时复制字段完整的记录，在末尾追加连续编号，配好同号 WebP。同步检查模板及目录中的 311、29、340 等固定文案和依赖编号的布局逻辑。
- 轨道数据含 42 条线路或区段，含在建、规划和预留。659 条线路站点记录按站名合并为 502 个站名。`n` 为名称，`c` 为颜色，`k` 依次用 0、1、2 表示运营、在建、规划。每个 `s` 元素为站名、经度、纬度组成的数组，`g` 为线路折线数组。站名相同的不同线路会合并，当前换乘判断只计算已运营且未标封站的线路。
- 线路顺序影响环线判断及总览标注。变更时联查 `metro.js` 和 `rail-panel.js` 中的线路索引、封站及特殊站名提示。全市总览会按空间避让，放大或点击线路后显示更多站点。

## 可选工具

- [地理数据复算说明](tools/geo/README.md)介绍轮廓、市区边界、轨道等的准备脚本。日常构建直接使用 `data`，不需要运行这些工具。
- 可选浏览器回归测试位于 `tests/browser.cjs`。安装 Node.js 后进入 `tests` 目录，运行 `npm install`、`npx playwright install chromium` 和 `npm test`。已有 Edge 或 Chromium 时可设置环境变量 `BROWSER_PATH` 指向浏览器可执行文件，跳过下载浏览器。测试截图写到根目录的 `artifacts`。测试基于本版案名、编号和线路，增删数据后请同步调整断言。
- `SHA256SUMS.txt` 记录原始交付包中的文件校验值，用于检查复制或解压完整性。修改工程后会与原值不同。

## 数据来源与限制

项目原图局部来自用户提供的图一。项目资料来源在 `projects.json` 的 `fang`、`more`、`proof`、`osm` 和核对表中。线路资料参考链接见 `rails.json` 的 `url` 和地图的线路菜单。在线底图调用高德地图，离线卫星概览采用经处理的 Copernicus Sentinel-2 影像，边界及部分几何数据参考 [OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)。本包保留页面标注。第三方地图服务、影像、项目原图及第三方数据的权利和使用条件由各来源决定，公开发布前请核实相应授权和署名要求。
