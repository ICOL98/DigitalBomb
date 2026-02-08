# 部署指南：GitHub + Render

## 一、上传至 GitHub

### 1. 创建 GitHub 仓库

1. 打开 [github.com](https://github.com)，登录
2. 点击右上角 `+` → `New repository`
3. 填写仓库名（如 `DigitalBomb`），选择 Public
4. **不要**勾选 "Add a README"（本地已有代码）
5. 点击 Create repository

### 2. 推送本地代码

在项目目录下打开终端，执行：

```bash
cd d:\cursor\CODE\DigitalBomb\DigitalBomb

# 初始化 Git（若尚未初始化）
git init

# 添加所有文件
git add .

# 提交
git commit -m "Initial commit: 数字炸弹游戏"

# 添加远程仓库（替换为你的仓库地址）
git remote add origin https://github.com/你的用户名/DigitalBomb.git

# 推送到 main 分支
git push -u origin main
```

> 若仓库已有 README，可先 `git pull origin main --rebase` 再 push。

---

## 二、用 Render 生成在线链接

### 1. 注册 / 登录 Render

- 打开 [render.com](https://render.com)
- 使用 GitHub 账号登录

### 2. 创建 Web Service

1. 点击 **Dashboard** → **New** → **Web Service**
2. 选择 **Connect a repository**，找到并连接你的 `DigitalBomb` 仓库
3. 点击 **Connect**

### 3. 配置（已通过 render.yaml 自动配置）

若已包含 `render.yaml`，Render 会读取配置，一般无需手动填写：

- **Name**：`digital-bomb`（可改）
- **Region**：选离你较近的（如 Singapore）
- **Build Command**：`pip install -r requirements.txt`
- **Start Command**：`gunicorn --worker-class eventlet -w 1 -b 0.0.0.0:$PORT app:app`

### 4. 部署

1. 点击 **Create Web Service**
2. 等待构建与部署（约 2–5 分钟）
3. 部署完成后会得到链接，例如：`https://digital-bomb-xxxx.onrender.com`

### 5. 使用

- 两人分别用手机或电脑打开该链接
- 一人创建房间，另一人输入房间号加入即可对战

---

## 注意事项

- **免费版休眠**：约 15 分钟无访问会自动休眠，首次访问需等待几十秒唤醒
- **网络**：两人需能访问 Render，国内网络可能较慢或需梯子
- **更新部署**：推送新代码到 GitHub 后，Render 会自动重新部署
