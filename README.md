# coral-ocr

TMach 系统的 **OCR 识别服务**（原仓库名 `coral-ocr`，分支 `gpus`）：基于 [chineseocr_lite](https://github.com/ouyanghuiyu/chineseocr_lite) 精简的 Flask + PyTorch 服务，只做横排文字检测与识别。输入图片返回文字与坐标框；可传 `words` 做快速定位。

## 模块地图

| 仓库 | 角色 |
|---|---|
| [cedar](https://github.com/xiaochuanzheng35-lang/cedar) | 前端 · Cedar 管理端（Vue 2） |
| [cypress](https://github.com/xiaochuanzheng35-lang/cypress) | 前端 · Cypress 作业编辑端（Vue） |
| [reef](https://github.com/xiaochuanzheng35-lang/reef) | 后端 · 逻辑控制中心（Django + PostgreSQL） |
| [coral](https://github.com/xiaochuanzheng35-lang/coral) | 机器人端 · 控制模块（Flask） |
| **coral-ocr（本仓库）** | OCR 识别服务（PyTorch，端口 8089） |
| [ocr-db](https://github.com/xiaochuanzheng35-lang/ocr-db) | OCR 模型与推理库（ONNX / ncnn） |
| [wavecut](https://github.com/xiaochuanzheng35-lang/wavecut) | 部署编排（docker-compose） |

## 技术栈

- Python（镜像 `pytorch/pytorch:1.9.0-cuda11.1-cudnn8-runtime`）、Flask 1.1 + Flask-CORS、gunicorn 20（`0.0.0.0:8089`，1 worker，timeout 600）
- 模型：PSENet 检测（mobilenetv2）+ CRNN 识别（默认 `lite_lstm`，可切 `lite_dense` / `full_lstm`），权重在 `models/*.pth`（5 个文件约 98 MB，由 Git LFS 管理）
- Redis 作为任务队列（可选，`redisMQ/redisbase.py`，经 `REDIS_PASSWORD` / `REDIS_IP` 连接）

## 目录结构

```
app.py               Flask 路由：GET /test（测试页）、POST /ocr
model.py             推理入口 text_predict(image_array, searching_words, is_second)
config.py            阈值与模型路径（score_threshold、pse_long_size、crnn_type 等）
psenet/ crnn/        检测与识别网络
models/              psenet_lite_mbv2.pth、crnn_lite_lstm_dw_v2.pth、crnn_lite_dense_dw.pth、ocr-lstm.pth、ocr-dense.pth
redisMQ/             Redis pub/sub 任务消费
templates/test.html  测试页；test_imgs/ 样例图
gunicorn.py          启动配置（8089，日志在 log/）
Dockerfile           GPU 镜像，ENTRYPOINT gunicorn app:app
```

## 接口

- `GET /test`：上传测试页
- `POST /ocr`：`multipart/form-data`（`image_body` 文件，或 JSON `image_path`），可选 `words`、`is_second`；返回 JSON（`status`、识别文本、坐标，以及可视化 base64 `img_detected`），失败时 `status_code` 为 3000 / 3001

## 运行

```bash
# 本地（需 PyTorch 与 CUDA/CPU 版 torch、opencv 等）
pip install -r requirements.txt
gunicorn -c gunicorn.py app:app        # http://<host>:8089/test

# 镜像（宿主机需 nvidia-container-toolkit）
docker compose up -d --build
```

`requirements.txt` 是历史环境冻结（含 notebook 等开发包，torch 由基础镜像提供），必要时按 PyTorch 1.9 + CUDA 11.1 对齐。

## 大文件（Git LFS）

`models/*.pth` 由 Git LFS 管理（见 `.gitattributes`）。首次使用前安装一次 Git LFS，然后正常克隆即可自动拉取权重：

```bash
git lfs install        # 每台机器一次
git clone https://github.com/xiaochuanzheng35-lang/coral-ocr.git
```

若克隆后 `models/*.pth` 只有一百多字节，说明未安装/未启用 Git LFS，执行 `git lfs install && git lfs pull` 即可恢复；`git lfs ls-files` 可查看 LFS 文件清单。

## 环境变量（公开仓库，凭据已脱敏）

| 变量 | 用途 | 位置 |
|---|---|---|
| `REDIS_PASSWORD` | Redis 密码（`REDIS_IP` 默认 `172.19.0.3`） | `config.py` |
| GitLab 克隆密码占位 `CHANGE_ME` | 内网部署脚本 | `build.py` |

## 说明与许可

- 上游 chineseocr_lite 为 GPL-2.0；本仓库未附 LICENSE 文件，对外分发或修改前请确认许可义务。
- `__pycache__` 已从跟踪中移除并加入 `.gitignore`。
- 历史 README 中的环境版本与更新日志见 [CHANGELOG.md](CHANGELOG.md)。
