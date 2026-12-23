# 衡鉴 Windows 双模型版

[English](README.md) | 中文

这个目录保存衡鉴图标 v1.1、品牌插件、Windows 启动器与双模型配置。只在打包时改写发行资源，保留上游源码。默认对话和搜索使用 DeepSeek Flash，用户可以切换到 Qwen3.8-27B 对话。两个模型均声明文本和图片输入。模型、网关和账号界面开关见 [配置模板](profile/cordis.patch.yml)。

## 在 Windows x64 打包

使用 Python 3.10+、Node.js、Windows 自带的 .NET Framework 4 编译器。在仓库根目录执行 `pnpm install --frozen-lockfile`，使用锁文件中的 resedit 1.7.2。输入为受信任的 DSH 0.3.0-rc.4 未签名完整 ZIP，根目录应有 `DeepSeek Harness.exe` 和 `resources`。也可以复用此版本的衡鉴发行 ZIP，此时只读取其中的 `App/`。

首次验证使用占位凭证，生成的包不能在线调用模型。

```powershell
python hengjian/build.py ..\dist\DSH-0.3.0-rc.4-win-x64-full.zip ..\dist\preview.zip --dry-run
```

正式打包请使用具有独立限额的 New API 令牌。下列示例使用 PowerShell 7，令牌通过进程环境传入。输出目录需提前存在，脚本拒绝覆盖已有文件或将包写到仓库内。

```powershell
try {
    $env:HENGJIAN_NEW_API_KEY = Read-Host '衡鉴专属 Key' -MaskInput
    python hengjian/build.py ..\dist\DSH-0.3.0-rc.4-win-x64-full.zip ..\dist\Hengjian.zip
} finally {
    Remove-Item Env:HENGJIAN_NEW_API_KEY -ErrorAction SilentlyContinue
}
```

**正式包内的 Data/.credentials.yaml 含明文凭证。** 只私下交付给指定用户。不要提交、发布或重新分发运行过的目录。客户端默认工作区在用户目录下，删除程序不会删除文档。

解压后用 `启动衡鉴.exe` 验证侧栏、首页标志、窗口名称和模型菜单。更换上游版本时，重新核对 ASAR 文件布局、语言资源和程序图标。Windows ICO 包含 16、24、32、48、64、128 和 256 像素七档图标，替换素材时需同步更新 ICO。
