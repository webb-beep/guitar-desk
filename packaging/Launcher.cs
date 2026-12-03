using System;
using System.Diagnostics;
using System.IO;
using System.Text.RegularExpressions;
using System.Windows.Forms;

internal static class Launcher {
    [STAThread]
    static int Main() {
        try {
            string root = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "GuitarDesk");
            string revision = File.ReadAllText(Path.Combine(root, "current.txt")).Trim();
            if (!Regex.IsMatch(revision, @"\A[0-9a-f]{40}-[\w-]+\z")) throw new IOException("Invalid installation. Run Guitar Desk Setup again.");
            string app = Path.Combine(root, "versions", revision);
            var start = new ProcessStartInfo(Path.Combine(app, @"env\Scripts\pythonw.exe"), "guitar_desk.py");
            start.WorkingDirectory = app;
            start.UseShellExecute = false;
            start.EnvironmentVariables["GUITAR_DESK_DATA"] = Directory.CreateDirectory(Path.Combine(root, "settings")).FullName;
            Process.Start(start);
            return 0;
        } catch (Exception error) {
            MessageBox.Show(error.Message, "Guitar Desk", MessageBoxButtons.OK, MessageBoxIcon.Error);
            return 1;
        }
    }
}
