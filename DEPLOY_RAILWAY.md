# 论文格式助手 - Railway 云端部署指南

## 准备工作

### 1. 注册必要账号

**GitHub（代码托管）：**
1. 打开 https://github.com
2. 点击 **Sign up**，用邮箱注册
3. 验证邮箱完成注册

**Railway（云服务器）：**
1. 打开 https://railway.app
2. 点击 **Login**，选择 **Login with GitHub**
3. 用 GitHub 账号授权登录

> ⚠️ Railway 需要绑定支付方式（信用卡/借记卡），国际平台常见要求，只做验证不扣钱。如果没有银行卡，可以考虑国内平台（阿里云、腾讯云等）。

---

## 第一步：在 GitHub 创建仓库

1. 打开 https://github.com/new
2. **Repository name** 填：`paper-format-assistant`
3. **Description** 填：`论文格式助手 - 规范化论文排版`
4. 选择 **Private**（私有）或 **Public**（公开）
5. **不要**勾选 "Add a README file"（本地已有）
6. 点击 **Create repository**

---

## 第二步：推送代码到 GitHub

在本地项目目录执行以下命令（将 `YOUR_USERNAME` 替换为你的 GitHub 用户名）：

```bash
cd c:\Users\EDY\WorkBuddy\Claw\paper-format

git remote add origin https://github.com/HXH-HJM/paper-format-assistant.git

git branch -M main

git push -u origin main
```

> 第一次推送会弹出 GitHub 登录窗口，按提示授权即可。

---

## 第三步：在 Railway 部署

1. 打开 https://railway.app/dashboard
2. 点击右上角 **New Project**
3. 选择 **Deploy from GitHub repo**
4. 授权 GitHub（如果还没授权）
5. 找到仓库 `HXH-HJM/paper-format-assistant`，点击 **Deploy**
6. Railway 会自动读取 `railway.toml`，开始构建镜像（约 3-5 分钟）
7. 构建完成后，会生成一个 URL，例如：`https://paper-format-assistant.up.railway.app`
8. 点击 **Settings** → **Networking**，开启 **Public Networking**，这样别人才能访问

---

## 第四步：验证部署成功

打开 Railway 给的 URL，例如：
```
https://paper-format-assistant.up.railway.app
```

如果能看到论文格式助手界面，说明部署成功！

---

## 其他注意事项

**Railway 免费额度：**
- 每月 500 小时（单实例够用）
- 如果长时间不用会休眠（重新唤醒需要几秒）
- 休眠后唤醒地址会变，需要重新设置

**持续更新：**
- 每次推送新代码到 GitHub，`main` 分支，Railway 会自动重新部署
- 命令：`git add . && git commit -m "描述" && git push`

---

## 项目结构说明

```
paper-format-assistant/
├── Dockerfile           # Docker 构建配置（含前端构建）
├── railway.toml         # Railway 部署配置
├── docker-compose.prod.yml
├── requirements.txt    # Python 依赖
├── app/                 # 后端 FastAPI
│   ├── main.py          # 主入口
│   ├── config.py        # 配置
│   ├── models.py        # 数据模型
│   ├── routers/         # API 路由
│   └── services/        # 核心服务
└── frontend/           # 前端 Vue 3
    ├── src/
    │   └── App.vue      # 主界面
    └── package.json
```
