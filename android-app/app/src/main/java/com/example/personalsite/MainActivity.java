package com.example.personalsite;

import android.os.Bundle;
import android.view.View;
import android.widget.TextView;
import android.widget.Toast;

import androidx.appcompat.app.AppCompatActivity;
import androidx.swiperefreshlayout.widget.SwipeRefreshLayout;

import org.json.JSONArray;
import org.json.JSONObject;

/**
 * Приложение-копия личного Flask-сайта: вкладки соответствуют разделам сайта,
 * данные берутся из JSON API (/api/profile, /api/posts, /api/projects).
 */
public class MainActivity extends AppCompatActivity {

    public static final android.os.Handler ui = new android.os.Handler(android.os.Looper.getMainLooper());

    private TextView content;
    private SwipeRefreshLayout refresh;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);

        content = findViewById(R.id.content);
        refresh = findViewById(R.id.refresh);
        final TextView tabProfile = findViewById(R.id.tab_profile);
        final TextView tabPosts   = findViewById(R.id.tab_posts);
        final TextView tabProjects= findViewById(R.id.tab_projects);

        tabProfile.setOnClickListener(v -> showProfile());
        tabPosts.setOnClickListener(v -> showList("/api/posts", "items", "title", "excerpt"));
        tabProjects.setOnClickListener(v -> showList("/api/projects", null, "title", "description"));
        refresh.setOnRefreshListener(this::showProfile);

        showProfile();
    }

    private void showProfile() {
        ApiClient.get("/api/profile", new ApiClient.Callback() {
            @Override public void onSuccess(JSONObject j) {
                StringBuilder sb = new StringBuilder();
                sb.append(j.optString("name")).append("\n\n");
                sb.append(j.optString("bio")).append("\n\n");
                JSONObject contacts = j.optJSONObject("contacts");
                if (contacts != null) {
                    JSONArray keys = contacts.names();
                    for (int i = 0; keys != null && i < keys.length(); i++) {
                        String k = keys.optString(i);
                        sb.append(k).append(": ").append(contacts.optString(k)).append("\n");
                    }
                }
                content.setText(sb);
                refresh.setRefreshing(false);
            }
            @Override public void onError(String m) { fail(m); }
        });
    }

    private void showList(String path, final String arrayKey, final String titleKey, final String bodyKey) {
        content.setText("Загрузка…");
        ApiClient.get(path, new ApiClient.Callback() {
            @Override public void onSuccess(JSONObject j) {
                JSONArray arr = arrayKey == null ? j.optJSONArray("_array") : j.optJSONArray(arrayKey);
                if (arr == null) arr = new JSONArray(); // эндпоинт может возвращать массив напрямую
                StringBuilder sb = new StringBuilder();
                for (int i = 0; i < arr.length(); i++) {
                    JSONObject it = arr.optJSONObject(i);
                    if (it == null) continue;
                    sb.append("▸ ").append(it.optString(titleKey)).append("\n");
                    sb.append("  ").append(it.optString(bodyKey)).append("\n\n");
                }
                content.setText(sb.length() == 0 ? "Пусто" : sb);
                refresh.setRefreshing(false);
            }
            @Override public void onError(String m) { fail(m); }
        });
    }

    private void fail(String m) {
        refresh.setRefreshing(false);
        content.setText("Не удалось загрузить данные с сервера.\nПроверьте, что Flask-сайт запущен.\n\n" + m);
        Toast.makeText(this, "Ошибка сети: " + m, Toast.LENGTH_SHORT).show();
    }
}
