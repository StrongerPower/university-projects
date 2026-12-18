package com.Good;

import java.util.ArrayList;
import java.util.List;
import java.util.Random;
import java.util.HashMap;
import java.util.Map;

public class WordGenerator implements Runnable {
    private List<String> activeWords = new ArrayList<>();
    private List<Integer> wordXPositions = new ArrayList<>();
    private List<Integer> wordYPositions = new ArrayList<>();
    private boolean running = true;
    private int shieldHeight = 100; // 防护墙初始高度
    private boolean gameOver = false; // 游戏结束标志
    private boolean isOnlineMode = false; // 联机模式标志

    // 用于记录服务器单词和本地单词的映射，避免重复添加
    private Map<String, Integer> serverWordIndices = new HashMap<>();

    @Override
    public void run() {
        Random random = new Random();
        while (running && !gameOver) {
            try {
                // 每隔1秒生成一个新单词（仅在单机模式下）
                Thread.sleep(1000);
                if (!isOnlineMode && !gameOver) {
                    String newWord = getRandomWord();
                    int xPosition = random.nextInt(750); // 假设窗口宽度为800
                    synchronized(this) {
                        activeWords.add(newWord);
                        wordXPositions.add(xPosition);
                        wordYPositions.add(0); // 初始位置为顶部
                    }
                    System.out.println("单机模式生成新单词: " + newWord);
                }
            } catch (InterruptedException e) {
                e.printStackTrace();
                break;
            }
        }
        System.out.println("WordGenerator线程结束");
    }

    public synchronized List<String> getActiveWords() {
        return new ArrayList<>(activeWords);
    }

    public synchronized List<Integer> getWordXPositions() {
        return new ArrayList<>(wordXPositions);
    }

    public synchronized List<Integer> getWordYPositions() {
        return new ArrayList<>(wordYPositions);
    }

    private String getRandomWord() {
        String[] words = {"man", "maga", "game", "score", "java","bad","Apple","supper","new","shoe","bath","abandon",
                "hello", "world", "typing", "speed", "quick", "brown", "fox", "jumps", "computer",
                "keyboard", "mouse", "screen", "window", "system", "program", "code", "debug"};
        Random random = new Random();
        return words[random.nextInt(words.length)];
    }

    // 更新单词位置并处理防护墙碰撞
    public synchronized void updateWordPositions() {
        if (gameOver) return;

        for (int i = wordYPositions.size() - 1; i >= 0; i--) {
            // 更新单词位置
            int newY = wordYPositions.get(i) + 1;
            wordYPositions.set(i, newY);

            // 检测是否触碰到防护墙
            if (newY >= 550 - shieldHeight) {
                String word = activeWords.get(i);
                shieldHeight -= word.length() * 2; // 减少防护墙高度
                System.out.println("单词 '" + word + "' 撞击防护墙，防护墙高度: " + shieldHeight);

                removeWord(word, i);

                // 检查防护墙是否被完全摧毁
                if (shieldHeight <= 0) {
                    gameOver = true;
                    running = false;
                    System.out.println("防护墙被摧毁，游戏结束！");
                    break;
                }
            }
            // 检测是否触碰到游戏最低端（备用检测）
            else if (newY >= 600) {
                String word = activeWords.get(i);
                System.out.println("单词 '" + word + "' 到达底端，游戏结束！");
                removeWord(word, i);
                gameOver = true;
                running = false;
                break;
            }
        }
    }

    // 联机模式：从服务器更新单词列表
    public synchronized void updateWordsFromServer(List<String> serverWords) {
        if (!isOnlineMode) return;

        System.out.println("从服务器接收单词更新: " + serverWords);

        Random random = new Random();

        // 处理新增的单词
        for (String word : serverWords) {
            if (!activeWords.contains(word)) {
                // 这是一个新单词，添加到列表中
                activeWords.add(word);
                wordXPositions.add(random.nextInt(750)); // 随机X位置
                wordYPositions.add(0); // 新单词从顶部开始
                System.out.println("联机模式添加新单词: " + word + " 位置: (" + wordXPositions.get(wordXPositions.size()-1) + ", 0)");
            }
        }

        // 移除不在服务器列表中的单词
        for (int i = activeWords.size() - 1; i >= 0; i--) {
            String word = activeWords.get(i);
            if (!serverWords.contains(word)) {
                System.out.println("移除单词: " + word);
                activeWords.remove(i);
                wordXPositions.remove(i);
                wordYPositions.remove(i);
            }
        }

        System.out.println("当前活跃单词数: " + activeWords.size());
    }

    // 移除单词及其坐标
    public synchronized void removeWord(String word, int index) {
        if (index >= 0 && index < activeWords.size()) {
            activeWords.remove(index);
            wordXPositions.remove(index);
            wordYPositions.remove(index);
            System.out.println("移除单词: " + word + " 索引: " + index);
        }
    }

    // 根据单词文本移除单词（用于键盘输入处理）
    public synchronized boolean removeWordByText(String wordText) {
        for (int i = 0; i < activeWords.size(); i++) {
            if (activeWords.get(i).equals(wordText)) {
                System.out.println("通过文本移除单词: " + wordText);
                removeWord(wordText, i);
                return true;
            }
        }
        return false;
    }

    // 检查单词是否存在
    public synchronized boolean containsWord(String word) {
        return activeWords.contains(word);
    }

    // 获取指定单词的位置信息
    public synchronized int[] getWordPosition(String word) {
        for (int i = 0; i < activeWords.size(); i++) {
            if (activeWords.get(i).equals(word)) {
                return new int[]{wordXPositions.get(i), wordYPositions.get(i)};
            }
        }
        return null;
    }

    // 设置联机模式
    public synchronized void setOnlineMode(boolean onlineMode) {
        this.isOnlineMode = onlineMode;
        System.out.println("设置联机模式: " + onlineMode);
        if (onlineMode) {
            // 进入联机模式时清空本地单词
            clearAllWords();
            System.out.println("联机模式：清空本地单词");
        }
    }

    // 获取联机模式状态
    public boolean isOnlineMode() {
        return isOnlineMode;
    }

    // 添加新单词（联机模式下服务器调用）
    public synchronized void addWord(String word, int x, int y) {
        activeWords.add(word);
        wordXPositions.add(x);
        wordYPositions.add(y);
        System.out.println("添加单词: " + word + " 位置: (" + x + ", " + y + ")");
    }

    // 清空所有单词
    public synchronized void clearAllWords() {
        activeWords.clear();
        wordXPositions.clear();
        wordYPositions.clear();
        serverWordIndices.clear();
        System.out.println("清空所有单词");
    }

    // 获取当前单词数量
    public synchronized int getWordCount() {
        return activeWords.size();
    }

    // 重置游戏状态
    public synchronized void resetGame() {
        activeWords.clear();
        wordXPositions.clear();
        wordYPositions.clear();
        serverWordIndices.clear();
        shieldHeight = 100;
        gameOver = false;
        running = true;
        System.out.println("重置游戏状态");
    }

    // 设置防护墙高度
    public synchronized void setShieldHeight(int height) {
        this.shieldHeight = Math.max(0, height);
        if (this.shieldHeight <= 0) {
            gameOver = true;
            running = false;
            System.out.println("防护墙高度设置为0，游戏结束");
        }
    }

    // 获取防护墙高度
    public synchronized int getShieldHeight() {
        return shieldHeight;
    }

    // 获取游戏结束状态
    public synchronized boolean isGameOver() {
        return gameOver;
    }

    // 停止单词生成
    public synchronized void stop() {
        running = false;
        System.out.println("停止单词生成");
    }

    // 启动单词生成
    public synchronized void start() {
        running = true;
        gameOver = false;
        System.out.println("启动单词生成");
    }

    // 获取游戏运行状态
    public synchronized boolean isRunning() {
        return running;
    }

    // 手动设置游戏结束状态
    public synchronized void setGameOver(boolean gameOver) {
        this.gameOver = gameOver;
        if (gameOver) {
            running = false;
        }
        System.out.println("设置游戏结束状态: " + gameOver);
    }

    // 获取单词列表的副本（避免并发修改）
    public synchronized List<String> getActiveWordsCopy() {
        return new ArrayList<>(activeWords);
    }

    // 获取位置列表的副本
    public synchronized List<Integer> getWordXPositionsCopy() {
        return new ArrayList<>(wordXPositions);
    }

    public synchronized List<Integer> getWordYPositionsCopy() {
        return new ArrayList<>(wordYPositions);
    }

    // 调试方法：打印当前状态
    public synchronized void printStatus() {
        System.out.println("=== WordGenerator Status ===");
        System.out.println("Online Mode: " + isOnlineMode);
        System.out.println("Running: " + running);
        System.out.println("Game Over: " + gameOver);
        System.out.println("Shield Height: " + shieldHeight);
        System.out.println("Active Words Count: " + activeWords.size());
        System.out.println("Words: " + activeWords);
        if (!wordYPositions.isEmpty()) {
            System.out.println("Word Positions (Y): " + wordYPositions);
        }
        System.out.println("============================");
    }
}
