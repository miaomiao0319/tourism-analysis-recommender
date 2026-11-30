# 山河图鉴 · 偏好推荐

## Windows 双击启动

Windows x64 用户克隆仓库后双击根目录的 `Start-Shanhe-Atlas.cmd`。首次启动需要联网，脚本会下载并校验 uv，安装 Python 与项目依赖并构建页面。若电脑没有兼容的 Node.js 和 npm，脚本也会下载并校验项目指定版本。工具和 Windows 虚拟环境保存在本项目的 `.runtime`，便于与 WSL 环境同时使用。

新克隆没有 `.env` 时使用仓库自带的演示样本，可直接操作推荐、查询和统计，无需安装 MySQL。要使用真实数据，先准备可访问的 MySQL 和已导入的 ready 批次，再按下文配置 `.env`。配置 `DB_UNIX_SOCKET` 时，启动器用 WSL 中已安装网页依赖的项目 `.venv` 运行后端。可以在本地 `.env` 中用 `SHANHE_WSL_DISTRO` 和 `SHANHE_WSL_USER` 指定发行版和有权连接 MySQL 的 Linux 用户，省略时使用 WSL 默认配置。

从 GitHub 下载 ZIP 时，先解压整个仓库再双击。已配置真实库的电脑也可在仓库目录运行 `.\Start-Shanhe-Atlas.cmd -Demo`，直接打开演示样本。

启动器每次从当前目录的源码构建网页。配置端口已有服务时，新实例使用空闲端口。窗口显示实际网址后会尝试打开默认浏览器。保留命令窗口，按 Ctrl+C 停止服务。

## 先看页面

交付包中的 `Shanhe_Atlas.html` 可以用新版 Edge、Chrome、Firefox 或 Safari 打开。离线版使用 3 条构造样本，地区、兴趣和排序偏好的组合结果来自演示服务预先保存的推荐响应。导航栏的“数据说明”标明样本类型。

## 在电脑上启动 Flask 演示

项目使用 Python 3.11.18、Node 22.23.3。以下命令从仓库根目录在 Linux 或 WSL 执行。解压交付包后已有 `frontend/dist`，可直接跳过两条 npm 命令。

```bash
uv sync --locked --group web --group dev
npm --prefix frontend ci
npm --prefix frontend run build
.venv/bin/python -m scripts.web --demo
```

浏览器打开 <http://127.0.0.1:5000>。选择一个地区或兴趣类型后点击“查看推荐”。点击“景点详情与来源”可查看资料出处。

修改前端时，另开终端从根目录运行 `npm --prefix frontend run dev`，打开 <http://127.0.0.1:5173>。开发服务器将 API 请求转给 Flask。页面横幅为本项目生成的山景氛围图。

## 接 A 的真实数据

在可访问项目 MySQL 的机器上按根目录 `.env.example` 填写本机 `.env`。设置 DB_HOST、DB_PORT、DB_NAME、DB_USER、DB_PASSWORD 和 ACTIVE_BATCH_ID。若使用 A 的本机 Unix socket 账号，可像 A 的导入程序一样设置 DB_UNIX_SOCKET，并在有权限的系统用户下运行。使用 A 已校验的只读账号，数据库密码留在本机。

最终演示批次为 `atlas_clean_20261126_02`。在目标机确认批次为 ready 后运行下列命令。

```bash
.venv/bin/python -m scripts.web
```

默认浏览器地址为 <http://127.0.0.1:5000>。服务从当前配置读取主机和端口。需要用 WSGI 演示时，可使用项目约定的 Gunicorn 入口，例如 `.venv/bin/gunicorn --workers 1 --bind 127.0.0.1:5000 'backend.app:create_app()'`。

先看“数据说明”中的真实批次 ID 和数据量，再选择地区或兴趣类型，核对推荐结果和理由。若未连接数据库或未配置 ready 批次，页面会提示原因并提供“重新连接”。

## 修改入口

| 内容 | 文件 |
| --- | --- |
| 页面布局、筛选状态、结果卡与详情弹窗 | `frontend/src/App.vue` |
| 桌面与手机样式 | `frontend/src/style.css` |
| 网络请求 | `frontend/src/transport.js` |
| Flask 应用、只读连接、错误映射 | `backend/app/web_app.py` |
| health、dataset、recommendations、景点详情 | `backend/app/routes/recommendations.py` |
| 独立演示样本 | `scripts/web_sample.py` |

从根目录运行 `.venv/bin/python -m unittest discover -s tests -p test_web_recommendations.py` 验证接口。需要重新导出独立 HTML 时，先安装前端依赖，再运行 `.venv/bin/python -m scripts.build_web_preview .runtime/Shanhe_Atlas.html`。

## 景点查询与统计展示

“景点查询”调用 `GET /api/v1/attractions`，支持名称子串、地区、等级、类型和服务端分页，结果按名称排序。点击记录读取详情与来源。“景点分布”调用 `GET /api/v1/statistics`，逐页取得同批 Spark SQL 分组，展示省级分布、城市数量前十和等级分布。地图点击有记录的省份可进入查询页并带上该省份筛选。

地图使用本地的 Natural Earth Admin 1（1:50m，natural-earth-vector v5.1.2）。`frontend/src/assets/provinces.json` 选取本项目覆盖的 31 个省级地区、保留名称和简化精度的坐标。通过当前批次地区字典的中文省名匹配；无法匹配的分组另列。地图仅表示本数据集的统计覆盖范围。来源与使用条款：[源文件](https://github.com/nvkelso/natural-earth-vector/blob/v5.1.2/geojson/ne_50m_admin_1_states_provinces.geojson)、[公共领域条款](https://www.naturalearthdata.com/about/terms-of-use/)。

六个接口可在 A 运行网站的机器上一键核对。将批次参数替换成 A 当前选定的 ready 批次，执行：

```bash
.venv/bin/python -m scripts.verify_web --expected-batch atlas_clean_20261102_02
```

仅在本机演示新页面时可运行 `.venv/bin/python -m scripts.web --demo`。若要用 Gunicorn 验证同源构建和重启，可在测试目录运行 `.venv/bin/gunicorn --workers 1 --bind 127.0.0.1:5000 'scripts.web:create_demo_app()'`，其批次为 test_c_travel_guide。正式部署入口仍为 `backend.app:create_app()`。
