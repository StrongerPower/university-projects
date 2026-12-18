package com.example.weather;

import android.os.Bundle;
import android.view.View;
import android.widget.Button;
import android.widget.EditText;
import android.widget.Toast;

import androidx.activity.EdgeToEdge;
import androidx.appcompat.app.AppCompatActivity;
import androidx.core.graphics.Insets;
import androidx.core.view.ViewCompat;
import androidx.core.view.WindowInsetsCompat;
import androidx.recyclerview.widget.LinearLayoutManager;
import androidx.recyclerview.widget.RecyclerView;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public class MainActivity extends AppCompatActivity {
    private EditText editTextCity;
    private Button buttonSearch;
    private RecyclerView recyclerViewWeather;
    private WeatherAdapter weatherAdapter;
    private List<WeatherData.Cast> forecastList = new ArrayList<>();

    // 高德地图API Key (需要替换成你自己的Key)
    private static final String API_KEY = "";
    private static final String WEATHER_URL = "https://restapi.amap.com/v3/weather/weatherInfo";

    private ExecutorService executorService = Executors.newFixedThreadPool(3);

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        EdgeToEdge.enable(this);
        setContentView(R.layout.activity_main);
        ViewCompat.setOnApplyWindowInsetsListener(findViewById(R.id.main), (v, insets) -> {
            Insets systemBars = insets.getInsets(WindowInsetsCompat.Type.systemBars());
            v.setPadding(systemBars.left, systemBars.top, systemBars.right, systemBars.bottom);
            return insets;
        });

        initViews();
        setupClickListener();
    }

    private void initViews() {
        editTextCity = findViewById(R.id.editTextCity);
        buttonSearch = findViewById(R.id.buttonSearch);
        recyclerViewWeather = findViewById(R.id.recyclerViewWeather);

        weatherAdapter = new WeatherAdapter(forecastList);
        recyclerViewWeather.setLayoutManager(new LinearLayoutManager(this));
        recyclerViewWeather.setAdapter(weatherAdapter);
    }

    private void setupClickListener() {
        buttonSearch.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                String cityName = editTextCity.getText().toString().trim();
                if (!cityName.isEmpty()) {
                    fetchWeatherData(cityName);
                } else {
                    Toast.makeText(MainActivity.this, "请输入城市名称", Toast.LENGTH_SHORT).show();
                }
            }
        });
    }

    private void fetchWeatherData(String cityName) {
        // 构造请求URL
        String url = WEATHER_URL + "?key=" + API_KEY + "&city=" + cityName + "&extensions=all";

        executorService.execute(new Runnable() {
            @Override
            public void run() {
                try {
                    java.net.URL urlObj = new java.net.URL(url);
                    java.net.HttpURLConnection connection = (java.net.HttpURLConnection) urlObj.openConnection();
                    connection.setRequestMethod("GET");
                    connection.connect();

                    int responseCode = connection.getResponseCode();
                    if (responseCode == 200) {
                        java.util.Scanner scanner = new java.util.Scanner(connection.getInputStream());
                        StringBuilder response = new StringBuilder();
                        while (scanner.hasNext()) {
                            response.append(scanner.nextLine());
                        }
                        scanner.close();

                        parseWeatherDataWithJackson(response.toString());
                    } else {
                        runOnUiThread(new Runnable() {
                            @Override
                            public void run() {
                                Toast.makeText(MainActivity.this, "请求失败，错误码：" + responseCode, Toast.LENGTH_SHORT).show();
                            }
                        });
                    }
                } catch (Exception e) {
                    e.printStackTrace();
                    runOnUiThread(new Runnable() {
                        @Override
                        public void run() {
                            Toast.makeText(MainActivity.this, "网络请求失败: " + e.getMessage(), Toast.LENGTH_SHORT).show();
                        }
                    });
                }
            }
        });
    }

    private void parseWeatherDataWithJackson(String jsonData) {
        try {
            ObjectMapper objectMapper = new ObjectMapper();
            JsonNode rootNode = objectMapper.readTree(jsonData);
            String status = rootNode.get("status").asText();

            if ("1".equals(status)) {
                // 解析成功
                JsonNode forecastsNode = rootNode.get("forecasts").get(0).get("casts");

                // 清空旧数据
                forecastList.clear();

                // 解析天气预报数据
                for (JsonNode castNode : forecastsNode) {
                    WeatherData.Cast cast = new WeatherData.Cast();
                    cast.setDate(castNode.get("date").asText());
                    cast.setWeek(castNode.get("week").asText());
                    cast.setDayweather(castNode.get("dayweather").asText());
                    cast.setNightweather(castNode.get("nightweather").asText());
                    cast.setDaytemp(castNode.get("daytemp").asText());
                    cast.setNighttemp(castNode.get("nighttemp").asText());
                    cast.setDaywind(castNode.get("daywind").asText());
                    cast.setNightwind(castNode.get("nightwind").asText());
                    cast.setDaypower(castNode.get("daypower").asText());
                    cast.setNightpower(castNode.get("nightpower").asText());

                    forecastList.add(cast);
                }

                runOnUiThread(new Runnable() {
                    @Override
                    public void run() {
                        weatherAdapter.notifyDataSetChanged();
                        Toast.makeText(MainActivity.this, "天气数据获取成功", Toast.LENGTH_SHORT).show();
                    }
                });
            } else {
                String info = rootNode.get("info").asText();
                runOnUiThread(new Runnable() {
                    @Override
                    public void run() {
                        Toast.makeText(MainActivity.this, "数据解析失败：" + info, Toast.LENGTH_SHORT).show();
                    }
                });
            }
        } catch (Exception e) {
            e.printStackTrace();
            runOnUiThread(new Runnable() {
                @Override
                public void run() {
                    Toast.makeText(MainActivity.this, "JSON解析失败: " + e.getMessage(), Toast.LENGTH_SHORT).show();
                }
            });
        }
    }
}
