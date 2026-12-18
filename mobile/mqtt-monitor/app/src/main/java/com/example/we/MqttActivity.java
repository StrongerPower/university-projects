package com.example.we;

import android.graphics.Color;
import android.os.Bundle;
import android.util.Log;
import android.widget.Button;
import android.widget.TextView;
import android.widget.Toast;

import androidx.activity.EdgeToEdge;
import androidx.appcompat.app.AppCompatActivity;
import androidx.core.graphics.Insets;
import androidx.core.view.ViewCompat;
import androidx.core.view.WindowInsetsCompat;

import com.example.we.entity.TempHumidity;
import com.github.mikephil.charting.charts.LineChart;
import com.github.mikephil.charting.components.Description;
import com.github.mikephil.charting.components.XAxis;
import com.github.mikephil.charting.components.YAxis;
import com.github.mikephil.charting.data.Entry;
import com.github.mikephil.charting.data.LineData;
import com.github.mikephil.charting.data.LineDataSet;
import com.github.mikephil.charting.interfaces.datasets.ILineDataSet;
import com.google.gson.Gson;

import org.eclipse.paho.client.mqttv3.IMqttDeliveryToken;
import org.eclipse.paho.client.mqttv3.MqttCallback;
import org.eclipse.paho.client.mqttv3.MqttClient;
import org.eclipse.paho.client.mqttv3.MqttConnectOptions;
import org.eclipse.paho.client.mqttv3.MqttException;
import org.eclipse.paho.client.mqttv3.MqttMessage;
import org.eclipse.paho.client.mqttv3.persist.MemoryPersistence;

import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.Random;
import java.util.concurrent.Executors;
import java.util.concurrent.ScheduledExecutorService;
import java.util.concurrent.TimeUnit;

public class MqttActivity extends AppCompatActivity {

    private static final String TAG = "MQTT_APP";

    private MqttClient mqttClient;

    private final String broker = "tcp://10.0.2.2:1883";
    private final String username = "";
    private final String password = "";
    private final String clientId = "demo-android";
    private final String topic = "demo/sensor";

    private TextView tvStatus, tvTemperature, tvHumidity;
    private Button btnConnect, btnDisconnect, btnStartSend, btnStopSend;

    private LineChart chart;
    private LineDataSet tempDataSet, humiDataSet;
    private final List<Entry> tempEntries = new ArrayList<>();
    private final List<Entry> humiEntries = new ArrayList<>();

    private ScheduledExecutorService scheduler;
    private boolean isSending = false;
    private final Random random = new Random();

    // 添加锁对象用于同步
    private final Object chartLock = new Object();

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        EdgeToEdge.enable(this);
        setContentView(R.layout.activity_mqtt);

        ViewCompat.setOnApplyWindowInsetsListener(findViewById(R.id.main),
                (v, insets) -> {
                    Insets systemBars = insets.getInsets(WindowInsetsCompat.Type.systemBars());
                    v.setPadding(systemBars.left, systemBars.top,
                            systemBars.right, systemBars.bottom);
                    return insets;
                });

        initViews();
        setupChart();
        setupMqttClient();
    }

    private void initViews() {
        tvStatus = findViewById(R.id.tvStatus);
        tvTemperature = findViewById(R.id.tvTemperature);
        tvHumidity = findViewById(R.id.tvHumidity);

        btnConnect = findViewById(R.id.btnConnect);
        btnDisconnect = findViewById(R.id.btnDisconnect);
        btnStartSend = findViewById(R.id.btnStartSend);
        btnStopSend = findViewById(R.id.btnStopSend);

        chart = findViewById(R.id.chart);

        btnConnect.setOnClickListener(v -> connectMqtt());
        btnDisconnect.setOnClickListener(v -> disconnectMqtt());
        btnStartSend.setOnClickListener(v -> startSendingData());
        btnStopSend.setOnClickListener(v -> stopSendingData());

        btnStartSend.setEnabled(false);
        btnStopSend.setEnabled(false);
    }

    private void setupChart() {
        Log.d(TAG, "Setting up chart");

        // 初始化数据集
        tempDataSet = new LineDataSet(new ArrayList<>(), "Temperature (°C)");
        tempDataSet.setColor(Color.RED);
        tempDataSet.setCircleColor(Color.RED);
        tempDataSet.setLineWidth(2f);
        tempDataSet.setCircleRadius(3f);
        tempDataSet.setDrawCircles(true);
        tempDataSet.setAxisDependency(YAxis.AxisDependency.LEFT);

        // 关键修复：完全禁用值绘制
        tempDataSet.setDrawValues(false);
        tempDataSet.setValueTextSize(0f);

        humiDataSet = new LineDataSet(new ArrayList<>(), "Humidity (%)");
        humiDataSet.setColor(Color.BLUE);
        humiDataSet.setCircleColor(Color.BLUE);
        humiDataSet.setLineWidth(2f);
        humiDataSet.setCircleRadius(3f);
        humiDataSet.setDrawCircles(true);
        humiDataSet.setAxisDependency(YAxis.AxisDependency.LEFT);

        // 关键修复：完全禁用值绘制
        humiDataSet.setDrawValues(false);
        humiDataSet.setValueTextSize(0f);

        Description description = new Description();
        description.setText("Temperature & Humidity");
        chart.setDescription(description);

        XAxis xAxis = chart.getXAxis();
        xAxis.setPosition(XAxis.XAxisPosition.BOTTOM);
        xAxis.setDrawGridLines(false);

        chart.getAxisRight().setEnabled(false);
        chart.getAxisLeft().setGranularityEnabled(true);
        chart.getLegend().setEnabled(true);

        // 关键修复：禁用触摸和其他可能导致重绘问题的功能
        chart.setTouchEnabled(true);
        chart.setDragEnabled(true);
        chart.setScaleEnabled(false);
        chart.setPinchZoom(false);

        Log.d(TAG, "Chart setup completed");
    }

    private void setupMqttClient() {
        try {
            mqttClient = new MqttClient(broker, clientId, new MemoryPersistence());
        } catch (MqttException e) {
            throw new RuntimeException(e);
        }

        mqttClient.setCallback(new MqttCallback() {
            @Override
            public void connectionLost(Throwable cause) {
                runOnUiThread(() -> {
                    tvStatus.setText("连接断开");
                    btnStartSend.setEnabled(false);
                    btnStopSend.setEnabled(false);
                });
            }

            @Override
            public void messageArrived(String topic, MqttMessage message) {
                TempHumidity data = new Gson()
                        .fromJson(new String(message.getPayload()), TempHumidity.class);

                float temp = (float) data.getReported().getTemperature();
                float humi = (float) (data.getReported().getHumidity() * 0.9f);

                runOnUiThread(() -> updateChart(temp, humi));
            }

            @Override
            public void deliveryComplete(IMqttDeliveryToken token) {}
        });
    }

    private void updateChart(float temp, float humi) {
        Log.d(TAG, String.format("Updating chart with temp: %.2f, humidity: %.2f", temp, humi));

        // 使用同步块保护整个更新过程
        synchronized (chartLock) {
            try {
                // 更新UI文本
                tvStatus.setText("已连接");
                tvTemperature.setText(String.format("Temperature: %.2f °C", temp));
                tvHumidity.setText(String.format("Humidity: %.2f %%", humi));

                // 添加新数据点
                tempEntries.add(new Entry(tempEntries.size(), temp));
                humiEntries.add(new Entry(humiEntries.size(), humi));

                Log.d(TAG, String.format("Data entries - Temperature: %d, Humidity: %d",
                        tempEntries.size(), humiEntries.size()));

                // 限制数据点数量
                if (tempEntries.size() > 50) {
                    tempEntries.remove(0);
                    humiEntries.remove(0);
                    // 重新索引
                    for (int i = 0; i < tempEntries.size(); i++) {
                        tempEntries.get(i).setX(i);
                        humiEntries.get(i).setX(i);
                    }
                }

                // 检查是否有足够的数据点
                if (tempEntries.size() < 2) {
                    Log.d(TAG, "Not enough data points to display chart");
                    return;
                }

                // 创建新的数据集副本（关键修复）
                LineDataSet newTempDataSet = new LineDataSet(new ArrayList<>(tempEntries), "Temperature (°C)");
                newTempDataSet.setColor(Color.RED);
                newTempDataSet.setCircleColor(Color.RED);
                newTempDataSet.setLineWidth(2f);
                newTempDataSet.setCircleRadius(3f);
                newTempDataSet.setDrawCircles(true);
                newTempDataSet.setDrawValues(false);
                newTempDataSet.setValueTextSize(0f);
                newTempDataSet.setAxisDependency(YAxis.AxisDependency.LEFT);

                LineDataSet newHumiDataSet = new LineDataSet(new ArrayList<>(humiEntries), "Humidity (%)");
                newHumiDataSet.setColor(Color.BLUE);
                newHumiDataSet.setCircleColor(Color.BLUE);
                newHumiDataSet.setLineWidth(2f);
                newHumiDataSet.setCircleRadius(3f);
                newHumiDataSet.setDrawCircles(true);
                newHumiDataSet.setDrawValues(false);
                newHumiDataSet.setValueTextSize(0f);
                newHumiDataSet.setAxisDependency(YAxis.AxisDependency.LEFT);

                // 创建新的数据集合
                List<ILineDataSet> dataSets = new ArrayList<>();
                dataSets.add(newTempDataSet);
                dataSets.add(newHumiDataSet);

                // 创建新的 LineData
                LineData lineData = new LineData(dataSets);
                lineData.setDrawValues(false);

                // 更新图表数据
                chart.setData(lineData);
                chart.notifyDataSetChanged();
                chart.invalidate();

                Log.d(TAG, "Chart updated successfully");

            } catch (Exception e) {
                Log.e(TAG, "Chart update error", e);
            }
        }
    }

    private void startSendingData() {
        if (isSending || mqttClient == null || !mqttClient.isConnected()) return;

        isSending = true;
        btnStartSend.setEnabled(false);
        btnStopSend.setEnabled(true);

        scheduler = Executors.newSingleThreadScheduledExecutor();
        scheduler.scheduleWithFixedDelay(() -> {
            try {
                double temp = 20 + random.nextDouble() * 10;
                double humi = 40 + random.nextDouble() * 40;

                TempHumidity th = new TempHumidity();
                th.setRequestId(String.valueOf(System.currentTimeMillis()));
                TempHumidity.Reported r = new TempHumidity.Reported();
                r.setTemperature(temp);
                r.setHumidity(humi);
                th.setReported(r);

                mqttClient.publish(topic,
                        new MqttMessage(new Gson().toJson(th)
                                .getBytes(StandardCharsets.UTF_8)));
            } catch (Exception e) {
                Log.e(TAG, "Publish error", e);
            }
        }, 0, 2, TimeUnit.SECONDS);
    }

    private void stopSendingData() {
        if (scheduler != null) {
            scheduler.shutdown();
            try {
                if (!scheduler.awaitTermination(1, TimeUnit.SECONDS)) {
                    scheduler.shutdownNow();
                }
            } catch (InterruptedException e) {
                scheduler.shutdownNow();
            }
        }
        isSending = false;
        btnStartSend.setEnabled(true);
        btnStopSend.setEnabled(false);
    }

    private void connectMqtt() {
        try {
            MqttConnectOptions options = new MqttConnectOptions();
            if (!username.isEmpty()) options.setUserName(username);
            if (!password.isEmpty()) options.setPassword(password.toCharArray());
            mqttClient.connect(options);
            mqttClient.subscribe(topic, 1);
            tvStatus.setText("已连接");
            btnStartSend.setEnabled(true);
        } catch (MqttException e) {
            Toast.makeText(this, "MQTT 连接失败", Toast.LENGTH_SHORT).show();
        }
    }

    private void disconnectMqtt() {
        try {
            stopSendingData();
            if (mqttClient != null && mqttClient.isConnected()) {
                mqttClient.disconnect();
            }
            tvStatus.setText("已断开");
        } catch (MqttException e) {
            Log.e(TAG, "Disconnect error", e);
        }
    }

    @Override
    protected void onDestroy() {
        super.onDestroy();
        disconnectMqtt();
    }
}
