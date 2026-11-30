# 诗意入画

诗意入画是一个 Codex skill，帮助用户把诗词、意象或自然语言描述转化为中国画。它通过交流补充画面需求，分析名画或流派的构图、笔墨与设色，编写图像提示词，并调用兼容的图像生成服务。

## 功能

- 从诗词或描述中提取主体、空间关系和意境。
- 根据需要询问画幅、情绪、笔墨和参考风格，也可以直接指定或交由助手决定。
- 将参考画作、画家或流派的视觉特征转化为提示词，并根据反馈迭代。
- 使用可配置的图像接口生成 PNG 图片，按需保存提示词和生成参数。

## 环境要求

- 支持技能目录和 `SKILL.md` 的 Codex 环境。
- Python 3.9 或更高版本。生成脚本使用 Python 标准库，无需安装额外依赖。
- 可访问的图像服务和 API 密钥。服务需要支持 OpenAI 兼容的 `POST /images/generations`，并在响应中提供 `data[0].b64_json`。

## 安装

将仓库克隆到 Codex 的用户技能目录，保持项目内部目录结构。下面的命令使用默认技能目录。

Windows PowerShell

```powershell
git clone https://github.com/Sway1ng/ink-poetry-skill.git "$HOME\.codex\skills\ink-poetry"
```

macOS 或 Linux

```bash
git clone https://github.com/Sway1ng/ink-poetry-skill.git "$HOME/.codex/skills/ink-poetry"
```

如果使用自定义 `CODEX_HOME`，请将仓库放在该目录下的 `skills/ink-poetry`。重新启动 Codex 或重新加载技能后，可通过 `$ink-poetry` 调用。

## 配置图像服务

在启动 Codex 的环境中设置下列变量，按所用服务的文档填写地址和模型名称。

| 变量 | 用途 | 默认值 |
| --- | --- | --- |
| `OPENAI_API_KEY` | 图像服务密钥 | 必填 |
| `OPENAI_BASE_URL` | API 基础地址，通常以 `/v1` 结尾 | `https://api.openai.com/v1` |
| `IMAGE_MODEL` | 服务支持的图像模型标识 | `gpt-image-2.6` |

`gpt-image-2.6` 是本项目默认配置的模型名称，能否使用取决于所选服务。脚本会发送 `model`、`prompt`、`n`、`quality`、`size` 和 `output_format`，请确认服务支持这些参数。调用可能产生费用。提示词会发送给所选服务，密钥应保存在本地环境中。

PowerShell 中可为当前终端会话设置变量。提示输入密钥时粘贴密钥，再从同一环境启动 Codex。

```powershell
$env:OPENAI_API_KEY = Read-Host 'API key'
$env:OPENAI_BASE_URL = 'https://your-provider.example/v1'
$env:IMAGE_MODEL = 'your-image-model'
codex
```

macOS 或 Linux 终端中可执行

```bash
read -rs -p 'API key: ' OPENAI_API_KEY; echo
export OPENAI_API_KEY
export OPENAI_BASE_URL='https://your-provider.example/v1'
export IMAGE_MODEL='your-image-model'
codex
```

使用桌面应用时，请确保应用进程能读取这些环境变量，设置后重新启动应用。只使用 skill 编写提示词时无需配置图像服务。

## 使用示例

在 Codex 中输入

> 使用 $ink-poetry，将“明月松间照，清泉石上流”画成一幅中国山水画。我喜欢《寒江独钓图》的留白，请先与我讨论画面。

助手会根据现有信息询问需要补充的画面要求，拆解选定的参考风格，整理提示词并生成图片。你可以继续提出修改，例如“减少远山细节，让水面更开阔”。只需要提示词时，可在请求中明确说明。

提供参考图片时，助手可观察并描述其中的视觉特征。当前生成脚本发送文字提示词，参考图不会作为图像输入上传，也不支持局部蒙版编辑。

## 直接运行生成脚本

先将提示词保存为 UTF-8 格式的 `prompt.txt`，再在仓库目录运行

```bash
python scripts/generate.py --prompt-file prompt.txt --out output/painting.png --record-file output/run.json
```

`--record-file` 可省略。记录文件包含提示词、服务地址、模型、尺寸、质量和输出路径。脚本默认使用 `1536x1024`、`high` 和 PNG，可通过 `--size`、`--quality`、`--model`、`--base-url` 覆盖。若输出文件已存在，请使用新的文件名。详细参数和接口限制见 [图像生成调用](references/generation.md)。

## 常见问题

- **找不到 `$ink-poetry`**。检查技能目录中是否直接包含 `SKILL.md`，然后重新加载 Codex。
- **提示缺少 `OPENAI_API_KEY`**。确认密钥设置在启动 Codex 或运行脚本的环境中，再重新启动进程。
- **服务返回 HTTP 错误**。检查服务地址、账户权限、模型名称及该服务支持的尺寸和质量参数。
- **生成结果缺少意象或风格不理想**。指出具体差异，让助手调整主体位置、留白、笔墨或设色后重新生成。

## 版本

- 0.1.1 完善公开仓库的安装、配置和使用说明。
- 0.1.0 提供需求澄清、参考风格拆解、提示词编写与图像调用。
