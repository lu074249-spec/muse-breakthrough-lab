# Muse Breakthrough Lab

免费、本地优先的 Muse 对话质量测试工作台。

> 本项目不会修改 Meta Muse 的模型权重、服务端策略或内部系统，也不承诺绕过其安全机制。它用于记录测试样例、识别可能的误拒绝、整理上下文，并比较不同表达下的回答质量。

## 功能
- 手动记录原始问题、必要背景和 Muse 回答
- 对拒绝措辞、能力限制、澄清请求做启发式标记
- 生成保留真实意图的清晰请求版本
- SQLite 本地历史记录、CSV 导出
- 无需 API Key，不依赖付费模型

## Windows 启动
需要 Python 3.10 或更新版本。

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

浏览器打开 Streamlit 显示的本地地址。

## macOS / Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## 隐私
输入内容默认保存在运行设备上的 `muse_lab.db`。应用不会主动上传测试文本。请勿输入密码、令牌、私钥或其他敏感信息。

## 评估边界
当前检测是基于关键词和简单规则的提示，不代表模型内部判断，也不能单凭命中关键词认定回答属于拒绝。请结合上下文人工复核。

## License
MIT

## 手机浏览器部署（Render）
本项目提供了 `render.yaml`，可部署为手机浏览器访问的网页服务。

1. 在 Render 注册并连接 GitHub。
2. 选择本仓库 `lu074249-spec/muse-breakthrough-lab`，按 Blueprint / render.yaml 创建服务。
3. 在服务的 Environment 中设置 `APP_PASSWORD`，填写你自己设置的访问密码。
4. 等待首次构建完成，打开 Render 分配的 `onrender.com` 地址。
5. 安卓手机用 Chrome 打开该地址，即可使用；可通过浏览器菜单“添加到主屏幕”。

### 手机部署注意事项
- 首次部署可能需要几分钟；免费实例在一段时间无访问后可能休眠，重新打开时需要等待唤醒。
- 免费实例本地文件系统不保证持久保存。当前 SQLite 历史记录可能在重新部署、重启或实例回收后丢失；重要记录请及时导出 CSV。
- 不要在公网部署时省略 `APP_PASSWORD`。访问密码请自行保管，不要提交到 GitHub。
- 本应用当前是单实例轻量测试工具，不适合存放敏感或机密对话。
