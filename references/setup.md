# 从零接入 Meta Ads

## 先决定是否建 App

已能读取目标账户时，直接做[逐账户验收](../SKILL.md)。没有 App 时先看 [Meta Ads AI Connectors](https://www.facebook.com/business/help/1456422242197840) 是否支持当前账户和客户端。入口可用时按页面登录。团队已有获准的应用时优先复用。只有选择自有客户端且没有合适应用时才创建。

## 应用管理员

1. 用获准身份打开 [My Apps](https://developers.facebook.com/apps/)。首次使用先完成开发者注册。复用应用时核对所属业务组合。新建时选 Create App，填写应用名与联系邮箱，按向导关联正确的业务组合。
2. 在创建向导或 Use cases 中添加 **Create & manage ads with ads MCP server**。若用例不可见，核对应用适用范围和管理员角色。仅直连 [Marketing API](https://developers.facebook.com/documentation/ads-commerce/marketing-api) 时按广告管理用例配置，跳过 MCP 专用步骤。
3. 在用例的权限设置中按下表核对访问级别。内部测试检查应用角色邀请是否已接受。面向外部用户时按 Dashboard 提示核对应用模式、Advanced Access、App Review、业务验证及上线要求。逐项处理实际要求。
4. 在 [Facebook Login for Business](https://developers.facebook.com/documentation/facebook-login/facebook-login-for-business) 设置的 Valid OAuth Redirect URIs 中登记客户端实际的 redirect_uri。仅复制解码后的回调地址，排除授权码和 state。逐字核对协议、主机、端口、路径和末尾斜杠。保存后再登录。
5. 给使用者提供 App ID 作为 Client ID 和获准的回调配置。每个人独立登录。不要在群聊或仓库分发 App Secret、授权链接或凭据。

## 按任务选择权限

| 任务 | 自有应用 OAuth 范围 | 另需核实 |
| --- | --- | --- |
| MCP 查账 | ads_mcp_management + ads_read | 账户可查看表现 |
| MCP 管理广告 | ads_mcp_management + ads_management | 账户可管理广告系列，工具支持目标操作 |
| 直接 Marketing API | 查询用 ads_read，管理用 ads_management | 另验该集成的授权身份与端点 |
| 主页列举、内容读取、投放 | 按操作核对 pages_show_list、pages_read_engagement、pages_manage_ads | 主页任务及广告身份 |
| Instagram 原帖 | Facebook Login 路径按需核对 instagram_basic 和主页读取权限 | 关联专业账号、媒体归属、合作授权 |
| 业务资产或商品目录管理 | 按需核对 business_management 或 catalog_management | 业务组合角色或指定目录权限 |

后面三行是按需补充项。以 [Meta MCP 权限表](https://developers.facebook.com/documentation/ads-commerce/ads-ai-connectors/ads-mcp-server/ads-mcp-server-get-started) 及实际端点为准。CLI 不会提升权限。

## 业务管理员与使用者

在 Business Settings 的人员或合作伙伴中选择实际身份，逐项检查分配的广告账户、主页、Instagram 账户和需要的目录。代理共享资产还要核实所有者共享的任务范围。仅缺一个主页时只补该主页的必要任务。

在 macOS 或 Linux 用终端，在 Windows 用 PowerShell。先运行 `codex --version` 和 [CLI 检查与登录步骤](../SKILL.md)。仅在缺少 CLI 且需要它时按 [Codex CLI](https://developers.openai.com/codex/cli/) 安装。已配置服务且确需广告管理授权时可使用以下命令，替换实际服务名并保留仍需的其他范围。

```sh
codex mcp login meta-ads --scopes ads_mcp_management,ads_management
```

## 定位故障

| 现象 | 下一步 |
| --- | --- |
| 找不到 codex | macOS 用 `command -v codex`，Windows 用 `Get-Command codex`。另查桌面会话工具 |
| redirect mismatch | 对照实际 URI。localhost 和 127.0.0.1 分开核验。端口变化时按客户端版本配置固定回调并同步白名单 |
| 授权后连接被拒 | 确认登录进程仍在监听。WSL、SSH 和容器应核对浏览器与监听器所在主机及本地转发 |
| 管理员可用，成员失败 | 查应用角色、授权对象、应用开放范围、成员资产任务 |
| 只有某个账户缺失 | 查分页、账户状态和合作伙伴分配，再用获准的目标 ID 只读核验 |
| 可查报表，不能建创意 | 分别检查管理权限、主页任务、原帖授权和客户端工具参数 |
| 已授权但没有工具 | 检查当前配置环境、服务启用状态和会话刷新。不要直接撤销授权 |

验收时按账户分别报告 MCP 与 API。保留请求范围、实际批准、工具可用性与历史回读四列。未验证的项保留未知。

## 离线检查单个账户

在技能目录运行 `python3 scripts/check_access.py`，Windows 可用 `py -3 scripts/check_access.py`。将一行脱敏 JSON 送入标准输入，结束输入用 Ctrl+D，Windows 控制台用 Ctrl+Z 回车。

```json
{"route":"mcp","task":"manage","granted":["ads_mcp_management","ads_read"],"asset":true,"tool":null}
```

route 选 mcp 或 api，task 选 read 或 manage。granted 只填已确认授予的范围，未知填 null。asset 和 tool 表示目标任务的资产分配和工具支持情况，分别填 true、false 或 null。示例返回 ads_management 和 tool_unknown。空 gaps 仅表示给出的基础条件齐全。具体主页、目录等附加权限仍需按表核实。脚本不会联网或验证写入。
