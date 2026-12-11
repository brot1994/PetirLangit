package id.bram.petirlangit;

import android.app.Activity;
import android.content.pm.ActivityInfo;
import android.graphics.Color;
import android.os.Build;
import android.os.Bundle;
import android.view.View;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.WebChromeClient;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

public class MainActivity extends Activity {
  private WebView wv;

  @Override
  protected void onCreate(Bundle state) {
    super.onCreate(state);
    getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON | WindowManager.LayoutParams.FLAG_FULLSCREEN);
    if (Build.VERSION.SDK_INT >= 28) {
      getWindow().getAttributes().layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES;
    }
    wv = new WebView(this);
    wv.setBackgroundColor(Color.BLACK);
    setContentView(wv);
    WebSettings s = wv.getSettings();
    s.setJavaScriptEnabled(true);
    s.setDomStorageEnabled(true);
    s.setMediaPlaybackRequiresUserGesture(false);
    s.setAllowFileAccess(true);
    wv.setWebChromeClient(new WebChromeClient());
    wv.setWebViewClient(new WebViewClient());
    wv.addJavascriptInterface(new Bridge(), "AndroidApp");
    hideBars();
    wv.loadUrl("file:///android_asset/index.html");
  }

  private void hideBars() {
    getWindow().getDecorView().setSystemUiVisibility(
        View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
        | View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN);
  }

  @Override
  public void onWindowFocusChanged(boolean hasFocus) {
    super.onWindowFocusChanged(hasFocus);
    if (hasFocus) hideBars();
  }

  @Override
  protected void onPause() {
    if (wv != null) wv.evaluateJavascript("window.__appPause && window.__appPause()", null);
    super.onPause();
    if (wv != null) wv.onPause();
  }

  @Override
  protected void onResume() {
    super.onResume();
    if (wv != null) wv.onResume();
    hideBars();
  }

  @Override
  public void onBackPressed() {
    wv.evaluateJavascript("window.__appBack ? window.__appBack() : 'exit'", v -> {
      if (v == null || v.contains("exit")) finish();
    });
  }

  class Bridge {
    @JavascriptInterface
    public void setOrientation(String o) {
      runOnUiThread(() -> setRequestedOrientation("landscape".equals(o)
          ? ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE
          : ActivityInfo.SCREEN_ORIENTATION_SENSOR_PORTRAIT));
    }

    @JavascriptInterface
    public void exit() {
      runOnUiThread(MainActivity.this::finish);
    }
  }
}
