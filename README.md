# Codex × Meta Ads Connect

**01　连接与验收**　→　[02　广告设置与 UTM 标准化](https://github.com/aidenduan-growth/meta-ads-standardize)

**让 Codex 连接 Meta Ads，并逐个确认哪些广告账户能读、哪些报表能查、哪些权限还缺。**

[安装](#安装) · [第一次连接](#第一次连接) · [故障排查](#故障排查) · [English](#english)

![OAuth、MCP 与 API 权限核验路径](assets/access-map.svg)

[![Meta Marketing API 官方产品页](assets/marketing-api-overview.jpg)](https://developers.facebook.com/social-technologies/marketing-api/)

<sub>图片来自 Meta for Developers。本项目为独立开发的 Codex Skill，与 Meta 和 OpenAI 无官方隶属关系。</sub>

## 从登录成功到可以查账

团队成员在 Ads Manager 里看得到客户账户，登录 Codex 后却只看到一部分。另一个常见情况是广告报表可以读取，推广 Instagram 原帖时却提示权限不足。

这个技能按四层排查问题，包括操作者的资产角色、开发者应用的开放范围、OAuth 实际授权及当前工具支持的动作。默认只读，不创建广告、不调整预算、不要求分享令牌。

| 接入路径 | 适合的场景 | 验证方式 |
| --- | --- | --- |
| Meta Ads MCP | 在 Codex 对话中查询广告或调用获准的管理工具 | 枚举当前会话工具，读取系列和报表 |
| Marketing API | 团队已有受管 API 集成，需要独立核实数据 | 在该集成身份下发起只读 Graph API 查询 |
| Codex CLI | 配置远程 MCP 服务并启动 OAuth | 检查本机命令、回调和登录状态，CLI 本身不提升权限 |

### 登录后，如何判断能否管理广告？

| 证据 | 能够确认 | 仍需确认 |
| --- | --- | --- |
| CLI 预检通过 | 本机支持所需参数 | 当前会话是否连接 |
| OAuth 授权成功 | 用户同意了授权页面列出的范围 | 目标资产是否可见 |
| 系列和 Insights 可读 | 相应账户具有数据读取能力 | 预算、创意或投放状态能否修改 |
| 指定操作已提交并回读一致 | 该身份在该资产上的这一操作已验证 | 其他操作、其他资产仍需单独判断 |

## 安装

在 macOS 或 Linux 终端执行以下命令。若已存在同名目录，请先检查本地版本。

```bash
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills"
git clone https://github.com/aidenduan-growth/codex-meta-ads-connect.git \
  "${CODEX_HOME:-$HOME/.codex}/skills/codex-meta-ads-connect"
```

重启 Codex，在新对话里调用技能。安装只添加工作流程和本地检查脚本。访问真实账户仍需要 Meta 授权。

## 第一次连接

复制这句话开始。

> 使用 $codex-meta-ads-connect 检查现有连接。如果还没有配置，先告诉我适合的 OAuth 路径。登录后列出可访问账户，逐个读取一个广告系列和最近 7 天的报表，不修改任何广告。

### 选择授权路径

1. **已有连接**　先验证当前身份可以访问的资产。无需重复登录或新建应用。
2. **没有自建应用**　先查 [Meta 广告 AI 连接器指南](https://www.facebook.com/business/help/1456422242197840)，确认可用入口和客户端支持。
3. **团队有开发者应用**　确认已添加 Ads MCP 用例、成员有访问资格且 OAuth 回调已登记。按 [SKILL.md](SKILL.md) 中的 Codex CLI 示例配置。每名成员使用自己的身份在 Meta 页面完成授权。

Meta 官方服务地址为 `https://mcp.facebook.com/ads`。自有应用接入 MCP 时，最低权限组合为 `ads_mcp_management` 加 `ads_read` 或 `ads_management`。只读验收优先选择 `ads_mcp_management` 和 `ads_read`。具体见 [Meta Ads MCP 接入要求](https://developers.facebook.com/documentation/ads-commerce/ads-ai-connectors/ads-mcp-server/ads-mcp-server-get-started)。

### 可选的本机预检

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/codex-meta-ads-connect/scripts/preflight.py"
```

脚本只运行本机命令的帮助选项。输出中的 `account_access: not_tested` 表示尚未查询任何广告账户。脚本不会登录、修改配置或输出凭据。

## 验收报告示例

以下为虚构结果。按账户区分可见性、读取能力和写入证据，避免用一次登录推断全部账户的操作权限。

| 账户 | 系列 | 报表 | 写入 | 下一步 |
| --- | --- | --- | --- | --- |
| Market A | 成功 | 成功 | 未实测 | 可以开展只读分析 |
| Market B | 成功 | 无记录 | 未实测 | 改用已知有消耗的日期核查 |
| Market C | 不可见 | 未查询 | 未实测 | 检查合作伙伴授权与资产选择 |

## 下一步 · 从验收到配置

确认目标账户、系列、广告组和创意可读后，把已验收的账户范围交给 [Meta Ads Standardize](https://github.com/aidenduan-growth/meta-ads-standardize)。只传递必要的账户上下文，凭据留在原连接。Connect 不提交广告改动，也不自动启动下一步。

> 使用 $meta-ads-standardize 检查刚才通过验收的系列。按市场列出自动版位、翻译、落地页与 UTM 的差异，先不修改。

## 故障排查

| 现象 | 先检查 |
| --- | --- |
| `command not found: codex` | 区分桌面端和终端环境，确认 CLI 安装与 PATH |
| 登录回调被拒 | 核对协议、主机、端口、完整路径及客户端生成的服务专属后缀 |
| 管理员看不到某个广告账户 | 核对当前身份、账户 ID、分页、共享关系及业务集成资产范围 |
| 报表可读，Instagram 原帖不可用 | 分别核实主页任务、Instagram 身份、媒体归属及合作授权 |
| 读操作正常，编辑工具不可用 | 核对实际批准的权限及工具字段限制。不要通过创建真实广告来试权限 |

请勿在 Issue、截图或聊天中提交令牌、密钥、回调授权码或客户广告导出。

## 官方资料与项目边界

- [Meta Marketing API 产品页](https://developers.facebook.com/social-technologies/marketing-api/) · 广告管理、投放优化与效果分析
- [Meta Marketing API 文档](https://developers.facebook.com/documentation/ads-commerce/marketing-api) · Graph API、授权与广告对象
- [Meta Ads MCP Server](https://developers.facebook.com/documentation/ads-commerce/ads-ai-connectors/ads-mcp-server/ads-mcp-server-overview) · Meta 托管的智能体工具及能力范围
- [OpenAI Codex MCP](https://developers.openai.com/codex/mcp/) · 客户端配置、OAuth 与回调

本仓库将两方文档整理成 Codex 操作流程。实际可用的工具和权限以当前应用、账户和客户端为准。完成接入后可选用 [Meta Ads Standardize](https://github.com/aidenduan-growth/meta-ads-standardize) 检查广告设置。

## Agent Skills 兼容性

本仓库根目录就是一个 [Agent Skills 标准目录包](https://agentskills.io/specification)。该开放格式由 Anthropic 最初开发，现已被多种 Agent 采用。参见 [Agent Skills 官方介绍](https://agentskills.io/home)。

| 文件 | 用途 |
| --- | --- |
| [SKILL.md](SKILL.md) | 通用入口，包含 YAML 元数据和任务步骤 |
| [scripts/preflight.py](scripts/preflight.py) | 可选的 Python 3 本地工具 |
| [agents/openai.yaml](agents/openai.yaml) | Codex 界面配置，其他客户端可忽略 |

支持目录技能的客户端可按各自的安装方式导入整个 `codex-meta-ads-connect` 目录。若从 GitHub 下载源码 ZIP，请去掉解压目录名的 `-main` 后缀。Codex 的 `# Codex × Meta Ads Connect

**01　连接与验收**　→　[02　广告设置与 UTM 标准化](https://github.com/aidenduan-growth/meta-ads-standardize)

**让 Codex 连接 Meta Ads，并逐个确认哪些广告账户能读、哪些报表能查、哪些权限还缺。**

[安装](#安装) · [第一次连接](#第一次连接) · [故障排查](#故障排查) · [English](#english)

![OAuth、MCP 与 API 权限核验路径](assets/access-map.svg)

[![Meta Marketing API 官方产品页](assets/marketing-api-overview.jpg)](https://developers.facebook.com/social-technologies/marketing-api/)

<sub>图片来自 Meta for Developers。本项目为独立开发的 Codex Skill，与 Meta 和 OpenAI 无官方隶属关系。</sub>

## 从登录成功到可以查账

团队成员在 Ads Manager 里看得到客户账户，登录 Codex 后却只看到一部分。另一个常见情况是广告报表可以读取，推广 Instagram 原帖时却提示权限不足。

这个技能按四层排查问题，包括操作者的资产角色、开发者应用的开放范围、OAuth 实际授权及当前工具支持的动作。默认只读，不创建广告、不调整预算、不要求分享令牌。

| 接入路径 | 适合的场景 | 验证方式 |
| --- | --- | --- |
| Meta Ads MCP | 在 Codex 对话中查询广告或调用获准的管理工具 | 枚举当前会话工具，读取系列和报表 |
| Marketing API | 团队已有受管 API 集成，需要独立核实数据 | 在该集成身份下发起只读 Graph API 查询 |
| Codex CLI | 配置远程 MCP 服务并启动 OAuth | 检查本机命令、回调和登录状态，CLI 本身不提升权限 |

## 安装

在 macOS 或 Linux 终端执行以下命令。若已存在同名目录，请先检查本地版本。

```bash
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills"
git clone https://github.com/aidenduan-growth/codex-meta-ads-connect.git \
  "${CODEX_HOME:-$HOME/.codex}/skills/codex-meta-ads-connect"
```

重启 Codex，在新对话里调用技能。安装只添加工作流程和本地检查脚本。访问真实账户仍需要 Meta 授权。

## 第一次连接

复制这句话开始。

> 使用 $codex-meta-ads-connect 检查现有连接。如果还没有配置，先告诉我适合的 OAuth 路径。登录后列出可访问账户，逐个读取一个广告系列和最近 7 天的报表，不修改任何广告。

### 选择授权路径

1. **已有连接**　先验证当前身份可以访问的资产。无需重复登录或新建应用。
2. **没有自建应用**　先查 [Meta 广告 AI 连接器指南](https://www.facebook.com/business/help/1456422242197840)，确认可用入口和客户端支持。
3. **团队有开发者应用**　确认已添加 Ads MCP 用例、成员有访问资格且 OAuth 回调已登记。按 [SKILL.md](SKILL.md) 中的 Codex CLI 示例配置。每名成员使用自己的身份在 Meta 页面完成授权。

Meta 官方服务地址为 `https://mcp.facebook.com/ads`。自有应用接入 MCP 时，最低权限组合为 `ads_mcp_management` 加 `ads_read` 或 `ads_management`。只读验收优先选择 `ads_mcp_management` 和 `ads_read`。具体见 [Meta Ads MCP 接入要求](https://developers.facebook.com/documentation/ads-commerce/ads-ai-connectors/ads-mcp-server/ads-mcp-server-get-started)。

### 可选的本机预检

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/codex-meta-ads-connect/scripts/preflight.py"
```

脚本只运行本机命令的帮助选项。输出中的 `account_access: not_tested` 表示尚未查询任何广告账户。脚本不会登录、修改配置或输出凭据。

## 验收报告示例

以下为虚构结果。按账户区分可见性、读取能力和写入证据，避免用一次登录推断全部账户的操作权限。

| 账户 | 系列 | 报表 | 写入 | 下一步 |
| --- | --- | --- | --- | --- |
| Market A | 成功 | 成功 | 未实测 | 可以开展只读分析 |
| Market B | 成功 | 无记录 | 未实测 | 改用已知有消耗的日期核查 |
| Market C | 不可见 | 未查询 | 未实测 | 检查合作伙伴授权与资产选择 |

## 下一步 · 从验收到配置

确认目标账户、系列、广告组和创意可读后，把已验收的账户范围交给 [Meta Ads Standardize](https://github.com/aidenduan-growth/meta-ads-standardize)。只传递必要的账户上下文，凭据留在原连接。Connect 不提交广告改动，也不自动启动下一步。

> 使用 $meta-ads-standardize 检查刚才通过验收的系列。按市场列出自动版位、翻译、落地页与 UTM 的差异，先不修改。

## 故障排查

| 现象 | 先检查 |
| --- | --- |
| `command not found: codex` | 区分桌面端和终端环境，确认 CLI 安装与 PATH |
| 登录回调被拒 | 核对协议、主机、端口、完整路径及客户端生成的服务专属后缀 |
| 管理员看不到某个广告账户 | 核对当前身份、账户 ID、分页、共享关系及业务集成资产范围 |
| 报表可读，Instagram 原帖不可用 | 分别核实主页任务、Instagram 身份、媒体归属及合作授权 |
| 读操作正常，编辑工具不可用 | 核对实际批准的权限及工具字段限制。不要通过创建真实广告来试权限 |

请勿在 Issue、截图或聊天中提交令牌、密钥、回调授权码或客户广告导出。

## 官方资料与项目边界

- [Meta Marketing API 产品页](https://developers.facebook.com/social-technologies/marketing-api/) · 广告管理、投放优化与效果分析
- [Meta Marketing API 文档](https://developers.facebook.com/documentation/ads-commerce/marketing-api) · Graph API、授权与广告对象
- [Meta Ads MCP Server](https://developers.facebook.com/documentation/ads-commerce/ads-ai-connectors/ads-mcp-server/ads-mcp-server-overview) · Meta 托管的智能体工具及能力范围
- [OpenAI Codex MCP](https://developers.openai.com/codex/mcp/) · 客户端配置、OAuth 与回调

本仓库将两方文档整理成 Codex 操作流程。实际可用的工具和权限以当前应用、账户和客户端为准。完成接入后可选用 [Meta Ads Standardize](https://github.com/aidenduan-growth/meta-ads-standardize) 检查广告设置。

 调用语法和 CLI 命令仅适用于 Codex。其他 Agent 使用自己的技能入口、MCP 配置与 OAuth 回调。格式兼容不代表已取得广告账户权限。

## English

A read-only onboarding skill for Codex and Meta Ads. Inspect local CLI support, choose an OAuth route, and verify campaign and reporting access for each account. The skill separates connection failures from asset permissions and missing tools. It never uses a live ad change as a connectivity test.

Try: “Use $codex-meta-ads-connect to verify campaign and Insights access for each authorized account. Do not change any ads.”
