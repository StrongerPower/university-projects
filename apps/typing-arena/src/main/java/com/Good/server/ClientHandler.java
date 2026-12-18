package com.Good.server;

import java.io.*;
import java.net.Socket;
import com.google.gson.Gson;
import com.google.gson.JsonObject;

public class ClientHandler implements Runnable {
    private Socket clientSocket;
    private BufferedReader reader;
    private PrintWriter writer;
    private GameServer server;
    private String username;
    private Gson gson = new Gson();

    public ClientHandler(Socket socket, GameServer server) {
        this.clientSocket = socket;
        this.server = server;
        try {
            reader = new BufferedReader(new InputStreamReader(socket.getInputStream()));
            writer = new PrintWriter(socket.getOutputStream(), true);
        } catch (IOException e) {
            e.printStackTrace();
        }
    }

    @Override
    public void run() {
        try {
            String inputLine;
            while ((inputLine = reader.readLine()) != null) {
                JsonObject message = gson.fromJson(inputLine, JsonObject.class);
                String type = message.get("type").getAsString();

                switch (type) {
                    case "join":
                        username = message.get("username").getAsString();
                        server.addClient(username, this);
                        System.out.println("玩家加入: " + username);
                        break;
                    case "wordTyped":
                        String word = message.get("word").getAsString();
                        server.handleWordTyped(username, word);
                        break;
                }
            }
        } catch (IOException e) {
            System.out.println("客户端断开连接: " + username);
        } finally {
            try {
                if (username != null) {
                    server.removeClient(username);
                }
                clientSocket.close();
            } catch (IOException e) {
                e.printStackTrace();
            }
        }
    }

    public void sendMessage(String message) {
        writer.println(message);
    }
}
