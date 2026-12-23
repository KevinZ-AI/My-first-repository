# My-first-repository

这是我的第一个 Git 仓库，默认分支为 `main`。

## premium-ppt

[premium-ppt](premium-ppt/premium-ppt/SKILL.md) 是一套中文演示文稿制作指南，涵盖内容策划、图表设计和逐页验收。技能文件在 [premium-ppt/premium-ppt/](premium-ppt/premium-ppt/) 目录下。

### 检查本地演示文稿

仓库提供一个只依赖 Python 3 标准库的 [PPTX 检查脚本](premium-ppt/premium-ppt/scripts/audit_pptx.py)。在仓库根目录运行以下命令，将文件路径和预期页数换成实际值：

```bash
python premium-ppt/premium-ppt/scripts/audit_pptx.py "example.pptx" --expected-slides 12
```

不需要核对页数时可省略 `--expected-slides 12`。脚本会检查 ZIP 和 XML 结构、幻灯片引用及页数，并提示可能越界的对象和残留占位文字。出现 `ERROR` 时检查失败，`REVIEW` 表示需要人工复核。

请仅检查来源可信、大小合理的本地文件。脚本没有限制解压后的总大小，也不会渲染页面。文字遮挡、字体替换和实际显示效果仍需逐页查看。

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

## 许可证

本项目采用 [MIT 许可证](LICENSE)。复制或分发本项目或其实质性部分时，请保留版权声明和许可声明。

[参考资料](premium-ppt/premium-ppt/references/research-basis.md)所列外部作品遵循各自的许可条款。本项目的 MIT 许可不涵盖旧版中的铅笔图标。
