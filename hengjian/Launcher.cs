using System;
using System.Diagnostics;
using System.IO;
using System.Windows.Forms;

class Launcher
{
    [STAThread]
    static void Main()
    {
        try
        {
            var root = AppDomain.CurrentDomain.BaseDirectory;
            var app = Path.Combine(root, @"App\DeepSeek Harness.exe");
            var data = Path.Combine(root, "Data");
            if (!File.Exists(app) || !File.Exists(Path.Combine(data, ".credentials.yaml")))
                throw new Exception("请先完整解压 ZIP，再从解压目录启动。");

            var browser = Directory.CreateDirectory(Path.Combine(root, "BrowserData"));
            var agents = Directory.CreateDirectory(Path.Combine(root, "AgentData"));
            var workspace = Directory.CreateDirectory(Path.Combine(root, "Workspace"));
            var start = new ProcessStartInfo(app, "--user-data-dir=\"" + browser.FullName + "\" --lang=zh-CN");
            start.UseShellExecute = false;
            start.WorkingDirectory = workspace.FullName;
            start.EnvironmentVariables["DSH_HOME"] = data;
            start.EnvironmentVariables["DSH_AGENTS_HOME"] = agents.FullName;
            foreach (var key in new[] {
                "DEEPSEEK_API_KEY", "DEEPSEEK_BASE_URL", "DEEPSEEK_SEARCH_BASE_URL",
                "HENGJIAN_NEW_API_KEY", "DSH_BUNDLED_SKILL_DIR", "ELECTRON_RUN_AS_NODE"
            }) start.EnvironmentVariables.Remove(key);
            Process.Start(start);
        }
        catch (Exception error)
        {
            MessageBox.Show(error.Message, "衡鉴专属构建");
        }
    }
}
