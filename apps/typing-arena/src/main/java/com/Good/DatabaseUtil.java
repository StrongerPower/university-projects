package com.Good;

import java.sql.*;

public class DatabaseUtil {
    private static final String URL = System.getenv().getOrDefault("TYPING_DB_URL", "jdbc:mysql://localhost:3306/typing_game");
    private static final String USER = System.getenv().getOrDefault("TYPING_DB_USER", "typing_game");
    private static final String PASSWORD = System.getenv().getOrDefault("TYPING_DB_PASSWORD", "");

    public static void ensureTableExists() {
        String checkTableQuery = "SHOW TABLES LIKE 'game_db'";
        // 修改创建表的SQL语句，添加Time列
        String createTableQuery = "CREATE TABLE game_db (Name VARCHAR(255), IP VARCHAR(255), Score INT, Time TIMESTAMP DEFAULT CURRENT_TIMESTAMP)";
        try (Connection connection = DriverManager.getConnection(URL, USER, PASSWORD);
             Statement statement = connection.createStatement();
             ResultSet resultSet = statement.executeQuery(checkTableQuery)) {
            if (!resultSet.next()) {
                statement.executeUpdate(createTableQuery);
            }
        } catch (SQLException e) {
            e.printStackTrace();
        }
    }

    public static void insertUserLogin(String username, String ipAddress, int score) {
        // 修改SQL语句，添加Time列
        String sql = "INSERT INTO game_db (Name, IP, Score, Time) VALUES (?, ?, ?, NOW())";
        try (Connection connection = DriverManager.getConnection(URL, USER, PASSWORD);
             PreparedStatement preparedStatement = connection.prepareStatement(sql)) {
            preparedStatement.setString(1, username);
            preparedStatement.setString(2, ipAddress);
            preparedStatement.setInt(3, score);
            preparedStatement.executeUpdate();
        } catch (SQLException e) {
            e.printStackTrace();
        }
    }

    public static void updateUserScore(String username, int newScore) {
        // 检索符合输入的username的数据行并按Time降序排列
        String getLatestRecordQuery = "SELECT Time FROM game_db WHERE Name = ? ORDER BY Time DESC LIMIT 1";
        // 修改更新语句，确保Time字段的精度一致
        String updateScoreQuery = "UPDATE game_db SET Score = ? WHERE Name = ? AND Time = ?";

        try (Connection connection = DriverManager.getConnection(URL, USER, PASSWORD);
             PreparedStatement getLatestRecordStmt = connection.prepareStatement(getLatestRecordQuery);
             PreparedStatement updateScoreStmt = connection.prepareStatement(updateScoreQuery)) {

            // 获取按Time降序排列的第一行数据
            getLatestRecordStmt.setString(1, username);
            ResultSet resultSet = getLatestRecordStmt.executeQuery();

            if (resultSet.next()) {
                // 确保Time字段的精度一致
                String latestTime = resultSet.getString(1);
                // 更新Score列值为新的分数
                updateScoreStmt.setInt(1, newScore);
                updateScoreStmt.setString(2, username);
                updateScoreStmt.setString(3, latestTime);
                int rowsUpdated = updateScoreStmt.executeUpdate();
                if (rowsUpdated == 0) {
                    System.out.println("No rows updated. Check if the Time field matches exactly.");
                } else {
                    System.out.println("Score updated successfully.");
                }
            } else {
                System.out.println("No records found for the given username."+username);
            }
        } catch (SQLException e) {
            e.printStackTrace();
        }
    }

    public static int getUserScore(String username) {
        String query = "SELECT Score FROM game_db WHERE Name = ? ORDER BY Score DESC LIMIT 1";
        try (Connection connection = DriverManager.getConnection(URL, USER, PASSWORD);
             PreparedStatement preparedStatement = connection.prepareStatement(query)) {
            preparedStatement.setString(1, username);
            ResultSet resultSet = preparedStatement.executeQuery();
            if (resultSet.next()) {
                return resultSet.getInt("Score");
            }
        } catch (SQLException e) {
            e.printStackTrace();
        }
        return 0; // 如果未找到用户记录，返回默认值0
    }
}
