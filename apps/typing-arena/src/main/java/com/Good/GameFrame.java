package com.Good;

import javax.swing.*;
import java.awt.*;
import java.util.List;
import java.util.Map;
import com.Good.client.NetworkClient;
import com.Good.server.GameServer;

public class GameFrame extends JFrame implements NetworkClient.NetworkEventListener {
    private final WordGenerator wordGenerator;
    private final KeyboardInputHandler keyboardInputHandler;
    private GamePanel gamePanel;
    private String username;
    private NetworkClient networkClient;
    private boolean isOnlineMode = false;
    private Timer gameTimer; // 游戏定时器引用

    public GameFrame(String username) {
        this(username, false, null);
    }

    public GameFrame(String username, boolean onlineMode, String serverAddress) {
        this.username = username;
        this.isOnlineMode = onlineMode;

        setTitle("我是打字大王 - " + (onlineMode ? "联机模式" : "单机模式"));
        setSize(800, 600);
        setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        setResizable(false);

        // 获取屏幕尺寸并居中
        Dimension screenSize = Toolkit.getDefaultToolkit().getScreenSize();
        int frameX = (screenSize.width - getWidth()) / 2;
        int frameY = (screenSize.height - getHeight()) / 2;
        setLocation(frameX, frameY);

        // 初始化游戏组件
        wordGenerator = new WordGenerator();
        keyboardInputHandler = new KeyboardInputHandler(wordGenerator.getActiveWords(), wordGenerator);

        // 如果是联机模式，修改输入处理器
        if (isOnlineMode) {
            keyboardInputHandler.setOnWordTypedListener(this::onWordTypedInOnlineMode);
        }

        gamePanel = new GamePanel(wordGenerator, keyboardInputHandler, onlineMode);
        add(gamePanel);
        gamePanel.setUsername(username);

        addKeyListener(keyboardInputHandler);

        // 联机模式连接服务器
        if (isOnlineMode && serverAddress != null) {
            connectToServer(serverAddress);
        } else {
            // 单机模式启动本地游戏逻辑
            startSinglePlayerMode();
        }

        setVisible(true);

        // 确保窗口获得焦点以接收键盘事件
        requestFocus();
        setFocusable(true);

        System.out.println("GameFrame 初始化完成，模式: " + (onlineMode ? "联机" : "单机"));
    }

    private void connectToServer(String serverAddress) {
        try {
            System.out.println("正在连接服务器: " + serverAddress);
            networkClient = new NetworkClient(serverAddress, 8888, this);
            networkClient.joinGame(username);

            // 设置联机模式
            wordGenerator.setOnlineMode(true);
            keyboardInputHandler.setOnlineMode(true); // 新增：设置输入处理器为联机模式
            gamePanel.setOnlineMode(true);

            // 联机模式也需要启动单词位置更新定时器
            startWordMovementTimer();

            System.out.println("成功连接到服务器");
        } catch (Exception e) {
            System.err.println("连接服务器失败: " + e.getMessage());
            JOptionPane.showMessageDialog(this, "连接服务器失败: " + e.getMessage());
            // 连接失败则切换到单机模式
            isOnlineMode = false;
            startSinglePlayerMode();
        }
    }

    private void startSinglePlayerMode() {
        System.out.println("启动单机模式");

        // 确保组件设置为单机模式
        wordGenerator.setOnlineMode(false);
        keyboardInputHandler.setOnlineMode(false);
        gamePanel.setOnlineMode(false);

        // 单机模式启动单词生成线程
        new Thread(wordGenerator).start();

        // 启动单词移动定时器
        startWordMovementTimer();
    }

    // 抽取单词移动定时器的创建逻辑
    private void startWordMovementTimer() {
        if (gameTimer != null) {
            gameTimer.stop();
        }

        gameTimer = new Timer(10, e -> {
            if (!wordGenerator.isGameOver()) {
                wordGenerator.updateWordPositions();
                gamePanel.repaint();
            }
        });
        gameTimer.start();
        System.out.println("单词移动定时器已启动");
    }

    private void onWordTypedInOnlineMode(String word) {
        if (networkClient != null) {
            System.out.println("向服务器发送打字单词: " + word);
            networkClient.sendWordTyped(word);
        }
    }

    // NetworkEventListener接口实现
    @Override
    public void onPlayerListUpdate(List<String> players) {
        SwingUtilities.invokeLater(() -> {
            System.out.println("更新玩家列表: " + players);
            gamePanel.updatePlayerList(players);
        });
    }

    @Override
    public void onWordsUpdate(List<String> words) {
        SwingUtilities.invokeLater(() -> {
            System.out.println("更新单词列表: " + words);
            wordGenerator.updateWordsFromServer(words);
            gamePanel.repaint();
        });
    }

    @Override
    public void onWordTyped(String username, String word) {
        SwingUtilities.invokeLater(() -> {
            System.out.println("玩家 " + username + " 打中单词: " + word);
            gamePanel.showWordTypedEffect(username, word);

            // 如果是当前用户打中的，更新本地分数
            if (username.equals(this.username)) {
                keyboardInputHandler.addScore(word.length() * 10);
            }
        });
    }

    @Override
    public void onScoreUpdate(Map<String, GameServer.PlayerData> scores) {
        SwingUtilities.invokeLater(() -> {
            System.out.println("更新分数排行榜");
            gamePanel.updateScores(scores);

            // 更新本地玩家的分数显示
            GameServer.PlayerData myData = scores.get(this.username);
            if (myData != null) {
                keyboardInputHandler.updateScoreFromServer(myData.score);
            }
        });
    }

    @Override
    public void dispose() {
        System.out.println("GameFrame 正在关闭");

        if (networkClient != null) {
            networkClient.disconnect();
        }
        if (gameTimer != null) {
            gameTimer.stop();
        }

        // 停止WordGenerator
        wordGenerator.stop();

        super.dispose();
    }

    // 新增：获取焦点时确保键盘监听正常工作
    @Override
    public void setVisible(boolean visible) {
        super.setVisible(visible);
        if (visible) {
            requestFocus();
        }
    }

    // 调试方法：打印游戏状态
    public void printGameStatus() {
        System.out.println("=== GameFrame Status ===");
        System.out.println("Username: " + username);
        System.out.println("Online Mode: " + isOnlineMode);
        System.out.println("Network Client: " + (networkClient != null ? "Connected" : "Disconnected"));
        System.out.println("Game Timer: " + (gameTimer != null && gameTimer.isRunning() ? "Running" : "Stopped"));
        wordGenerator.printStatus();
        keyboardInputHandler.printStatus();
        System.out.println("=======================");
    }

    public void run(String username) {
        this.username = username;
    }
}
