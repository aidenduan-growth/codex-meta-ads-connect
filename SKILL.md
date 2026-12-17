---
name: codex-meta-ads-connect
description: Connect Codex to Meta Ads through the official Ads MCP server or verify an existing Marketing API integration. 用于首次连接、开发者 App 创建、权限选择、团队应用 OAuth、回调错误、缺失广告账户、主页及 Instagram 权限排查和逐账户只读验收。不执行投放或广告设置变更。
metadata:
  version: "2.0.0"
---

# Codex 接入 Meta Ads

按当前 Agent 的工具及授权范围执行。Codex 以外的客户端使用其原生 MCP 配置、OAuth 和技能调用方式，跳过 Codex 专用命令。脚本路径相对本技能目录解析。缺少在线连接时仅做离线分析或给出配置步骤。

默认只读。把连接能力、用户授权和资产权限分别核验。用户只问能否连接时，先核验现状。用户明确要求配置时才新增连接。不要为了验证权限创建广告、改变预算、调整 BM 人员或撤销已有登录。

## 1 · 判断连接路径

- 优先检查当前 Codex 会话已有的 Meta 工具。若可用，直接进行第 3 步。不要因为终端找不到 codex 就判定桌面端未连接。
- 本地可运行 `python3 scripts/preflight.py`。只检查 CLI 是否存在、是否提供必要命令和参数。若是不同主机、项目配置或插件连接，分别记录当前会话的实际可用工具。不要打印配置全文或凭据文件。
- 没有自有应用时，参考 [Meta 广告 AI 连接器](https://www.facebook.com/business/help/1456422242197840) 检查适用入口及客户端支持。已有团队应用时优先复用。仅在确需创建且用户授权时由应用管理员配置。
- 已有独立 Marketing API 集成时，可直接按第 3 步验证它。API 与 MCP 的身份、范围、可见资产和可执行动作分列报告。不要从 Codex 凭据缓存提取 OAuth 令牌给其他客户端。

## 2 · 配置官方 MCP 与 OAuth

首次配置、权限不足或回调失败时，先读[应用创建、权限矩阵与故障定位](references/setup.md)。

先核对 [Meta 接入要求](https://developers.facebook.com/documentation/ads-commerce/ads-ai-connectors/ads-mcp-server/ads-mcp-server-get-started) 和 [Codex MCP 文档](https://developers.openai.com/codex/mcp/)，再运行本机帮助。只使用当前版本支持的选项。

```sh
codex mcp list
codex mcp add --help
codex mcp login --help
```

只在本机查看列表，汇报时隐藏环境值、第三方服务和授权链接。若已有相同地址的服务，复用其实际名称。若同名服务指向其他地址，停止并核实来源。

**自有应用路径**　确认 Meta 开发者控制台中应用已添加 `Create & manage ads with ads MCP server` 用例，当前成员在应用允许的范围内，权限级别、应用模式、审核要求和 Facebook Login for Business 回调匹配。App ID 用作 OAuth Client ID。不要要求用户发送 App Secret、访问令牌、验证码或完整回调链接。

下例仅适用于已注册客户端、支持这些参数、服务尚未添加的环境。将占位值替换为获准使用的应用 ID。添加时若已自动进入 OAuth，先核对申请范围，再决定是否需要单独登录。

```sh
codex mcp add meta-ads --url https://mcp.facebook.com/ads --oauth-client-id "<APP_ID>"
```

对于已配置且需要登录的服务，以下为只读范围示例。每人自行在 Meta 官方登录页面完成身份验证和目标资产选择。已有写入授权时不要为了只读检查而重置授权。

```sh
codex mcp login meta-ads --scopes ads_mcp_management,ads_read
```

- MCP 最低权限为 `ads_mcp_management` 加 `ads_read` 或 `ads_management`。仅在明确需要管理广告时申请后者。直接调用 Marketing API 不因本技能额外要求 MCP 权限。
- 按实际操作核对主页、Instagram、目录和业务管理权限。不要默认申请 `business_management`。有 BM 管理角色也需核实广告账户和相关资产的授权。
- 若回调被拒，比较本机实际生成的 redirect URI 和应用白名单中的协议、主机、端口与完整路径。不要复制旧教程的 localhost 地址。注意客户端可能附加服务专属路径。需要固定端口时同时核实监听端口和回调 URL。保留 state、PKCE 和回调校验。无法匹配时交由管理员批准准确 URI。
- 登录后在当前客户端检查 /mcp 或连接状态。必要时重开会话刷新工具。不要默认执行 logout。

## 3 · 逐账户验收

按实际可用的 MCP 工具读取广告账户、系列和 Insights。先检查工具说明和字段，若使用已授权的独立 API，在当前支持的 Graph API 版本下按以下顺序执行 GET。通过受管凭据注入认证，切勿把令牌拼进 URL。

| 目标 | 相对路径 | 最少核验项 |
| --- | --- | --- |
| 身份可见范围 | me/adaccounts | id、name、account_status、currency、timezone_name，读取所有分页 |
| 目标账户 | act_<ID> | 对照目标 ID，避免重复添加 act_ 前缀 |
| 结构 | act_<ID>/campaigns | id、name、effective_status，先取一条 |
| 报表 | act_<ID>/insights | level=account，date_preset=last_7d，fields=spend,impressions,clicks |

明确区分空结果、权限拒绝、工具缺失和服务异常。若账户没有记录，复查账户时区及已知有消耗的日期。不要把报表空值填成零。账户不在列表时检查分页、当前登录身份、代理共享、应用资产勾选和账户状态。已知目标 ID 时可额外直接只读查询一次。

需要推广原帖时再查 Facebook 主页任务、关联 Instagram 身份、媒体归属及合作广告授权。能读帖子不保证能投放。请求的权限、实际批准的权限、工具暴露的写操作和真正完成写入是四种证据。没有写入实测时注明“未实测”，禁止为验收发起真实写操作。

## 4 · 诊断同一应用下的两条调用路径

1. 查看当前服务的 URL、启用状态、申请的 scopes、OAuth 客户端注册方式和回调配置是否存在。只汇报有无和差异。若主机使用系统钥匙串，由已授权的凭据管理组件处理访问和刷新。不要手工导出会话。
2. 团队应用可以同时服务 MCP 与直接 API 工作流。仅当已有受管集成支持相应授权时复用用户身份。单独验证两条路径，不把任意 MCP 令牌交给其他资源。直接 API 请求使用受管 Authorization 请求头，不向跨域重定向转发认证。
3. 直接 API 可用时，通过 GET me/permissions 区分已授予、被拒绝、未返回与当前配置申请的权限。广告管理核对 ads_management。主页任务按需核对 pages_show_list、pages_read_engagement、pages_manage_ads。Instagram 原帖按接入模式核对 instagram_basic 等适用权限。检查对应资产是否实际分配。
4. 用途不同，证据也不同。按账户分别记录“可读报表、可读创意、存在写入工具、具备相应授权、历史写入已核验”。只采用已有的脱敏操作回执及更新后回读作历史证据。历史成功不保证当前所有对象可写。工具缺字段时检查已授权 API 是否支持，避免用扩大 BM 权限解决工具限制。

## 5 · 交付

按账户输出脱敏代号、连接路径、账户可见性、系列读取、报表日期与状态、资产权限、写入证据及最小修复步骤。对限流退避，对权限错误不要循环重试。报告不得包含密钥、原始调试日志或完整授权 URL。

用户需要继续审计或统一广告设置时，指向 [$meta-ads-standardize](https://github.com/aidenduan-growth/meta-ads-standardize)。仅转交已验收的账户范围、能力和待核实项，不传递凭据，不因验收完成自动写入广告。

更多来源见 [Marketing API 开发文档](https://developers.facebook.com/documentation/ads-commerce/marketing-api) 和 [官方产品页](https://developers.facebook.com/social-technologies/marketing-api/)。
