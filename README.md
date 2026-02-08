# 数字炸弹 - 双人对战

猜数字对战小游戏，两人各设 4 位数字，轮流猜测对方数字，先猜中者获胜。

## 在线对战（双设备）

```bash
cd DigitalBomb
pip install -r requirements.txt
python app.py
# 或
python server.py
```

**重要**：必须通过上述命令启动，浏览器访问 http://localhost:5000。直接打开 HTML 文件无法创建房间。

服务器启动后：

- **同一台电脑**：浏览器打开 http://localhost:5000
- **不同设备**：确保两台设备在同一局域网，另一台设备访问 `http://你的电脑IP:5000`  
  （Windows 查看 IP：`ipconfig`，Mac/Linux：`ifconfig`）

### 游戏流程

1. 输入昵称，点击「创建房间」或输入房间号「加入房间」
2. 创建者将 6 位房间号告诉对方
3. 双方各自设定 4 位数字题目
4. 轮流猜测，先猜中对方数字者获胜

## 在线部署（GitHub + Render）

将项目部署到 Render 后可获得公网链接，两人不同设备直接访问即可对战。

详细步骤见 [DEPLOY.md](DEPLOY.md)。

## 本地单机版（命令行，同一设备两人轮流）

```bash
python digital_bomb.py
```
