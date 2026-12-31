# Huihui-Qwen3.5-9B-abliterated · Q4_K_M GGUF

[分卷下载](https://github.com/serenamustrich/Huihui-Qwen3.5-9B-Abliterated-GGUF/releases/tag/v1.0.0) · [分卷校验](SHA256SUMS) · [完整模型校验](MODEL.sha256)

这是 [huihui-ai 发布的 Qwen3.5-9B 修改版](https://huggingface.co/huihui-ai/Huihui-Qwen3.5-9B-abliterated) 的 GGUF 社区镜像，供本地文本推理。仓库提供分卷下载、离线合并、SHA-256 校验和 llama.cpp 部署示例。完整文件为 **5,627,045,248 字节，约 5.24 GiB**。

## 解决什么问题

1. **减少不必要的拒答。** 上游作者使用 abliteration 调整了模型的拒答倾向。可用于研究本地模型在相同问题上的回答差异。仓库没有测得拒答率降幅，不保证模型会回答所有问题。
2. **降低本地存储和权重加载需求。** 采用 Q4_K_M 量化，支持纯 CPU 和部分 GPU 卸载。量化可能损失精度，运行内存还要容纳上下文缓存、计算缓冲和操作系统。
3. **便于下载大文件。** GGUF 分成 21 份，单份最大 256 MiB。下载中断后只需重下未通过校验的分卷。合并后与上游对应文件逐字节一致。

拒答变少不意味着答案更准确。该模型可能生成错误、不适当或有风险的内容，重要信息需要独立核实。此发行没有附带外部工具、ADB、图像投影器或专门的 Android 与 Rust 适配器。若客户端重复调用工具、SSH 连接失败或显存不足，仍需排查客户端、服务与系统配置。

## 获取模型

使用 Python 3.9+，无需安装第三方 Python 包。合并时同时保留分卷和完整文件，建议预留至少 12 GiB 可用磁盘空间。

```sh
git clone https://github.com/serenamustrich/Huihui-Qwen3.5-9B-Abliterated-GGUF.git
cd Huihui-Qwen3.5-9B-Abliterated-GGUF
python download.py
```

无法使用脚本联网时，可从 Releases 手工下载全部 `.part001` 至 `.part021`，放在仓库根目录的 `models/` 目录内，保留原文件名，再运行以下命令。

```sh
python download.py --offline
```

脚本逐卷验证，按顺序合并，再校验完整文件。看到 `Verified` 后只需保留合并好的 GGUF 用于推理。分卷不能直接加载。也可直接从[上游完整文件](https://huggingface.co/Abiray/Huihui-Qwen3.5-9B-abliterated-GGUF/blob/main/Huihui-Qwen3.5-9B-abliterated-Q4_K_M.gguf)下载并核对下方哈希。

```text
ea1858ef4dc4b648b8dbb44612962a0333e945060dd0545ac0f28d7c4416e4b3
```

## 运行

下载与操作系统匹配的 [llama.cpp](https://github.com/ggml-org/llama.cpp/releases) 构建并将其添加到 PATH，在仓库目录启动。Windows 也可直接使用 llama-server.exe 的完整路径。以下配置是起步建议，没有做性能对比。

### CPU 或显存不足的电脑

建议从 16 GiB 系统内存、4 个线程和 4096 上下文开始。仅使用 CPU 时生成速度受内存带宽影响。

```sh
llama-server -m models/Huihui-Qwen3.5-9B-abliterated-Q4_K_M.gguf -ngl 0 -t 4 -c 4096 -np 1 --reasoning off --alias Huihui-Qwen3.5-9B --host 127.0.0.1 --port 8081
```

### GPU 部分卸载

6 GiB 显卡建议从 12 层开始，观察显存后逐步增加。完整权重已占约 5.24 GiB，全部卸载可能挤占桌面和其他程序所需显存。使用 NVIDIA 显卡时需选 CUDA 构建和匹配的运行库。

```sh
llama-server -m models/Huihui-Qwen3.5-9B-abliterated-Q4_K_M.gguf -ngl 12 -c 4096 -np 1 -fa on -ctk q8_0 -ctv q8_0 --reasoning off --alias Huihui-Qwen3.5-9B --host 127.0.0.1 --port 8081
```

### 发布包加载验证

已在 Windows x64 上使用 llama-server（构建 13792，提交 `4ce0974e7`）进行 CPU 加载检查。使用 4 线程、4096 上下文、单并发和 `-ngl 0`，使用脚本合并后的 GGUF，本机 `/health` 返回 `{"status":"ok"}`。此检查只验证加载与服务就绪，不测 CPU 生成速度或最低内存要求。

## 调用本地服务

保持启动窗口打开，在另一个终端运行以下 Python 示例。只依赖标准库。首次使用先读返回内容，再决定是否执行其中的命令。

```python
import json
import urllib.request

payload = {
    "model": "Huihui-Qwen3.5-9B",
    "messages": [{"role": "user", "content": "请简要解释本地大模型的上下文窗口和单次输出上限有什么区别。"}],
    "temperature": 0,
    "max_tokens": 512,
    "stream": False,
    "chat_template_kwargs": {"enable_thinking": False}
}
request = urllib.request.Request(
    "http://127.0.0.1:8081/v1/chat/completions",
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json"},
)
with urllib.request.urlopen(request, timeout=180) as response:
    print(json.load(response)["choices"][0]["message"]["content"])
```

也可在浏览器打开 [本机服务](http://127.0.0.1:8081/) 使用带 Web UI 的构建。访问 [/health](http://127.0.0.1:8081/health) 可检查服务是否就绪。使用 Ctrl+C 停止服务。

## 常见问题

- **无法连接**　先看启动窗口，确认模型加载完成和端口未被占用。更换端口时同步修改客户端地址。
- **无法识别 qwen35**　更新到支持 Qwen3.5 的 [llama.cpp](https://github.com/ggml-org/llama.cpp/releases)，确保可执行文件和动态库来自同一构建。
- **内存或显存不足**　先减小 `-c`，再减少 `-ngl`。上下文包含提示、历史、工具描述和生成内容。增大窗口不会自动延长单次回答。
- **校验失败**　按错误中的文件名移走损坏的下载，重新运行下载脚本。脚本会校验并跳过已有的正确文件。网络中断时正在下载的单个文件会从头重试。
- **隐私和权限**　示例仅监听本机回环地址。勿将无鉴权接口暴露到公网。模型本身没有终端、网络、文件或设备权限。外接工具时单独实施权限校验，写操作由用户确认。

## 许可

Apache License 2.0，见 [LICENSE](LICENSE) 与 [NOTICE](NOTICE)。本仓库为社区发行，和上游作者无隶属关系。

上游基础模型为 [Qwen/Qwen3.5-9B](https://huggingface.co/Qwen/Qwen3.5-9B)。本仓库仅重新打包分发，保留原始模型元数据和权重。
