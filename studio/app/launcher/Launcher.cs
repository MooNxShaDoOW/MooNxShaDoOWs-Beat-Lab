// ShaDoOWs Studio.exe - the native app window (built on the PC by build_app.bat with the C# compiler that ships with
// Windows). A real Windows program: its own window, icon and dark title bar, showing the studio's interface through
// WebView2 (the display component built into Windows, as Office and Teams use) - no browser opens, no sign-in, no tabs.
// Starts the studio hidden, shows a startup screen until it answers, stops the studio when the window closes.
using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Net;
using System.Runtime.InteropServices;
using System.Threading;
using System.Threading.Tasks;
using System.Windows.Forms;
using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.WinForms;

[assembly: System.Reflection.AssemblyTitle("MooNxShaDoOW's Beat Lab")]
[assembly: System.Reflection.AssemblyProduct("MooNxShaDoOW's Beat Lab")]
[assembly: System.Reflection.AssemblyVersion("1.4.0.0")]

// Windows taskbar progress (the green bar on the taskbar button while a beat is being made)
[ComImport, Guid("ea1afb91-9e28-4b86-90e9-9e9f8a5eefaf"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
interface ITaskbarList3
{
    void HrInit(); void AddTab(IntPtr h); void DeleteTab(IntPtr h); void ActivateTab(IntPtr h); void SetActiveAlt(IntPtr h);
    void MarkFullscreenWindow(IntPtr h, [MarshalAs(UnmanagedType.Bool)] bool full);
    void SetProgressValue(IntPtr h, ulong done, ulong total);
    void SetProgressState(IntPtr h, int flags);
}
[ComImport, Guid("56FDF344-FD6D-11d0-958A-006097C9A090"), ClassInterface(ClassInterfaceType.None)]
class TaskbarList { }

class StudioWindow : Form
{
    static int Port = 8765;   // 19 Dec: another program on 8765? the studio takes the next free port (8766-8789)
    static string Url = "http://127.0.0.1:" + Port + "/";

    static bool PortFree(int p)
    {
        try { var l = new System.Net.Sockets.TcpListener(IPAddress.Loopback, p); l.Start(); l.Stop(); return true; }
        catch { return false; }
    }
    readonly string appDir, studioDir, stateFile;
    Process server;
    WebView2 web;
    bool busy, full, active = true, appShown, helloSeen, nativeFrame;
    int reloads;
    Rectangle preFull; FormWindowState preFullState;
    ITaskbarList3 taskbar;

    // ---- one Windows job for everything the studio starts (Python, its workers, FFmpeg, yt-dlp): in Task Manager it all
    // sits under "MooNxShaDoOW's Beat Lab", and if this window is ended or crashes, nothing is left running on its own
    [StructLayout(LayoutKind.Sequential)] struct JobBasic
    {
        public long PerProcessUserTimeLimit, PerJobUserTimeLimit; public uint LimitFlags;
        public UIntPtr MinimumWorkingSetSize, MaximumWorkingSetSize; public uint ActiveProcessLimit;
        public UIntPtr Affinity; public uint PriorityClass, SchedulingClass;
    }
    [StructLayout(LayoutKind.Sequential)] struct JobIo { public ulong R, W, O, RB, WB, OB; }
    [StructLayout(LayoutKind.Sequential)] struct JobExtended
    {
        public JobBasic Basic; public JobIo Io;
        public UIntPtr ProcessMemoryLimit, JobMemoryLimit, PeakProcessMemoryUsed, PeakJobMemoryUsed;
    }
    [DllImport("kernel32.dll", CharSet = CharSet.Unicode)] static extern IntPtr CreateJobObject(IntPtr a, string name);
    [DllImport("kernel32.dll")] static extern bool SetInformationJobObject(IntPtr job, int cls, ref JobExtended info, int size);
    [DllImport("kernel32.dll")] static extern bool AssignProcessToJobObject(IntPtr job, IntPtr process);
    static IntPtr studioJob = IntPtr.Zero;

    static void KeepWithWindow(Process p)
    {
        try
        {
            if (studioJob == IntPtr.Zero)
            {
                var j = CreateJobObject(IntPtr.Zero, null);
                var info = new JobExtended();
                info.Basic.LimitFlags = 0x2000 | 0x800;                          // KILL_ON_JOB_CLOSE | BREAKAWAY_OK (what it opens for you - a player, a browser - may leave)
                if (j != IntPtr.Zero && SetInformationJobObject(j, 9, ref info, Marshal.SizeOf(typeof(JobExtended)))) studioJob = j;
            }
            if (studioJob != IntPtr.Zero) AssignProcessToJobObject(studioJob, p.Handle);
        }
        catch { }
    }

    [DllImport("dwmapi.dll")] static extern int DwmSetWindowAttribute(IntPtr h, int attr, ref int val, int size);
    [StructLayout(LayoutKind.Sequential)] struct MARGINS { public int L, R, T, B; }
    [DllImport("dwmapi.dll")] static extern int DwmExtendFrameIntoClientArea(IntPtr h, ref MARGINS m);
    [StructLayout(LayoutKind.Sequential)] struct RECT { public int Left, Top, Right, Bottom; }
    [StructLayout(LayoutKind.Sequential)] struct FLASHWINFO { public uint cbSize; public IntPtr hwnd; public uint dwFlags, uCount, dwTimeout; }
    [DllImport("user32.dll")] static extern bool FlashWindowEx(ref FLASHWINFO f);
    [DllImport("user32.dll")] static extern bool IsZoomed(IntPtr h);
    [DllImport("user32.dll")] static extern int GetSystemMetrics(int i);
    [DllImport("user32.dll")] static extern bool ReleaseCapture();
    [DllImport("user32.dll")] static extern IntPtr SendMessage(IntPtr h, int msg, IntPtr w, IntPtr l);
    [DllImport("user32.dll")] static extern bool SetWindowPos(IntPtr h, IntPtr after, int x, int y, int cx, int cy, uint flags);

    public StudioWindow()
    {
        appDir = Path.GetDirectoryName(Application.ExecutablePath);
        studioDir = Directory.GetParent(appDir).FullName;
        stateFile = Path.Combine(appDir, "window.txt");
        Text = "MooNxShaDoOW's Beat Lab";
        try { Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath); } catch { }
        BackColor = Color.FromArgb(10, 10, 16);   // same colour as the studio's own title bar
        MinimumSize = new Size(980, 640);
        StartPosition = FormStartPosition.CenterScreen;
        Size = new Size(1320, 860);
        RestoreBounds_();
        web = new WebView2 { Dock = DockStyle.Fill, DefaultBackgroundColor = Color.FromArgb(7, 7, 12) };
        Controls.Add(web);
        Load += OnLoad;
        FormClosing += OnClosing;
        Resize += (o, a) => { Padding = new Padding(0, IsZoomed(Handle) || full || nativeFrame ? 0 : 4, 0, 0); SendState(); };
        Activated += (o, a) => { active = true; SendState(); };
        Deactivate += (o, a) => { active = false; SendState(); };
    }

    // ---- custom title bar: the Windows caption is removed (WM_NCCALCSIZE) but the frame stays, so resizing, Snap,
    // Aero shake, the minimise/maximise animations and the shadow all keep working. The studio draws its own bar.
    protected override void WndProc(ref Message m)
    {
        if (m.Msg == 0x0083 && m.WParam != IntPtr.Zero && !full && !nativeFrame)          // WM_NCCALCSIZE
        {
            var r = (RECT)Marshal.PtrToStructure(m.LParam, typeof(RECT));
            int top = r.Top;
            base.WndProc(ref m);
            r = (RECT)Marshal.PtrToStructure(m.LParam, typeof(RECT));
            r.Top = top + (IsZoomed(Handle) ? GetSystemMetrics(33) + GetSystemMetrics(92) : 0);   // maximised: keep off-screen frame out
            Marshal.StructureToPtr(r, m.LParam, false);
            m.Result = IntPtr.Zero;
            return;
        }
        base.WndProc(ref m);
        if (m.Msg == 0x0084 && (int)m.Result == 1 && !full && !nativeFrame && !IsZoomed(Handle))   // WM_NCHITTEST on the thin top strip
        {
            var p = PointToClient(new Point((short)((long)m.LParam & 0xFFFF), (short)(((long)m.LParam >> 16) & 0xFFFF)));
            if (p.Y < 4) m.Result = (IntPtr)(p.X < 10 ? 13 : p.X > ClientSize.Width - 10 ? 14 : 12);
        }
    }

    void Post(string msg) { try { if (web.CoreWebView2 != null) web.CoreWebView2.PostWebMessageAsString(msg); } catch { } }
    void SendState() { Post("state:" + (IsZoomed(Handle) ? 1 : 0) + "," + (TopMost ? 1 : 0) + "," + (full ? 1 : 0) + "," + (active ? 1 : 0)); }

    void Fullscreen(bool on)
    {
        if (on == full) return;
        if (on)
        {
            preFullState = WindowState; if (WindowState == FormWindowState.Maximized) WindowState = FormWindowState.Normal;
            preFull = Bounds; full = true; FormBorderStyle = FormBorderStyle.None; Padding = new Padding(0);
            Bounds = Screen.FromControl(this).Bounds;
        }
        else
        {
            full = false; FormBorderStyle = FormBorderStyle.Sizable; Bounds = preFull; WindowState = preFullState;
            SetWindowPos(Handle, IntPtr.Zero, 0, 0, 0, 0, 0x0027);
        }
        try { if (taskbar != null) taskbar.MarkFullscreenWindow(Handle, on); } catch { }
        SendState();
    }

    void Progress(string v)
    {
        try
        {
            if (taskbar == null) { taskbar = (ITaskbarList3)new TaskbarList(); taskbar.HrInit(); }
            if (v == "off") taskbar.SetProgressState(Handle, 0);
            else if (v == "-1") taskbar.SetProgressState(Handle, 1);
            else { taskbar.SetProgressState(Handle, 2); taskbar.SetProgressValue(Handle, (ulong)Math.Max(0, Math.Min(100, int.Parse(v))), 100); }
        }
        catch { }
    }

    void Flash()
    {
        if (active) return;
        var f = new FLASHWINFO { hwnd = Handle, dwFlags = 3 | 12, uCount = 3, dwTimeout = 0 };   // caption+tray until focused
        f.cbSize = (uint)Marshal.SizeOf(f);
        FlashWindowEx(ref f);
    }

    void PickFolder(string current)
    {
        using (var d = new FolderBrowserDialog())
        {
            d.Description = "Where should MooNxShaDoOW's Beat Lab save new beats?";
            d.ShowNewFolderButton = true;
            try { if (Directory.Exists(current)) d.SelectedPath = current; } catch { }
            if (d.ShowDialog(this) == DialogResult.OK && !string.IsNullOrEmpty(d.SelectedPath)) Post("folder:" + d.SelectedPath);
        }
    }

    void PickTag()
    {
        using (var d = new OpenFileDialog())
        {
            d.Title = "Your producer tag (an audio file, up to 8 s)";
            d.Filter = "Audio|*.wav;*.mp3;*.flac;*.ogg;*.m4a;*.aiff|All files|*.*";
            if (d.ShowDialog(this) == DialogResult.OK && !string.IsNullOrEmpty(d.FileName)) Post("tagfile:" + d.FileName);
        }
    }

    void OnMessage(string m)
    {
        if (m == "drag") { if (full) return; ReleaseCapture(); SendMessage(Handle, 0x00A1, (IntPtr)2, IntPtr.Zero); }   // WM_NCLBUTTONDOWN, HTCAPTION
        else if (m == "min") WindowState = FormWindowState.Minimized;
        else if (m == "max") { if (full) Fullscreen(false); else WindowState = IsZoomed(Handle) ? FormWindowState.Normal : FormWindowState.Maximized; }
        else if (m == "close") Close();
        else if (m == "pin") { TopMost = !TopMost; SendState(); }
        else if (m == "full") Fullscreen(!full);
        else if (m == "unfull") Fullscreen(false);
        else if (m == "hello") { helloSeen = true; SendState(); }
        else if (m.StartsWith("busy:")) busy = m == "busy:1";
        else if (m.StartsWith("prog:")) Progress(m.Substring(5));
        else if (m == "done") Flash();
        else if (m.StartsWith("pickfolder:")) PickFolder(m.Substring(11));
        else if (m == "pickfile:tag") PickTag();
    }

    protected override void OnHandleCreated(EventArgs e)
    {
        base.OnHandleCreated(e);
        try
        {
            int on = 1; DwmSetWindowAttribute(Handle, 20, ref on, 4);              // dark title bar
            int cap = 0x000C0A0A; DwmSetWindowAttribute(Handle, 35, ref cap, 4);   // caption colour (Windows 11)
            int txt = 0x00F5EBEC; DwmSetWindowAttribute(Handle, 36, ref txt, 4);   // caption text
            var mg = new MARGINS { T = 1 }; DwmExtendFrameIntoClientArea(Handle, ref mg);   // keeps the window shadow
            SetWindowPos(Handle, IntPtr.Zero, 0, 0, 0, 0, 0x0027);                          // apply the caption-less frame
        }
        catch { }
    }

    void RestoreBounds_()
    {
        try
        {
            var p = File.ReadAllText(stateFile).Split(',');
            var r = new Rectangle(int.Parse(p[0]), int.Parse(p[1]), int.Parse(p[2]), int.Parse(p[3]));
            if (Screen.FromRectangle(r).WorkingArea.IntersectsWith(r)) { StartPosition = FormStartPosition.Manual; Bounds = r; }
            if (p.Length > 4 && p[4] == "max") WindowState = FormWindowState.Maximized;
        }
        catch { }
    }

    static bool Up()
    {
        try
        {
            var rq = (HttpWebRequest)WebRequest.Create(Url + "api/ping");
            rq.Timeout = 700; rq.Proxy = null;
            using (var rs = (HttpWebResponse)rq.GetResponse()) return rs.StatusCode == HttpStatusCode.OK;
        }
        catch { return false; }
    }

    // the folder was moved or renamed after Setup: Python's starters still point at the old place (moved.bat puts them right, in under a second)
    void PutRight()
    {
        try
        {
            string cfg = Path.Combine(studioDir, @".venv\pyvenv.cfg"), bat = Path.Combine(studioDir, "moved.bat");
            if (!File.Exists(cfg) || !File.Exists(bat)) return;
            foreach (string line in File.ReadAllLines(cfg))
            {
                string[] kv = line.Split(new[] { '=' }, 2);
                if (kv.Length != 2 || kv[0].Trim() != "home") continue;
                if (File.Exists(Path.Combine(kv[1].Trim(), "python.exe"))) return;
                var p = Process.Start(new ProcessStartInfo("cmd.exe", "/c \"\"" + bat + "\"\"")
                                      { WorkingDirectory = studioDir, UseShellExecute = false, CreateNoWindow = true });
                p.WaitForExit(60000);
                return;
            }
        }
        catch { }                                           // starting it the usual way says what is wrong
    }

    void StartServer()
    {
        if (Up()) return;                                   // the studio is already running (on 8765)
        if (!PortFree(Port))                               // something else holds 8765: use the next free port
        {
            for (int p = 8766; p < 8790; p++)          // (8790 and up belong to other programs)
            {
                Port = p; Url = "http://127.0.0.1:" + p + "/";
                if (Up()) return;                          // the studio already runs on this one
                if (PortFree(p)) break;
            }
        }
        string py = Path.Combine(studioDir, @".venv\Scripts\pythonw.exe");
        if (!File.Exists(py)) py = Path.Combine(studioDir, @".venv\Scripts\python.exe");
        PutRight();
        string script = Path.Combine(appDir, "studio_app.py");
        if (!File.Exists(py) || !File.Exists(script))
            throw new FileNotFoundException("The studio wasn't found next to this program:\n" + py + "\n" + script);
        server = Process.Start(new ProcessStartInfo(py, "\"" + script + "\" --port=" + Port)
                               { WorkingDirectory = studioDir, UseShellExecute = false, CreateNoWindow = true });
        KeepWithWindow(server);
    }

    async void OnLoad(object s, EventArgs e)
    {
        try { StartServer(); }
        catch (Exception ex) { MessageBox.Show(ex.Message, "MooNxShaDoOW's Beat Lab", MessageBoxButtons.OK, MessageBoxIcon.Error); Close(); return; }
        try
        {
            var env = await CoreWebView2Environment.CreateAsync(null, Path.Combine(appDir, "webview_data"));
            await web.EnsureCoreWebView2Async(env);
        }
        catch (Exception ex)
        {
            // no WebView2 on this PC (rare on Windows 10/11): offer the default browser instead
            if (MessageBox.Show("This PC is missing the Windows WebView2 component (" + ex.Message + ").\n\nOpen MooNxShaDoOW's Beat Lab in your browser instead?",
                                "MooNxShaDoOW's Beat Lab", MessageBoxButtons.YesNo, MessageBoxIcon.Warning) == DialogResult.Yes)
            {
                Process.Start(Url);
                MessageBox.Show("MooNxShaDoOW's Beat Lab is open in your browser.\nClick OK to quit the studio.", "MooNxShaDoOW's Beat Lab");
            }
            Close();
            return;
        }
        var cw = web.CoreWebView2;
        cw.Settings.AreDevToolsEnabled = false;
        cw.Settings.AreDefaultContextMenusEnabled = false;
        cw.Settings.IsStatusBarEnabled = false;
        cw.Settings.AreBrowserAcceleratorKeysEnabled = false;   // no browser shortcuts (Ctrl+P, F5...) - the studio's own keys stay
        cw.Settings.IsZoomControlEnabled = true;
        try { cw.Settings.IsNonClientRegionSupportEnabled = true; } catch { }   // title bar dragging/snapping by CSS app-region
        cw.WebMessageReceived += (o, a) => { try { OnMessage(a.TryGetWebMessageAsString() ?? ""); } catch { } };
        cw.NavigationCompleted += (o, a) => SendState();
        // the studio is one page: once it's open, nothing (a stray Back button, a link) navigates the window away from it
        cw.NavigationStarting += (o, a) =>
        {
            if (!appShown) return;
            if (a.Uri.StartsWith(Url, StringComparison.OrdinalIgnoreCase)) return;
            a.Cancel = true;   // e.g. Back to the startup screen - stay in the studio
            if (a.Uri.StartsWith("https://", StringComparison.OrdinalIgnoreCase) || a.Uri.StartsWith("http://", StringComparison.OrdinalIgnoreCase))
                try { Process.Start(a.Uri); } catch { }   // a real web link opens in your browser
        };
        cw.PermissionRequested += (o, a) => {   // only for our own page: messages, and the microphone when Record is pressed
            Uri u;
            if (!Uri.TryCreate(a.Uri, UriKind.Absolute, out u) || u.Scheme != "http" || u.Host != "127.0.0.1" || u.Port != Port) return;
            if (a.PermissionKind == CoreWebView2PermissionKind.Notifications || a.PermissionKind == CoreWebView2PermissionKind.Microphone) a.State = CoreWebView2PermissionState.Allow;
        };
        cw.NewWindowRequested += (o, a) => { a.Handled = true; try { Process.Start(a.Uri); } catch { } };   // links open outside
        cw.DocumentTitleChanged += (o, a) => { try { if (cw.DocumentTitle.IndexOf("://") < 0) Text = cw.DocumentTitle; } catch { } };   // (a page without its title yet gives its address)
        string splash = Path.Combine(appDir, @"ui\splash.html");
        if (File.Exists(splash)) web.Source = new UriBuilder(new Uri(splash)) { Query = "port=" + Port }.Uri;   // the port in use
        // when the studio answers, open it
        await Task.Run(() => { for (int i = 0; i < 1200 && !Up(); i++) Thread.Sleep(250); });
        if (!IsDisposed) { appShown = true; web.Source = new Uri(Url); Watchdog(); }
    }

    // ---- the page says "hello" once its code runs. No hello: reload it (3 times, 8 s apart); still nothing: the normal
    // Windows title bar comes back, so the window can always be moved and closed (MooNxShaDoOW 18 Dec: no X when the page broke)
    void Watchdog()
    {
        var watch = new System.Windows.Forms.Timer { Interval = 8000 };
        watch.Tick += (o, a) =>
        {
            if (helloSeen || IsDisposed) { watch.Stop(); watch.Dispose(); return; }
            if (reloads < 3) { reloads++; try { web.Reload(); } catch { } return; }
            watch.Stop(); watch.Dispose();
            nativeFrame = true;
            Padding = new Padding(0);
            SetWindowPos(Handle, IntPtr.Zero, 0, 0, 0, 0, 0x0027);   // SWP_FRAMECHANGED | NOMOVE | NOSIZE | NOZORDER
        };
        watch.Start();
    }

    void OnClosing(object s, FormClosingEventArgs e)
    {
        if (busy && e.CloseReason == CloseReason.UserClosing &&
            MessageBox.Show(this, "A beat is still being made. Closing now stops it.\n\nClose MooNxShaDoOW's Beat Lab anyway?", "MooNxShaDoOW's Beat Lab",
                            MessageBoxButtons.YesNo, MessageBoxIcon.Question, MessageBoxDefaultButton.Button2) != DialogResult.Yes)
        { e.Cancel = true; return; }
        if (full) Fullscreen(false);
        try
        {
            var r = WindowState == FormWindowState.Normal ? Bounds : RestoreBounds;
            File.WriteAllText(stateFile, r.X + "," + r.Y + "," + r.Width + "," + r.Height + "," + (WindowState == FormWindowState.Maximized ? "max" : "normal"));
        }
        catch { }
        try
        {
            var rq = (HttpWebRequest)WebRequest.Create(Url + "api/shutdown");
            rq.Method = "POST"; rq.ContentLength = 0; rq.Timeout = 1500; rq.Proxy = null;
            rq.GetResponse().Close();
        }
        catch { }
        try { if (server != null && !server.HasExited) server.Kill(); } catch { }
    }

    [STAThread]
    static void Main()
    {
        bool first;
        using (new Mutex(true, "ShaDoOWsStudio.Window", out first))
        {
            if (!first) { MessageBox.Show("MooNxShaDoOW's Beat Lab is already open.", "MooNxShaDoOW's Beat Lab"); return; }
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            Application.Run(new StudioWindow());
        }
    }
}
