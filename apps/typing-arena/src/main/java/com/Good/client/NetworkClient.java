package com.Good.client;

import java.io.*;
import java.net.*;

import com.Good.server.GameServer;
import com.google.gson.Gson;
import com.google.gson.JsonObject;
import com.google.gson.reflect.TypeToken;
import java.util.List;
import java.util.Map;

public class NetworkClient {
    private Socket socket;
    private BufferedReader reader;
    private PrintWriter writer;
    private Gson gson = new Gson();
    private NetworkEventListener listener;

    public interface NetworkEventListener {
        void onPlayerListUpdate(List<String> players);
        void onWordsUpdate(List<String> words);
        void onWordTyped(String username, String word);
        void onScoreUpdate(Map<String, GameServer.PlayerData> scores);
    }

    public NetworkClient(String serverAddress, int port, NetworkEventListener listener) {
        this.listener = listener;
        try {
            socket = new Socket(serverAddress, port);
            reader = new BufferedReader(new InputStreamReader(socket.getInputStream()));
            writer = new PrintWriter(socket.getOutputStream(), true);

            // 启动接收消息的线程
            new Thread(this::receiveMessages).start();
        } catch (IOException e) {
            e.printStackTrace();
        }
    }

    public void joinGame(String username) {
        JsonObject message = new JsonObject();
        message.addProperty("type", "join");
        message.addProperty("username", username);
        writer.println(gson.toJson(message));
    }

    public void sendWordTyped(String word) {
        JsonObject message = new JsonObject();
        message.addProperty("type", "wordTyped");
        message.addProperty("word", word);
        writer.println(gson.toJson(message));
    }

    private void receiveMessages() {
        try {
            String inputLine;
            while ((inputLine = reader.readLine()) != null) {
                JsonObject message = gson.fromJson(inputLine, JsonObject.class);
                String type = message.get("type").getAsString();

                switch (type) {
                    case "playerList":
                        List<String> players = gson.fromJson(
                                message.get("data").getAsString(),
                                new TypeToken<List<String>>(){}.getType()
                        );
                        listener.onPlayerListUpdate(players);
                        break;
                    case "words":
                        List<String> words = gson.fromJson(
                                message.get("data").getAsString(),
                                new TypeToken<List<String>>(){}.getType()
                        );
                        listener.onWordsUpdate(words);
                        break;
                    case "wordTyped":
                        String username = message.get("username").getAsString();
                        String word = message.get("word").getAsString();
                        listener.onWordTyped(username, word);
                        break;
                    case "scoreUpdate":
                        Map<String, GameServer.PlayerData> scores = gson.fromJson(
                                message.get("data").getAsString(),
                                new TypeToken<Map<String, GameServer.PlayerData>>(){}.getType()
                        );
                        listener.onScoreUpdate(scores);
                        break;
                }
            }
        } catch (IOException e) {
            System.out.println("与服务器连接断开");
        }
    }

    public void disconnect() {
        try {
            if (socket != null) socket.close();
        } catch (IOException e) {
            e.printStackTrace();
        }
    }
}
