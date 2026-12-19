// Setup.exe and Uninstall.exe at the top of the release folder - built by make_release with the C# compiler that ships
// with Windows (the same one that builds the app window). They only start studio\Setup.bat or studio\uninstall.bat:
// a familiar double-click for people who look for "Setup.exe". The program name decides which one it starts.
using System;
using System.Diagnostics;
using System.IO;
using System.Windows.Forms;

[assembly: System.Reflection.AssemblyTitle("MooNxShaDoOW's Beat Lab - Setup")]
[assembly: System.Reflection.AssemblyProduct("MooNxShaDoOW's Beat Lab")]
[assembly: System.Reflection.AssemblyCompany("MooNxShaDoOW")]
[assembly: System.Reflection.AssemblyVersion("1.0.0.0")]

static class SetupLauncher
{
    [STAThread]
    static void Main()
    {
        string exe = Application.ExecutablePath;
        string top = Path.GetDirectoryName(exe);
        bool un = Path.GetFileNameWithoutExtension(exe).ToLowerInvariant().Contains("uninstall");
        string bat = Path.Combine(top, "studio", un ? "uninstall.bat" : "Setup.bat");
        if (!File.Exists(bat))
        {
            MessageBox.Show("The \"studio\" folder is missing next to this file.\n\nUnzip the whole MooNxShaDoOW's Beat Lab folder " +
                            "(not just this file) and try again.", "MooNxShaDoOW's Beat Lab", MessageBoxButtons.OK, MessageBoxIcon.Warning);
            return;
        }
        if (top.StartsWith(Path.GetTempPath(), StringComparison.OrdinalIgnoreCase))
        {
            MessageBox.Show("It looks like this is running from inside the zip file.\n\nRight-click the zip > Extract All..., then open " +
                            "Setup from the extracted folder.", "MooNxShaDoOW's Beat Lab", MessageBoxButtons.OK, MessageBoxIcon.Warning);
            return;
        }
        var psi = new ProcessStartInfo("cmd.exe", "/c \"\"" + bat + "\"\"");
        psi.WorkingDirectory = Path.GetDirectoryName(bat);
        psi.UseShellExecute = false;
        try { Process.Start(psi); }
        catch (Exception e) { MessageBox.Show("Couldn't start: " + e.Message, "MooNxShaDoOW's Beat Lab"); }
    }
}
