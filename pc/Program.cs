using System;
using System.Drawing;
using System.IO;
using System.Threading.Tasks;
using System.Windows.Forms;
using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.WinForms;

namespace PetirLangitPC
{
    static class Program
    {
        [STAThread]
        static void Main()
        {
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            Application.Run(new MainForm());
        }
    }

    class MainForm : Form
    {
        const string Host = "game.local";
        static readonly string Home = "https://" + Host + "/launcher.html";
        readonly WebView2 wv;
        bool full;
        FormWindowState prevState = FormWindowState.Maximized;

        // Jembatan yang meniru AndroidApp di APK, plus tombol F11 dan Esc untuk PC.
        const string Bridge = @"
window.AndroidApp={setOrientation:function(){},exit:function(){window.chrome.webview.postMessage('exit')}};
document.addEventListener('DOMContentLoaded',function(){
  document.documentElement.classList.add('pc');
  if(location.pathname.endsWith('/launcher.html')){
    var d=document.createElement('div');d.textContent='F11: layar penuh  ·  Esc: kembali ke menu game';
    d.style.cssText='position:fixed;right:14px;bottom:10px;color:#9aa3ad;font:13px sans-serif;pointer-events:none;z-index:9';
    document.body.appendChild(d);
  }
});
addEventListener('keydown',function(e){
  if(e.key==='F11'){e.preventDefault();window.chrome.webview.postMessage('full');return;}
  if(e.key==='Escape'){
    var p=location.pathname;
    if(p.endsWith('/launcher.html')||p.endsWith('/index.html')&&p.split('/').length<=2||p.indexOf('/lahap/')>=0)return;
    var r=window.__appBack?window.__appBack():'exit';
    if(r==='exit')window.chrome.webview.postMessage('exit');
  }
},true);
";

        public MainForm()
        {
            Text = "Petir Langit · Serbuan Zombie · Rusuh Jalanan · Lahap Laut";
            BackColor = Color.Black;
            try { Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath); } catch { }
            StartPosition = FormStartPosition.CenterScreen;
            Size = new Size(1280, 800);
            MinimumSize = new Size(640, 400);
            WindowState = FormWindowState.Maximized;

            wv = new WebView2 { Dock = DockStyle.Fill, DefaultBackgroundColor = Color.Black };
            Controls.Add(wv);
            Load += async (s, e) => await Init();
            Resize += (s, e) => { if (WindowState == FormWindowState.Minimized) Js("window.__appPause&&window.__appPause()"); };
            Deactivate += (s, e) => Js("window.__appPause&&window.__appPause()");
        }

        async Task Init()
        {
            string data = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "PetirLangitPC");
            try
            {
                var opt = new CoreWebView2EnvironmentOptions("--autoplay-policy=no-user-gesture-required");
                var env = await CoreWebView2Environment.CreateAsync(null, data, opt);
                await wv.EnsureCoreWebView2Async(env);
            }
            catch (Exception ex)
            {
                MessageBox.Show(this,
                    "Komponen Microsoft Edge WebView2 Runtime belum terpasang di PC ini.\n\n" +
                    "Silakan jalankan ulang installer Petir Langit (installer akan memasangnya), " +
                    "atau unduh \"WebView2 Runtime\" dari situs Microsoft.\n\nDetail: " + ex.Message,
                    "Petir Langit", MessageBoxButtons.OK, MessageBoxIcon.Warning);
                Close();
                return;
            }

            var c = wv.CoreWebView2;
            string assets = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "assets");
            c.SetVirtualHostNameToFolderMapping(Host, assets, CoreWebView2HostResourceAccessKind.Allow);
            c.Settings.AreDevToolsEnabled = false;
            c.Settings.IsStatusBarEnabled = false;
            c.Settings.AreDefaultContextMenusEnabled = false;
            c.Settings.IsZoomControlEnabled = false;
            c.Settings.AreBrowserAcceleratorKeysEnabled = false;
            c.Settings.IsPinchZoomEnabled = false;
            await c.AddScriptToExecuteOnDocumentCreatedAsync(Bridge);
            c.WebMessageReceived += (s, e) =>
            {
                string m = null;
                try { m = e.TryGetWebMessageAsString(); } catch { }
                if (m == "exit") GoHomeOrClose();
                else if (m == "full") ToggleFull();
            };
            c.NewWindowRequested += (s, e) =>
            {
                e.Handled = true;
                try { System.Diagnostics.Process.Start(e.Uri); } catch { }
            };
            c.Navigate(Home);
        }

        void GoHomeOrClose()
        {
            var src = wv.Source;
            if (src != null && !src.AbsolutePath.EndsWith("/launcher.html", StringComparison.OrdinalIgnoreCase))
                wv.CoreWebView2.Navigate(Home);
            else
                Close();
        }

        void ToggleFull()
        {
            if (!full)
            {
                prevState = WindowState;
                FormBorderStyle = FormBorderStyle.None;
                WindowState = FormWindowState.Normal;
                WindowState = FormWindowState.Maximized;
                full = true;
            }
            else
            {
                FormBorderStyle = FormBorderStyle.Sizable;
                WindowState = prevState == FormWindowState.Minimized ? FormWindowState.Maximized : prevState;
                full = false;
            }
        }

        void Js(string s)
        {
            try { wv.CoreWebView2?.ExecuteScriptAsync(s); } catch { }
        }
    }
}
