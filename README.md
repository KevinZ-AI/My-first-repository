# My-first-repository

这是我的第一个 Git 仓库，默认分支为 `main`。

## 提交更改

在仓库根目录打开终端。以更新项目说明和忽略规则为例，先查看工作区状态，再暂存并检查改动：

```bash
git status --short
git add README.md .gitignore
git diff --cached
```

确认内容无误后，创建本地提交：

```bash
git commit -m "更新项目说明和忽略规则"
```

## 本地配置

`.gitignore` 已排除本地环境文件、日志和常见临时文件。需要共享配置示例时，可在 `.env.example` 中使用占位值，真实密钥请保存在本地的 `.env` 中。
