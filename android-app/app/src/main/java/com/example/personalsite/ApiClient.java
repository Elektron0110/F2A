package com.example.personalsite;

import org.json.JSONArray;
import org.json.JSONObject;
import java.io.BufferedReader;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.net.HttpURLConnection;
import java.net.URL;

/** Простой HTTP-клиент для Flask API (без сторонних библиотек). */
public class ApiClient {

    // Для Alexis укажите адрес вашего сервера (в README — https://s762672.cloudpub.ru).
    // Эмулятор Android: http://10.0.2.2:5000; реальный сервер — https://...
    public static final String BASE_URL = "http://10.0.2.2:5000";

    public interface Callback {
        void onSuccess(JSONObject result);
        void onError(String message);
    }

    public static void get(final String path, final Callback cb) {
        new Thread(new Runnable() {
            @Override public void run() {
                try {
                    HttpURLConnection c = (HttpURLConnection) new URL(BASE_URL + path).openConnection();
                    c.setRequestProperty("Accept", "application/json");
                    c.setConnectTimeout(8000);
                    c.setReadTimeout(8000);
                    InputStream in = c.getResponseCode() < 400 ? c.getInputStream() : c.getErrorStream();
                    BufferedReader r = new BufferedReader(new InputStreamReader(in, "UTF-8"));
                    StringBuilder sb = new StringBuilder();
                    String line;
                    while ((line = r.readLine()) != null) sb.append(line);
                    r.close();
                    final String body = sb.toString().trim();
                    // эндпоинт может возвращать JSON-объект или массив — приводим к объекту
                    final JSONObject json = body.startsWith("[")
                            ? new JSONObject().put("_array", new JSONArray(body))
                            : new JSONObject(body);
                    post(cb, json, null);
                } catch (final Exception e) {
                    post(cb, null, e.getMessage());
                }
            }
        }).start();
    }

    private static void post(final Callback cb, final JSONObject ok, final String err) {
        MainActivity.ui.post(new Runnable() {
            @Override public void run() {
                if (ok != null) cb.onSuccess(ok); else cb.onError(err == null ? "Ошибка сети" : err);
            }
        });
    }
}
