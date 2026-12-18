package com.Good;

import com.Good.utils.GameUtils;
import com.Good.server.GameServer;

import javax.swing.*;
import java.awt.*;
import java.awt.event.MouseAdapter;
import java.awt.event.MouseEvent;
import java.util.List;
import java.util.Map;
import java.util.ArrayList;
import java.util.concurrent.ConcurrentHashMap;

public class GamePanel extends JPanel {
    private WordGenerator wordGenerator;
    private KeyboardInputHandler keyboardInputHandler;
    private String username;

    // 联机模式相关字段
    private boolean isOnlineMode = false;
    private List<String> connectedPlayers = new ArrayList<>();
    private Map<String, GameServer.PlayerData> playerScores = new ConcurrentHashMap<>();
    private List<WordTypedEffect> wordTypedEffects = new ArrayList<>();

    // 特效相关
    private static class WordTypedEffect {
        String username;
        String word;
        int x, y;
        long startTime;
        Color color;

        WordTypedEffect(String username, String word, int x, int y) {
            this.username = username;
            this.word = word;
            this.x = x;
            this.y = y;
            this.startTime = System.currentTimeMillis();
            // 为不同用户分配不同颜色
            this.color = getUserColor(username);
        }

        private Color getUserColor(String username) {
            int hash = username.hashCode();
            Color[] colors = {Color.CYAN, Color.MAGENTA, Color.YELLOW, Color.ORANGE, Color.PINK};
            return colors[Math.abs(hash) % colors.length];
        }

        boolean isExpired() {
            return System.currentTimeMillis() - startTime > 2000; // 2秒后消失
        }
    }

    // 原有构造函数 - 单机模式
    public GamePanel(WordGenerator wordGenerator, KeyboardInputHandler keyboardInputHandler) {
        this(wordGenerator, keyboardInputHandler, false);
    }

    // 新构造函数 - 支持联机模式
    public GamePanel(WordGenerator wordGenerator, KeyboardInputHandler keyboardInputHandler, boolean onlineMode) {
        this.wordGenerator = wordGenerator;
        this.keyboardInputHandler = keyboardInputHandler;
        this.isOnlineMode = onlineMode;

        // 添加鼠标监听器
        addMouseListener(new MouseAdapter() {
            @Override
            public void mouseClicked(MouseEvent e) {
                if (wordGenerator.isGameOver() && e.getButton() == MouseEvent.BUTTON1) {
                    System.exit(0);
                }
            }
        });

        // 启动特效清理定时器
        Timer effectTimer = new Timer(100, e -> {
            wordTypedEffects.removeIf(WordTypedEffect::isExpired);
            repaint();
        });
        effectTimer.start();
    }

    public void setUsername(String username) {
        this.username = username;
    }

    // 联机模式相关方法
    public void setOnlineMode(boolean onlineMode) {
        this.isOnlineMode = onlineMode;
    }

    public void updatePlayerList(List<String> players) {
        this.connectedPlayers = new ArrayList<>(players);
        repaint();
    }

    public void updateScores(Map<String, GameServer.PlayerData> scores) {
        this.playerScores = new ConcurrentHashMap<>(scores);
        repaint();
    }

    public void showWordTypedEffect(String username, String word) {
        // 在随机位置显示打字特效
        int x = (int) (Math.random() * 600) + 100;
        int y = (int) (Math.random() * 300) + 100;
        wordTypedEffects.add(new WordTypedEffect(username, word, x, y));
        repaint();
    }

    public void updateFinalScoreToDatabase(int finalScore) {
        if (username != null) {
            DatabaseUtil.updateUserScore(username, finalScore);
        }
    }

    @Override
    protected void paintComponent(Graphics g) {
        super.paintComponent(g);
        Graphics2D g2d = (Graphics2D) g.create();

        // 开启抗锯齿
        g2d.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);

        if (wordGenerator.isGameOver()) {
            drawGameOverScreen(g2d);
        } else {
            drawGameScreen(g2d);
        }

        g2d.dispose();
    }

    private void drawGameOverScreen(Graphics2D g) {
        // 更新最终分数到数据库
        updateFinalScoreToDatabase(keyboardInputHandler.getScore());

        // 绘制背景
        g.drawImage(GameUtils.bgImg, 0, 0, getWidth(), getHeight(), this);

        // 用户提醒
        g.setColor(Color.GREEN);
        g.setFont(new Font("微软雅黑", Font.BOLD, 20));
        g.drawString("Dear " + username + ", Bad luck!", 300, 235);

        // Game Over 文字
        g.setColor(Color.RED);
        g.setFont(new Font("Arial", Font.BOLD, 40));
        g.drawString("GAME OVER!", 270, 300);

        // 最终得分
        g.setColor(Color.BLACK);
        g.setFont(new Font("Arial", Font.BOLD, 20));
        g.drawString("Final Score: " + keyboardInputHandler.getScore(), 330, 350);

        // 如果是联机模式，显示最终排名
        if (isOnlineMode && !playerScores.isEmpty()) {
            drawFinalRanking(g);
        }
    }

    private void drawGameScreen(Graphics2D g) {
        // 绘制背景
        g.drawImage(GameUtils.bgImg2, 0, 0, getWidth(), getHeight(), this);

        // 绘制下落的单词
        drawFallingWords(g);

        // 绘制防守墙
        drawShield(g);

        // 绘制游戏信息
        drawGameInfo(g);

        // 绘制联机模式特有内容
        if (isOnlineMode) {
            drawOnlineFeatures(g);
        }

        // 绘制打字特效
        drawWordTypedEffects(g);
    }

    private void drawFallingWords(Graphics2D g) {
        g.setColor(Color.BLACK);
        g.setFont(new Font("Arial", Font.BOLD, 16));

        List<String> activeWords = wordGenerator.getActiveWords();
        List<Integer> wordXPositions = wordGenerator.getWordXPositions();
        List<Integer> wordYPositions = wordGenerator.getWordYPositions();

        for (int i = 0; i < activeWords.size(); i++) {
            g.drawString(activeWords.get(i), wordXPositions.get(i), wordYPositions.get(i));
        }
    }

    private void drawShield(Graphics2D g) {
        g.setColor(Color.BLUE);
        g.fillRect(0, 550 - wordGenerator.getShieldHeight(), 800, wordGenerator.getShieldHeight());

        // 添加防护墙血量显示
        g.setColor(Color.WHITE);
        g.setFont(new Font("Arial", Font.BOLD, 12));
        g.drawString("Shield: " + wordGenerator.getShieldHeight() + "/100", 10, 570);
    }

    private void drawGameInfo(Graphics2D g) {
        // 当前输入
        g.setColor(Color.RED);
        g.setFont(new Font("Arial", Font.BOLD, 20));
        g.drawString("Input: " + keyboardInputHandler.getCurrentInput(), 10, 30);

        // 当前分数
        g.setColor(Color.RED);
        g.drawString("Score: " + keyboardInputHandler.getScore(), 650, 30);

        // 用户名显示
        g.setColor(Color.BLUE);
        g.setFont(new Font("微软雅黑", Font.BOLD, 16));
        g.drawString("Player: " + username, 10, 60);
    }

    private void drawOnlineFeatures(Graphics2D g) {
        // 绘制在线玩家列表
        drawPlayerList(g);

        // 绘制实时排行榜
        drawRealTimeRanking(g);

        // 绘制联机状态指示器
        drawOnlineStatus(g);
    }

    private void drawPlayerList(Graphics2D g) {
        g.setColor(Color.BLACK);
        g.setFont(new Font("Arial", Font.BOLD, 14));
        g.drawString("Online Players (" + connectedPlayers.size() + "):", 10, 100);

        for (int i = 0; i < connectedPlayers.size() && i < 5; i++) {
            String player = connectedPlayers.get(i);
            Color playerColor = player.equals(username) ? Color.GREEN : Color.GRAY;
            g.setColor(playerColor);
            g.drawString("• " + player, 10, 120 + i * 20);
        }
    }

    private void drawRealTimeRanking(Graphics2D g) {
        if (playerScores.isEmpty()) return;

        // 创建排序的玩家列表
        List<GameServer.PlayerData> sortedPlayers = new ArrayList<>(playerScores.values());
        sortedPlayers.sort((a, b) -> Integer.compare(b.score, a.score));

        // 绘制排行榜标题
        g.setColor(Color.BLACK);
        g.setFont(new Font("Arial", Font.BOLD, 14));
        g.drawString("Live Ranking:", 500, 80);

        // 绘制前5名
        for (int i = 0; i < Math.min(5, sortedPlayers.size()); i++) {
            GameServer.PlayerData player = sortedPlayers.get(i);
            Color rankColor = getRankColor(i);
            g.setColor(rankColor);

            String rankText = String.format("%d. %s - %d pts",
                    i + 1, player.username, player.score);
            g.drawString(rankText, 500, 100 + i * 20);

            // 高亮当前用户
            if (player.username.equals(username)) {
                g.drawRect(498, 85 + i * 20, 280, 18);
            }
        }
    }

    private Color getRankColor(int rank) {
        switch (rank) {
            case 0: return Color.ORANGE;  // 金色第一名
            case 1: return Color.GRAY;    // 银色第二名
            case 2: return Color.RED;     // 铜色第三名
            default: return Color.BLACK;
        }
    }

    private void drawOnlineStatus(Graphics2D g) {
        // 绘制联机状态指示器
        g.setColor(Color.GREEN);
        g.fillOval(750, 10, 10, 10);
        g.setColor(Color.BLACK);
        g.setFont(new Font("Arial", Font.PLAIN, 12));
        g.drawString("ONLINE", 700, 20);
    }

    private void drawWordTypedEffects(Graphics2D g) {
        for (WordTypedEffect effect : wordTypedEffects) {
            long elapsed = System.currentTimeMillis() - effect.startTime;
            float alpha = Math.max(0f, 1f - elapsed / 2000f); // 2秒内渐隐

            // 设置透明度
            g.setComposite(AlphaComposite.getInstance(AlphaComposite.SRC_OVER, alpha));

            // 绘制用户名和单词
            g.setColor(effect.color);
            g.setFont(new Font("Arial", Font.BOLD, 16));
            g.drawString(effect.username + ": " + effect.word, effect.x, effect.y);

            // 绘制上升动画效果
            int yOffset = (int) (elapsed / 10); // 向上移动
            g.drawString("+" + (effect.word.length() * 10), effect.x + 50, effect.y - yOffset);
        }

        // 重置透明度
        g.setComposite(AlphaComposite.getInstance(AlphaComposite.SRC_OVER, 1f));
    }

    private void drawFinalRanking(Graphics2D g) {
        g.setColor(Color.WHITE);
        g.fillRect(50, 400, 700, 150);
        g.setColor(Color.BLACK);
        g.drawRect(50, 400, 700, 150);

        g.setFont(new Font("Arial", Font.BOLD, 18));
        g.drawString("Final Ranking:", 60, 420);

        // 创建最终排名
        List<GameServer.PlayerData> finalRanking = new ArrayList<>(playerScores.values());
        finalRanking.sort((a, b) -> Integer.compare(b.score, a.score));

        g.setFont(new Font("Arial", Font.BOLD, 14));
        for (int i = 0; i < Math.min(6, finalRanking.size()); i++) {
            GameServer.PlayerData player = finalRanking.get(i);
            Color rankColor = getRankColor(i);
            g.setColor(rankColor);

            String rankText = String.format("%d. %s - %d points (%d words)",
                    i + 1, player.username, player.score, player.wordsTyped);
            g.drawString(rankText, 60, 440 + i * 20);
        }
    }
}
