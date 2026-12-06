# 部署准备

本项目提供两个运行入口：

- 本地开发：`python3 -m fuqianhecha.web`
- 服务器部署：Docker 中使用 Gunicorn 运行 `fuqianhecha.web:application`

## 本地 Docker 验证

1. 确保 Docker Desktop 已启动。
2. 可选：复制 `.env.example` 为 `.env`，只修改本机映射端口。
3. 在项目根目录运行 `docker compose up --build`。
4. 打开 `http://127.0.0.1:8000`。
5. 查看健康检查：`http://127.0.0.1:8000/api/health`。
6. 验证完成后运行 `docker compose down`。

## Render 免费版

打开 [Render 部署页](https://render.com/deploy?repo=https://github.com/okra-creater/paysentinal)，登录后核对只创建一项 Free Web Service，再启动部署。仓库根目录的 `render.yaml` 已配置 Docker 运行时、新加坡区域、端口 `8000` 和健康检查 `/api/health`。部署完成后，使用控制台显示的 HTTPS 地址。

公开版支持规则核查与模型实测回放。打开「AI 对照案例」，完成规则核查后选择「回放模型实测」，填入演示回答并更新报告。发布新版时，可在 Render 控制台手动部署最新提交。空闲 15 分钟后免费服务会休眠，首次访问可能要等约 1 分钟。[Render 免费版说明](https://render.com/docs/free)

### 启用和本机相同的实时核查流程

本机演示用本地 Qwen 模型服务。Render 需要一个可由服务器访问的 HTTPS 模型接口，支持兼容 OpenAI 的 Chat Completions 和 JSON 输出。在 Render 的 Environment 页面填写三项变量：

| 变量 | 值 |
| --- | --- |
| `FQH_AI_BASE_URL` | 模型服务文档所列的兼容 API 基地址 |
| `FQH_AI_MODEL` | 模型服务提供的模型 ID |
| `FQH_AI_API_KEY` | 该模型服务的 API 密钥，保存在 Render 的环境变量中 |

DeepSeek 官方接口使用基地址 `https://api.deepseek.com` 和模型 `deepseek-flash`。应用使用 JSON 输出并关闭该服务默认的思考模式。[DeepSeek API 说明](https://api-docs.deepseek.com/)

保存后重新部署。打开 `/api/health`，确认 `ai_configured` 为 `true`。此字段表示已经读取模型配置。随后使用一段有别于回放样例的合成聊天验证实时输出，再提交补答确认报告可以更新。在接口上线前可用录制的示例走通同样的交互。

## 安全边界

- `.env` 和 `.env.*` 已被 Git 与 Docker 构建上下文忽略，只有 `.env.example` 可以提交。
- 镜像只复制运行所需的程序、网页与已审核知识库，不包含测试、文档、开发案例或隐藏评估集。
- 容器使用非 root 用户、只读文件系统和 `no-new-privileges`。
- 请求正文限制为 80 KB，文本限制为 20,000 字符。
- 页面设置了内容安全策略、禁止嵌入、禁用摄像头、麦克风与定位。
- 应用不记录用户提交的对话正文。

## 自管云服务器

如果使用腾讯云或阿里云的虚拟服务器，可按以下步骤配置公网访问：

1. 安装并更新 Docker。
2. 配置云防火墙或安全组，只开放 SSH、HTTP 和 HTTPS 所需端口。
3. 使用 Nginx 或 Caddy 反向代理容器，不直接公开容器端口。
4. 为域名签发 HTTPS 证书，并将 HTTP 自动跳转到 HTTPS。
5. 配置日志轮换、自动备份和服务可用性监控。
6. 根据服务器所在地区确认域名备案要求。

服务器地址、域名和证书路径尚未确定，因此本阶段不写死云厂商或域名配置。
