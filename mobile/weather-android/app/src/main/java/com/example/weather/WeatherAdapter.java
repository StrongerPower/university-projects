package com.example.weather;

import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.TextView;
import androidx.annotation.NonNull;
import androidx.recyclerview.widget.RecyclerView;
import java.util.List;

public class WeatherAdapter extends RecyclerView.Adapter<WeatherAdapter.WeatherViewHolder> {
    private List<WeatherData.Cast> forecastList;

    public WeatherAdapter(List<WeatherData.Cast> forecastList) {
        this.forecastList = forecastList;
    }

    @NonNull
    @Override
    public WeatherViewHolder onCreateViewHolder(@NonNull ViewGroup parent, int viewType) {
        View view = LayoutInflater.from(parent.getContext())
                .inflate(R.layout.item_weather, parent, false);
        return new WeatherViewHolder(view);
    }

    @Override
    public void onBindViewHolder(@NonNull WeatherViewHolder holder, int position) {
        WeatherData.Cast forecast = forecastList.get(position);

        holder.textViewDate.setText(forecast.getDate() + " (" + forecast.getWeek() + ")");
        holder.textViewWeather.setText(forecast.getDayweather());
        holder.textViewTemperature.setText(forecast.getDaytemp() + "°C / " + forecast.getNighttemp() + "°C");
        holder.textViewWind.setText("风向: " + forecast.getDaywind() + " 风力: " + forecast.getDaypower());
    }

    @Override
    public int getItemCount() {
        return forecastList != null ? forecastList.size() : 0;
    }

    public static class WeatherViewHolder extends RecyclerView.ViewHolder {
        TextView textViewDate;
        TextView textViewWeather;
        TextView textViewTemperature;
        TextView textViewWind;

        public WeatherViewHolder(@NonNull View itemView) {
            super(itemView);
            textViewDate = itemView.findViewById(R.id.textViewDate);
            textViewWeather = itemView.findViewById(R.id.textViewWeather);
            textViewTemperature = itemView.findViewById(R.id.textViewTemperature);
            textViewWind = itemView.findViewById(R.id.textViewWind);
        }
    }
}
