package com.Good;

import javax.swing.*;
import java.awt.*;
import java.net.InetAddress;
import java.net.UnknownHostException;

public class LoginFrame extends JFrame {
    private final JTextField usernameField;
    private final JButton loginButton;
    private final Game game; // 保持对Game的引用以便关闭

    public LoginFrame(Game game) {
        this.game = game;
        setTitle("Login");
        setSize(300, 200);
        setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        setLocationRelativeTo(null);

        JPanel panel = new JPanel();
        panel.setLayout(new GridLayout(4, 1));

        JLabel usernameLabel = new JLabel("Username:");
        usernameField = new JTextField();
        loginButton = new JButton("Login");

        // 查询成绩按钮
        JButton queryScoreButton = new JButton("Query Score");
        queryScoreButton.addActionListener(e -> {
            String username = getUsername();
            if (username == null || username.trim().isEmpty()) {
                JOptionPane.showMessageDialog(LoginFrame.this, "请先输入用户名！");
                return;
            }
            int score = DatabaseUtil.getUserScore(username);
            JOptionPane.showMessageDialog(LoginFrame.this, "Your score is: " + score);
        });

        panel.add(usernameLabel);
        panel.add(usernameField);
        panel.add(loginButton);
        panel.add(queryScoreButton);

        // 修改登录按钮的事件处理逻辑
        loginButton.addActionListener(e -> {
            String username = getUsername();

            // 添加输入验证
            if (username == null || username.trim().isEmpty()) {
                JOptionPane.showMessageDialog(LoginFrame.this, "请输入用户名！");
                return;
            }

            try {
                String ipAddress = getLocalIpAddress();
                int score = 0; // 初始分数

                // 插入登录记录到数据库
                DatabaseUtil.insertUserLogin(username, ipAddress, score);

                // 显示登录成功消息
                JOptionPane.showMessageDialog(LoginFrame.this, "Login successful!");

                // 关闭当前登录窗口
                LoginFrame.this.dispose();

                // 关闭Game主窗口（如果存在）
                if (game != null) {
                    game.dispose();
                }

                // 启动GameLauncher，并预设用户名
                SwingUtilities.invokeLater(() -> {
                    GameLauncher launcher = new GameLauncher(username);
                    launcher.setVisible(true);
                });

            } catch (Exception ex) {
                ex.printStackTrace();
                JOptionPane.showMessageDialog(LoginFrame.this,
                        "登录过程中出现错误: " + ex.getMessage());
            }
        });

        // 添加回车键支持
        usernameField.addActionListener(e -> loginButton.doClick());

        add(panel);
    }

    private String getLocalIpAddress() {
        try {
            InetAddress inetAddress = InetAddress.getLocalHost();
            return inetAddress.getHostAddress();
        } catch (UnknownHostException e) {
            e.printStackTrace();
            return "Unknown IP";
        }
    }

    public String getUsername() {
        return usernameField.getText().trim();
    }

    public static void main(String[] args) {
        SwingUtilities.invokeLater(() -> new LoginFrame(null).setVisible(true));
    }
}
