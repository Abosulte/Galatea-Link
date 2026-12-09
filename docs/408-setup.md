# Galatea Link 408 使用指南

本分支支持 Galatea Core 的 V4 修订 17。修订 17 的 PTH 和 ONNX 仍按真实协议身份校验。默认 408 快速配置用 CPU ONNX，Windows、Linux 与 Linux 容器可使用相同的 GKG。Link 作为 AI 玩家连接由 YGOPro 兼容服务端裁定的房间。

## 本机使用

准备 408 Core 导出的 ONNX GKG，以及训练用的 `cards.cdb`。GKG 最好带一个或多个 408 YDK 附件。来自 Core 的 `408-iter-30.gkg` 已用实际模型验证。

Linux

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-onnx.txt
.venv/bin/python scripts/link408.py setup --package /path/to/model.gkg --cdb /path/to/cards.cdb
.venv/bin/python scripts/link408.py start
```

Windows PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-onnx.txt
.\.venv\Scripts\python.exe scripts\link408.py setup --package C:\408\model.gkg --cdb C:\408\cards.cdb
.\.venv\Scripts\python.exe scripts\link408.py start
```

打开 [本机 Link WebUI](http://127.0.0.1:8765)。首次导入后已有模型和卡组选择。默认服务器 `127.0.0.1:7911` 是本地预设地址。选好实际房间后，在 WebUI 填写服务器地址、端口和房间参数，并选择 AI 的构筑，使用 **core_only** 启动。真人通过能加入同一房间的客户端进入。配置保存在 `data/408`。`setup` 支持 `--host`、`--port` 或 `--data-dir`。更新模型通过 WebUI 导入新的 GKG，再重新选择并启动会话。

## Linux 服务器

安装 Docker 后可本地构建 `docker build -t galatea-link:408 .`。如果从 Actions 下载服务器镜像，先运行 `docker load -i link408-server-image.tar.gz`。将已准备好的完整数据目录复制到服务器后运行：

```bash
docker run --rm --name galatea-link-408 --network host \
  -v "$PWD/data/408:/data" \
  --entrypoint python galatea-link:408 scripts/link408.py start --data-dir /data
```

该方式使用 Linux 主机网络，WebUI 按默认配置只在服务器的回环地址监听。通过 SSH 转发本机端口：

```bash
ssh -L 8765:127.0.0.1:8765 user@server
```

模型和卡库的部署目录由用户单独传输。生成代码包和容器镜像的 Actions 不包含本机模型、用户构筑或配置文件。

## 房间和客户端

MDPro3、YGOPro 和 SRVPro 来自不同项目，连接能否成立取决于房间使用的 YGOPro 协议和服务端实现。先用真人客户端确认可以加入房间。让服务器使用正确的 408 内核、旧效果 Lua、2006.3 禁限表和卡库，再把 Link 作为 AI 玩家加入同一房间。GKG 提供模型和推理语义，房间规则由服务端执行。

本机验证覆盖真实 408 PTH 和 ONNX、GKG5 导入、WebUI 健康检查，以及模拟服务器上真实 TCP 的多阶段合法响应。尚无现成的 408 房间可用于验证指定客户端与 SRVPro 的端到端互通。
