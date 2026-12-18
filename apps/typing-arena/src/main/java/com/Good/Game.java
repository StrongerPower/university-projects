package com.Good;

import com.Good.utils.GameUtils;

import javax.swing.*;
import java.awt.*;
import java.awt.event.MouseAdapter;
import java.awt.event.MouseEvent;
import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.SQLException;
import java.sql.ResultSet;
import java.sql.Statement;

public class Game extends JFrame {

    // 游戏状态：0未开始 1游戏中 2暂停 3通关失败 4通关成功
    static int state = 0;

    // 数据库连接信息
    public static final String DBURL = System.getenv().getOrDefault("TYPING_DB_URL", "jdbc:mysql://localhost:3306/typing_game");
    public static final String DBUSER = System.getenv().getOrDefault("TYPING_DB_USER", "typing_game");
    public static final String DBPASSWORD = System.getenv().getOrDefault("TYPING_DB_PASSWORD", "");

    public Game() {
        // 创建并设置自定义面板
        GamePanel gamePanel = new GamePanel(this);
        this.add(gamePanel);
    }

    public void launch() {
        // 设置窗口可见
        this.setVisible(true);
        // 设置窗口大小
        this.setSize(800, 600);
        // 设置窗口位置
        this.setLocation(300, 200);
        // 设置窗口标题
        this.setTitle("谁是打字大王？");

        // 鼠标侦测
        this.addMouseListener(new MouseAdapter() {
            @Override
            public void mouseClicked(MouseEvent e) {
                if (e.getButton() == 1 && state == 0) {
                    state = 1;
                    repaint();
                }
            }
        });

    }

    private static class GamePanel extends JPanel {
        private final Game game;

        public GamePanel(Game game) {
            this.game = game;
        }

        @Override
        protected void paintComponent(Graphics g) {
            super.paintComponent(g); // 调用父类方法以确保正确绘制
            if (state == 0) {


                g.drawImage(GameUtils.bgImg, 0, 0, this);
                g.setColor(Color.blue);
                g.setFont(new Font("仿宋", Font.BOLD, 40));
                g.drawString("点击开始游戏", 280, 450);
                g.setColor(Color.green);
                g.setFont(new Font("仿宋", Font.BOLD, 38));
                g.drawString("点击开始游戏", 285, 448);
                g.setColor(Color.black);
                g.setFont(new Font("仿宋", Font.BOLD, 62));
                g.drawString("欢迎游玩打字王Game", 110, 228);
                g.setColor(Color.yellow);
                g.setFont(new Font("仿宋", Font.BOLD, 60));
                g.drawString("欢迎游玩打字王Game", 120, 230);
            }
            if (state == 1) {
                // 显示登录界面
                SwingUtilities.invokeLater(() -> new LoginFrame(game).setVisible(true));
                // 隐藏游戏窗口
                game.setVisible(false);
            }
            if(state == 2){

                game.setVisible(false); // 隐藏当前游戏窗口
            }
        }
    }

    public void startGame(String username) {
        state = 2;
        setVisible(true);
        GameFrame gameFrame = new GameFrame(username);
        gameFrame.run(username);
        System.out.println("GamePlayer:"+username);
    }

    public static void main(String[] args) {
        Game game = new Game();
        Connection conn;
        String checkTableQuery = "SHOW TABLES LIKE 'game_db'";
        String createTableQuery = "CREATE TABLE game_db (Name VARCHAR(255), IP VARCHAR(255), Score INT, Time VARCHAR(255))";
        //获取系统时间
        try{
            System.out.println("连接数据库成功");
            conn = DriverManager.getConnection(DBURL, DBUSER, DBPASSWORD);
            Statement statement = conn.createStatement();
            ResultSet resultSet = statement.executeQuery(checkTableQuery);
            if (!resultSet.next()) {
                statement.executeUpdate(createTableQuery);
            }
        }catch(SQLException e){
            System.out.println("连接数据库失败");
            e.printStackTrace();
        }

        game.launch();
    }
}
