package com.example.personalsite;

import android.annotation.SuppressLint;
import android.graphics.Bitmap;
import android.net.Uri;
import android.os.Bundle;
import android.view.KeyEvent;
import android.view.View;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.ProgressBar;
import android.widget.TextView;

import androidx.appcompat.app.AppCompatActivity;

/**
 * F2A (Flask to Android): приложение-обёртка над HTML-сайтом Alexis.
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

    /** Разделы соответствуют реальным маршрутам Alexis (Site.py / new_broker.py). */
    private static final String[][] SECTIONS = {
            {"Главная",   "/"},
            {"Блог",      "/blog"},
            {"Библиотека","/lets"},
            {"Метео",     "/Ums/pressure"},
            {"Солнце",    "/sun"},          // графики солнца (new_broker)
            {"Тесты",     "/tests"},
            {"Почта",     "/mail"},         // GET+POST — формы работают в WebView
            {"Видео",     "/video"},
            {"Фильмы",    "/films"},
            {"Класс",     "/class"},        // кабинет пользователя
            {"Вход",      "/lk"},           // страница входа/регистрации
    };

    private WebView web;
    private ProgressBar progress;
    private TextView errorBox;
    private boolean pageFailed = false;   // была ли на текущем переходе ошибка загрузки

    @SuppressLint("SetJavaScriptEnabled") // нужен для JS сайта (формы, счётчики)
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);

        web = findViewById(R.id.web);
        progress = findViewById(R.id.progress);

        errorBox = findViewById(R.id.error);

        web.getSettings().setJavaScriptEnabled(true);
        web.getSettings().setDomStorageEnabled(true);   // localStorage сайта
        web.getSettings().setLoadWithOverviewMode(true);
        web.getSettings().setUseWideViewPort(true);

        // Куки Flask-сессии сохраняются автоматически (CookieManager),
        // поэтому вход через /lk и /mail работает прямо внутри приложения.

        web.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest req) {
                Uri uri = req.getUrl();
                String scheme = uri.getScheme();
                if (scheme != null && !scheme.equals("http") && !scheme.equals("https")) {
                    // magnet:, mailto:, tg:// и т.п. — открываем системным обработчиком
                    try {
                        startActivity(new android.content.Intent(
                                android.content.Intent.ACTION_VIEW, uri));
                    } catch (Exception ignored) { }
                    return true;
                }
                String url = uri.toString();
                if (url.startsWith(BASE_URL)) return false;      // остаёмся в приложении
                try {                                            // внешнее — в браузер
                    startActivity(new android.content.Intent(
                            android.content.Intent.ACTION_VIEW, uri));
                } catch (Exception ignored) { }
                return true;
            }

            @Override public void onPageStarted(WebView v, String u, Bitmap f) {
                pageFailed = false;
                progress.setVisibility(View.VISIBLE);
            }

            // Ошибки сети (нет интернета, сервер недоступен) — показываем свою плашку
            @Override @Deprecated
            public void onReceivedError(WebView v, int code, String desc, String failingUrl) {
                if (failingUrl != null && failingUrl.startsWith(BASE_URL)) pageFailed = true;
            }

            @Override
            public void onReceivedError(WebView v, WebResourceRequest req, WebResourceError err) {
                if (req.isForMainFrame()) pageFailed = true;
            }

            @Override public void onPageFinished(WebView v, String u) {
                progress.setVisibility(View.GONE);
                errorBox.setVisibility(pageFailed ? View.VISIBLE : View.GONE);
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

    /** Аппаратные кнопки громкости масштабируют страницу сайта. */
    @Override
    public boolean onKeyDown(int keyCode, KeyEvent event) {
        if (keyCode == KeyEvent.KEYCODE_VOLUME_DOWN || keyCode == KeyEvent.KEYCODE_VOLUME_UP) {
            web.zoomBy(keyCode == KeyEvent.KEYCODE_VOLUME_UP ? 1.2f : 1 / 1.2f);
            return true;
        }
        return super.onKeyDown(keyCode, event);
    }

    @Override
    protected void onPause()  { super.onPause();  web.onPause();  }
    @Override
    protected void onResume() { super.onResume(); web.onResume(); }
}
