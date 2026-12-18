package com.Good;

import javax.swing.*;
import java.awt.*;
import java.awt.event.ActionEvent;
import java.awt.event.ActionListener;

public class GameLauncher extends JFrame {
    private JTextField usernameField;
    private JTextField serverAddressField;
    private JRadioButton singlePlayerMode;
    private JRadioButton multiPlayerMode;

    // 原有的无参构造函数
    public GameLauncher() {
        this(null);
    }

    // 新增：接受预设用户名的构造函数
    public GameLauncher(String presetUsername) {
        setTitle("打字游戏启动器");
        setSize(400, 300);
        setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        setLayout(new GridBagLayout());

        initComponents(presetUsername);

        // 居中显示
        setLocationRelativeTo(null);
    }

    private void initComponents(String presetUsername) {
        GridBagConstraints gbc = new GridBagConstraints();
        gbc.insets = new Insets(10, 10, 10, 10);

        // 用户名输入
        gbc.gridx = 0; gbc.gridy = 0;
        add(new JLabel("用户名:"), gbc);

        gbc.gridx = 1;
        usernameField = new JTextField(15);

        // 如果有预设用户名，则填入并禁用编辑
        if (presetUsername != null && !presetUsername.trim().isEmpty()) {
            usernameField.setText(presetUsername);
            usernameField.setEditable(false);
            usernameField.setBackground(Color.LIGHT_GRAY);
            usernameField.setToolTipText("用户名来自登录信息，不可修改");
        }

        add(usernameField, gbc);

        // 游戏模式选择
        gbc.gridx = 0; gbc.gridy = 1;
        add(new JLabel("游戏模式:"), gbc);

        gbc.gridx = 1;
        JPanel modePanel = new JPanel();
        singlePlayerMode = new JRadioButton("单机模式", true);
        multiPlayerMode = new JRadioButton("联机模式");

        ButtonGroup modeGroup = new ButtonGroup();
        modeGroup.add(singlePlayerMode);
        modeGroup.add(multiPlayerMode);

        modePanel.add(singlePlayerMode);
        modePanel.add(multiPlayerMode);
        add(modePanel, gbc);

        // 服务器地址输入（联机模式用）
        gbc.gridx = 0; gbc.gridy = 2;
        add(new JLabel("服务器地址:"), gbc);

        gbc.gridx = 1;
        serverAddressField = new JTextField("localhost", 15);
        serverAddressField.setEnabled(false);
        add(serverAddressField, gbc);

        // 模式切换监听
        multiPlayerMode.addActionListener(e ->
                serverAddressField.setEnabled(multiPlayerMode.isSelected())
        );
        singlePlayerMode.addActionListener(e ->
                serverAddressField.setEnabled(false)
        );

        // 开始游戏按钮
        gbc.gridx = 0; gbc.gridy = 3;
        gbc.gridwidth = 2;
        JButton startButton = new JButton("开始游戏");
        startButton.addActionListener(this::startGame);
        add(startButton, gbc);

        // 启动服务器按钮（用于测试）
        gbc.gridy = 4;
        JButton serverButton = new JButton("启动本地服务器");
        serverButton.addActionListener(e -> {
            new Thread(() -> {
                com.Good.server.GameServer.main(new String[]{});
            }).start();
            JOptionPane.showMessageDialog(this, "服务器已启动在端口8888");
        });
        add(serverButton, gbc);

        // 如果用户名已预设，则聚焦到开始游戏按钮
        if (presetUsername != null && !presetUsername.trim().isEmpty()) {
            SwingUtilities.invokeLater(() -> startButton.requestFocus());
        }
    }

    private void startGame(ActionEvent e) {
        String username = usernameField.getText().trim();
        if (username.isEmpty()) {
            JOptionPane.showMessageDialog(this, "请输入用户名");
            return;
        }

        boolean isOnline = multiPlayerMode.isSelected();
        String serverAddress = isOnline ? serverAddressField.getText().trim() : null;

        if (isOnline && (serverAddress == null || serverAddress.isEmpty())) {
            JOptionPane.showMessageDialog(this, "请输入服务器地址");
            return;
        }

        try {
            // 隐藏启动器窗口
            setVisible(false);

            // 启动游戏
            new GameFrame(username, isOnline, serverAddress);

            // 关闭启动器窗口
            dispose();

        } catch (Exception ex) {
            ex.printStackTrace();
            JOptionPane.showMessageDialog(this, "启动游戏时出现错误: " + ex.getMessage());
            setVisible(true); // 如果出错，重新显示启动器
        }
    }

    public static void main(String[] args) {
        SwingUtilities.invokeLater(() -> {
            try {
                UIManager.setLookAndFeel(UIManager.getSystemLookAndFeelClassName());
            } catch (Exception e) {
                e.printStackTrace();
            }
            new GameLauncher().setVisible(true);
        });
    }
}
