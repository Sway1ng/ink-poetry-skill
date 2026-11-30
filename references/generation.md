# 图像生成调用

脚本使用 Python 标准库，向 OpenAI 兼容的 `POST /images/generations` 发送 JSON，并保存返回的 `data[0].b64_json`。它支持文本生成，不上传参考图和掩膜。服务可能采用不同字段或响应格式，实际以服务文档为准。

## 配置

在当前进程安全设置 `OPENAI_API_KEY`，不要把密钥写入项目或聊天。`OPENAI_BASE_URL` 默认为 `https://api.openai.com/v1`。项目现有配置曾使用 `https://apinebula.ai/v1` 和 `gpt-image-2.6`，这是第三方兼容服务配置，使用前由用户自行设置 `OPENAI_BASE_URL` 并确认其账户、模型和接口可用性。`IMAGE_MODEL` 可覆盖默认模型，也可用 `--model` 指定。此前对话中的 `gpt-image-2.6` 可能是服务方模型标识，本项目未验证其官方可用性。

PowerShell 示例，密钥通过安全方式自行设置后执行：

```powershell
$env:OPENAI_BASE_URL = 'https://apinebula.ai/v1'
python scripts/generate.py --prompt-file prompt.txt --out output/painting.png --quality high --size 1536x1024 --record-file output/run.json
```

调用会发送提示词到所选服务，且可能产生费用。图片只在成功解码并检查 PNG 文件头后保存。目标文件已存在时脚本报错，可选择新文件名。不要在自动化流程中无条件重试请求，失败可能已经产生计费。脚本不会记录密钥。记录文件含提示词，用户可自行决定是否保存及公开。

CLI 选项 `--base-url`、`--model`、`--quality`、`--size` 可以覆盖环境或默认设置。服务方不支持某个参数时，请根据其文档调整，勿静默切换模型。`--out` 必须以 `.png` 结尾，脚本请求 PNG，其他响应格式或 URL 返回需要适配后才能使用。
