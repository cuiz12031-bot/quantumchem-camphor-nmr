# GitHub 设置清单 / GitHub owner checklist

本清单只适用于仓库所有者崔智豪。采用纯网页操作，不安装 GitHub Desktop。
不要把仓库的 Write 权限、GitHub 密码、个人访问令牌（PAT）或 SSH 私钥交给
刘译翔。

**当前状态（2026-12-03）：** 初次发布已完成；仓库公开；阶段 0 审计文件、
Word 任务清单 v1.1 与相关管理文档已上传到远端 `main`，本地与远端的 54 个
受版本控制文件一致；`.gitattributes` 与 `.gitignore` 已上传。以下“第一次发布”
保留为历史记录。

## 第一次发布

1. 用 Edge 或 Chrome 打开
   <https://github.com/cuiz12031-bot/quantumchem-camphor-nmr>。
2. 确认仓库为 `Public`、当前为空，并且所有者是 `cuiz12031-bot`。
3. 不要新建另一个仓库，也不要增加网站端 README、`.gitignore` 或 license。
4. 在空仓库页面点击 `uploading an existing file`，或选择
   `Add file → Upload files`。
5. 在文件资源管理器中打开：
   `C:\Users\Cui Zhihao\QuantumChem\github\QuantumChem`
6. 只选择该文件夹内部的内容，不要选择上一层
   `C:\Users\Cui Zhihao\QuantumChem`，也不要上传隐藏的 `.git` 文件夹。
7. 把八个目录和六个根目录文件拖进浏览器，确认 GitHub 显示 52 个项目文件
   （远端另有 `_upload_placeholder.txt`，因此树中总共有 53 个 blob）。
8. 首次提交说明填写：
   `Stage 0: add project charter, method baseline, task plan and repository scaffold`
9. 点击 `Commit changes`。

## 发布后必须检查

- 在浏览器中打开仓库，确认 `README.md`、`00_admin/`、`02_calcs/` 和
  `submissions/` 可见。
- 打开任务清单 Word 文件，确认可以下载。
- 用无痕窗口打开仓库，确认未登录访客只能查看和下载，不能修改。
- 在 `Settings → Collaborators` 中确认没有添加刘译翔。
- 把只读链接 `https://github.com/cuiz12031-bot/quantumchem-camphor-nmr`
  发给刘译翔。
- 告诉刘译翔：每完成一项任务，从固定邮箱发送到 `cuiz12031@gmail.com`，
  不要尝试直接修改仓库。
- 在 `Settings → Branches` 或 `Settings → Rules` 中保护 `main`：
  - 禁止强制推送；
  - 禁止删除分支；
  - 如界面允许，要求通过拉取请求后再合并。

## 当前核对结果

- `Settings → Collaborators`：已通过 GitHub API 核对，只有所有者
  `cuiz12031-bot`；没有刘译翔，没有外部协作者，也没有待接受的邀请。
- `Settings → Rules` 或 `Settings → Branches`：已开启 `main` 分支保护；
  禁止强制推送，禁止删除分支，不强制所有者使用 PR，正常网页上传不受影响。
- 无痕窗口：建议再手动确认未登录访客只能查看和下载，不能修改。

## 日常更新

- 在 GitHub 网页进入目标目录，选择 `Add file → Upload files`。
- 必须保持原路径，例如更新 `04_analysis/mae.csv` 时不能上传到仓库根目录。
- 每次提交说明写清楚阶段和内容。
- 小型文字修改可以直接用网页编辑器或铅笔图标完成。
- 只提交文字、输入文件、脚本、小型 CSV、图和报告。
- 不提交 `*.gbw`、`*.densities`、`*.traj` 或完整的大型 `*.out` 文件。
- 不执行强制推送，不删除已经公开的历史记录。
- 定期把整个仓库文件夹复制到移动硬盘或学校网盘作为本地备份。

## 接收刘译翔的工作

- 让他通过邮件发送原始压缩包，不要只发截图或聊天记录。
- 保存原始 `.eml`、原始附件和 `SHA256SUMS.txt` 到 `submissions/liu/`。
- 原文件只读保存，不修改、不覆盖；分析和整理放到 `04_analysis/`。
- 每次接收后用网页上传证据文件，并更新 `00_admin/contribution_log.md`，
  记录提交时间和 GitHub 提交编号。
