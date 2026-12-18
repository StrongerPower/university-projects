package com.Good.server;

import java.io.*;
import java.net.*;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import javax.swing.Timer;
import com.google.gson.Gson;
import com.google.gson.JsonObject;

public class GameServer {
    private static final int PORT = 8888;
    private ServerSocket serverSocket;
    private Map<String, ClientHandler> clients = new ConcurrentHashMap<>();
    private Map<String, PlayerData> playerScores = new ConcurrentHashMap<>();
    private List<String> currentWords = new ArrayList<>();
    private Gson gson = new Gson();
    private boolean gameStarted = false;

    // 新增：单词生成定时器
    private Timer wordGenerationTimer;
    private Random random = new Random();
    private String[] wordPool = {"hello", "world", "java", "game", "typing", "speed", "quick", "brown", "fox", "jumps",
            "computer", "keyboard", "mouse", "screen", "window", "system", "program", "code", "debug",
            "apple", "banana", "orange", "grape", "mango", "cherry", "peach", "lemon", "strawberry"};

    public static void main(String[] args) {
        new GameServer().start();
    }

    public void start() {
        try {
            serverSocket = new ServerSocket(PORT);
            System.out.println("游戏服务器启动，端口: " + PORT);

            // 启动单词生成定时器
            startWordGenerationTimer();

            while (true) {
                Socket clientSocket = serverSocket.accept();
                System.out.println("新客户端连接: " + clientSocket.getInetAddress());

                ClientHandler clientHandler = new ClientHandler(clientSocket, this);
                new Thread(clientHandler).start();
            }
        } catch (IOException e) {
            e.printStackTrace();
        }
    }

    // 新增：启动单词生成定时器
    private void startWordGenerationTimer() {
        // 每1秒生成一个新单词（与单机模式保持一致）
        wordGenerationTimer = new Timer(1000, e -> {
            if (clients.size() > 0) { // 只有当有玩家连接时才生成单词
                generateSingleWord();
            }
        });
        wordGenerationTimer.start();
        System.out.println("单词生成定时器已启动");
    }

    // 修改：每次只生成一个单词
    private synchronized void generateSingleWord() {
        // 限制同时存在的单词数量，避免屏幕过于拥挤
        if (currentWords.size() >= 15) {
            return;
        }

        String newWord;
        int attempts = 0;
        do {
            newWord = wordPool[random.nextInt(wordPool.length)];
            attempts++;
            // 避免重复单词，但如果尝试次数过多就允许重复
        } while (currentWords.contains(newWord) && attempts < 10);

        currentWords.add(newWord);
        System.out.println("生成新单词: " + newWord + " (当前单词总数: " + currentWords.size() + ")");

        // 立即广播新的单词列表给所有客户端
        broadcastWords();
    }

    public synchronized void addClient(String username, ClientHandler handler) {
        clients.put(username, handler);
        playerScores.put(username, new PlayerData(username, 0, 0));
        System.out.println("玩家 " + username + " 加入游戏，当前玩家数: " + clients.size());

        broadcastPlayerList();
        // 发送当前的单词状态给新加入的玩家
        broadcastWords();
        // 发送当前分数状态
        broadcastScoreUpdate();
    }

    public synchronized void removeClient(String username) {
        clients.remove(username);
        playerScores.remove(username);
        System.out.println("玩家 " + username + " 离开游戏，当前玩家数: " + clients.size());

        // 如果没有玩家了，清空单词列表
        if (clients.isEmpty()) {
            currentWords.clear();
            System.out.println("所有玩家已离开，清空单词列表");
        }

        broadcastPlayerList();
    }

    public synchronized void handleWordTyped(String username, String word) {
        if (currentWords.contains(word)) {
            currentWords.remove(word);
            PlayerData player = playerScores.get(username);
            if (player != null) {
                player.score += word.length() * 10;
                player.wordsTyped++;
                System.out.println("玩家 " + username + " 打中单词: " + word + " (得分: " + (word.length() * 10) + ")");
            }

            // 广播单词被打中和分数更新
            broadcastWordTyped(username, word);
            broadcastScoreUpdate();
            broadcastWords(); // 更新单词列表
        }
    }

    private void broadcastPlayerList() {
        JsonObject message = new JsonObject();
        message.addProperty("type", "playerList");
        message.addProperty("data", gson.toJson(new ArrayList<>(playerScores.keySet())));
        broadcast(gson.toJson(message));
    }

    private void broadcastWords() {
        JsonObject message = new JsonObject();
        message.addProperty("type", "words");
        message.addProperty("data", gson.toJson(new ArrayList<>(currentWords)));
        broadcast(gson.toJson(message));
    }

    private void broadcastWordTyped(String username, String word) {
        JsonObject message = new JsonObject();
        message.addProperty("type", "wordTyped");
        message.addProperty("username", username);
        message.addProperty("word", word);
        broadcast(gson.toJson(message));
    }

    private void broadcastScoreUpdate() {
        JsonObject message = new JsonObject();
        message.addProperty("type", "scoreUpdate");
        message.addProperty("data", gson.toJson(playerScores));
        broadcast(gson.toJson(message));
    }

    private void broadcast(String message) {
        // 使用迭代器避免并发修改异常
        Iterator<ClientHandler> iterator = clients.values().iterator();
        while (iterator.hasNext()) {
            try {
                ClientHandler client = iterator.next();
                client.sendMessage(message);
            } catch (Exception e) {
                System.err.println("发送消息给客户端时出错: " + e.getMessage());
                iterator.remove(); // 移除有问题的客户端
            }
        }
    }

    // 新增：停止服务器
    public void stop() {
        if (wordGenerationTimer != null) {
            wordGenerationTimer.stop();
        }
        try {
            if (serverSocket != null) {
                serverSocket.close();
            }
        } catch (IOException e) {
            e.printStackTrace();
        }
    }

    // 新增：获取当前游戏状态信息
    public void printGameStatus() {
        System.out.println("=== 游戏服务器状态 ===");
        System.out.println("在线玩家数: " + clients.size());
        System.out.println("当前单词数: " + currentWords.size());
        System.out.println("当前单词: " + currentWords);
        System.out.println("==================");
    }

    public static class PlayerData {
        public String username;
        public int score;
        public int wordsTyped;

        public PlayerData(String username, int score, int wordsTyped) {
            this.username = username;
            this.score = score;
            this.wordsTyped = wordsTyped;
        }

        @Override
        public String toString() {
            return String.format("PlayerData{username='%s', score=%d, wordsTyped=%d}",
                    username, score, wordsTyped);
        }
    }
}
