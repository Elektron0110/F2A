package com.example.personalsite;

import android.os.Bundle;
import android.widget.TextView;
import android.widget.Toast;

import androidx.appcompat.app.AppCompatActivity;
import androidx.swiperefreshlayout.widget.SwipeRefreshLayout;

import org.json.JSONArray;
import org.json.JSONObject;

/**
 * Приложение-клиент платформы Alexis (github.com/Elektron0110/WebPython).
 * Вкладки соответствуют разделам сайта; данные берутся из JSON API,
 * добавленного в проект файлом api_blueprint.py (/api/*).
 */
public class MainActivity extends AppCompatActivity {

    public static final android.os.Handler ui = new android.os.Handler(android.os.Looper.getMainLooper());

    private TextView content;
    private SwipeRefreshLayout refresh;
    private Runnable current;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);

        content = findViewById(R.id.content);
        refresh = findViewById(R.id.refresh);
        final TextView tabNews    = findViewById(R.id.tab_profile);  // Лента (news.json)
        final TextView tabPosts   = findViewById(R.id.tab_posts);    // Блог (blog.helpfile)
        final TextView tabWeather = findViewById(R.id.tab_projects); // Метео (файл data)

        current = this::showNews;
        tabNews.setOnClickListener(v    -> run(this::showNews));
        tabPosts.setOnClickListener(v   -> run(() -> showList("/api/posts", "items", "title", "excerpt")));
        tabWeather.setOnClickListener(v -> run(this::showWeather));
        refresh.setOnRefreshListener(() -> run(current));

        showNews();
    }

    private void run(Runnable r) {
        current = r;
        r.run();
    }

    /** Лента главной страницы: /api/news -> {"items":[{"id","text"}]} */
    private void showNews() {
        content.setText("Загрузка…");
        ApiClient.get("/api/news", new ApiClient.Callback() {
            @Override public void onSuccess(JSONObject j) {
                content.setText(renderItems(j.optJSONArray("items"), "text", null));
                refresh.setRefreshing(false);
            }
            @Override public void onError(String m) { fail(m); }
        });
    }

    /** Метеостанция: /api/weather -> {"devices":[{name,temperature,humidity,pressure}]} */
    private void showWeather() {
        content.setText("Загрузка…");
        ApiClient.get("/api/weather", new ApiClient.Callback() {
            @Override public void onSuccess(JSONObject j) {
                JSONArray arr = j.optJSONArray("devices");
                StringBuilder sb = new StringBuilder();
                if (arr == null || arr.length() == 0) {
                    sb.append("Нет данных метеостанции.");
                } else {
                    for (int i = 0; i < arr.length(); i++) {
                        JSONObject d = arr.optJSONObject(i);
                        if (d == null) continue;
                        sb.append("▸ ").append(d.optString("name")).append("\n");
                        sb.append("  Температура: ").append(d.optString("temperature", "—")).append(" °C\n");
                        sb.append("  Влажность:   ").append(d.optString("humidity", "—")).append(" %\n");
                        double p = d.optDouble("pressure", Double.NaN);
                        sb.append("  Давление:    ")
                          .append(Double.isNaN(p) ? "—" : String.format("%.0f мм рт. ст.", p * 0.750062))
                          .append("\n\n");
                    }
                }
                content.setText(sb);
                refresh.setRefreshing(false);
            }
            @Override public void onError(String m) { fail(m); }
        });
    }

    /** Универсальный список: массив лежит в arrayKey (или в "_array", см. ApiClient). */
    private void showList(String path, final String arrayKey, final String titleKey, final String bodyKey) {
        content.setText("Загрузка…");
        ApiClient.get(path, new ApiClient.Callback() {
            @Override public void onSuccess(JSONObject j) {
                JSONArray arr = arrayKey == null ? j.optJSONArray("_array") : j.optJSONArray(arrayKey);
                content.setText(renderItems(arr, titleKey, bodyKey));
                refresh.setRefreshing(false);
            }
            @Override public void onError(String m) { fail(m); }
        });
    }

    private String renderItems(JSONArray arr, String titleKey, String bodyKey) {
        StringBuilder sb = new StringBuilder();
        for (int i = 0; arr != null && i < arr.length(); i++) {
            JSONObject it = arr.optJSONObject(i);
            if (it == null) continue;
            sb.append("▸ ").append(it.optString(titleKey)).append("\n");
            if (bodyKey != null) sb.append("  ").append(it.optString(bodyKey)).append("\n");
            sb.append("\n");
        }
        return sb.length() == 0 ? "Пусто" : sb.toString();
    }

    private void fail(String m) {
        refresh.setRefreshing(false);
        content.setText("Не удалось загрузить данные с сервера.\nПроверьте, что сайт Alexis запущен и в ApiClient.BASE_URL указан верный адрес.\n\n" + m);
        Toast.makeText(this, "Ошибка сети: " + m, Toast.LENGTH_SHORT).show();
    }
}
