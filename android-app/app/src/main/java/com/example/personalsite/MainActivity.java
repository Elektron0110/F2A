package com.example.personalsite;

import android.annotation.SuppressLint;
import android.graphics.Bitmap;
import android.os.Bundle;
import android.view.View;
import android.webkit.WebResourceRequest;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.ProgressBar;
import android.widget.TextView;

import androidx.appcompat.app.AppCompatActivity;

/**
 * Приложение-обёртка над сайтом Alexis (github.com/Elektron0110/WebPython).
 *
 * Сайт отдаёт только HTML — поэтому нативных списков через JSON API нет.
 * WebView показывает страницы сайта, в т.ч. мобильные шаблоны проекта
 * (Mlogin.html, MLK.html, Mwriter.html), а верхняя панель даёт быстрый
 * переход по разделам. Внутренние ссылки открываются в приложении,
 * внешние — в браузере устройства.
 */
public class MainActivity extends AppCompatActivity {

    // Alexis на cloudpub: https://s762672.cloudpub.ru
    // Локальная разработка: http://10.0.2.2:5000  (эмулятор Android)
    public static final String BASE_URL = "https://s762672.cloudpub.ru";

    /** Разделы соответствуют маршрутам App.py / Site.py (ответ всегда HTML). */
    private static final String[][] SECTIONS = {
            {"Главная",   "/"},
            {"Блог",      "/blog"},
            {"Библиотека","/lets"},
            {"Метео",     "/Ums/pressure"},
            {"LK",        "/lk"},
            {"Тесты",     "/tests"},
            {"Почта",     "/mail"},
            {"Вход",      "/login"},
    };

    private WebView web;
    private ProgressBar progress;

    @SuppressLint("SetJavaScriptEnabled") // нужен для JS сайта (формы, счётчики)
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);

        web = findViewById(R.id.web);
        progress = findViewById(R.id.progress);

        web.getSettings().setJavaScriptEnabled(true);
        web.getSettings().setDomStorageEnabled(true);   // localStorage сайта
        web.getSettings().setLoadWithOverviewMode(true);
        web.getSettings().setUseWideViewPort(true);

        // Куки Flask-сессии сохраняются автоматически (CookieManager),
        // поэтому вход через /login работает прямо внутри приложения.

        web.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest req) {
                String url = req.getUrl().toString();
                if (url.startsWith(BASE_URL)) return false;      // остаёмся в приложении
                try {                                            // внешнее — в браузер
                    startActivity(new android.content.Intent(
                            android.content.Intent.ACTION_VIEW, req.getUrl()));
                } catch (Exception ignored) { }
                return true;
            }

            @Override public void onPageStarted(WebView v, String u, Bitmap f) {
                progress.setVisibility(View.VISIBLE);
            }

            @Override public void onPageFinished(WebView v, String u) {
                progress.setVisibility(View.GONE);
            }
        });

        buildTabs();
        open(SECTIONS[0][1]); // главная
    }

    private void buildTabs() {
        android.widget.LinearLayout bar = findViewById(R.id.tabbar);
        for (String[] section : SECTIONS) {
            TextView t = new TextView(this);
            t.setText(section[0]);
            t.setTextColor(0xFFFFFFFF);
            t.setBackgroundColor(0xFF37474F);
            t.setPadding(28, 24, 28, 24);
            final String path = section[1];
            t.setOnClickListener(v -> open(path));
            bar.addView(t);
        }
    }

    private void open(String path) {
        web.loadUrl(BASE_URL + path);
    }

    /** Кнопка «Назад» — шаг по истории сайта, а не выход из приложения. */
    @Override
    public void onBackPressed() {
        if (web.canGoBack()) web.goBack(); else super.onBackPressed();
    }

    @Override
    protected void onPause()  { super.onPause();  web.onPause();  }
    @Override
    protected void onResume() { super.onResume(); web.onResume(); }
}
