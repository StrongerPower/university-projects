package com.example.we.entity;

public class TempHumidity {
    private String requestId;
    private Reported reported;

    public String getRequestId() {
        return requestId;
    }

    public void setRequestId(String requestId) {
        this.requestId = requestId;
    }

    public Reported getReported() {
        return reported;
    }

    public void setReported(Reported reported) {
        this.reported = reported;
    }

    public static class Reported {
        private double Temperature;
        private double Humidity;

        public double getTemperature() {
            return Temperature;
        }

        public void setTemperature(double temperature) {
            Temperature = temperature;
        }

        public double getHumidity() {
            return Humidity;
        }

        public void setHumidity(double humidity) {
            Humidity = humidity;
        }
    }
}
