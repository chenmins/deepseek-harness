# Hengjian dual-model desktop for Windows

English | [中文](README.zh.md)

This directory contains Hengjian icons v1.1, the branding plugin, Windows launcher and dual-model profile. Packaging changes distribution resources only. DeepSeek Flash handles chat and search by default. Users can switch chat to Qwen3.8-27B. Both models accept text and images. The [profile template](profile/cordis.patch.yml) sets the models, gateway and account UI switches.

## Package on Windows x64

Use Python 3.10+, Node.js and the .NET Framework 4 compiler included with Windows. Run `pnpm install --frozen-lockfile` at the repository root to install the locked resedit 1.7.2 dependency. Supply a trusted unsigned DSH 0.3.0-rc.4 full ZIP with `DeepSeek Harness.exe` and `resources` at the top level. For a Hengjian release ZIP of this version, the builder reads only `App/`.

Use a placeholder credential for the first check. This build cannot make authenticated model calls.

```powershell
python hengjian/build.py ..\dist\DSH-0.3.0-rc.4-win-x64-full.zip ..\dist\preview.zip --dry-run
```

Use a dedicated New API token with a spending limit for delivery. This PowerShell 7 example passes the token through the process environment. Create the output directory first. The builder rejects existing output files and paths inside the repository.

```powershell
try {
    $env:HENGJIAN_NEW_API_KEY = Read-Host '衡鉴专属 Key' -MaskInput
    python hengjian/build.py ..\dist\DSH-0.3.0-rc.4-win-x64-full.zip ..\dist\Hengjian.zip
} finally {
    Remove-Item Env:HENGJIAN_NEW_API_KEY -ErrorAction SilentlyContinue
}
```

**Data/.credentials.yaml contains a plaintext credential in delivery builds.** Deliver the archive privately to its intended recipient. Never commit, publish or redistribute a directory after running it. The default workspace lives under the user profile and survives removal of the app.

After extraction, run `启动衡鉴.exe` and check the sidebar, home logo, window title and model menu. Recheck the ASAR layout, localized strings and app icons when upgrading upstream. Keep the ICO in sync with artwork at 16, 24, 32, 48, 64, 128 and 256 pixels.
