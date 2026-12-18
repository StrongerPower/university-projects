package com.Good;

import java.awt.event.KeyEvent;
import java.awt.event.KeyListener;
import java.util.List;

public class KeyboardInputHandler implements KeyListener {
    private StringBuilder currentInput = new StringBuilder();
    private List<String> activeWords;
    private int score;

    private WordGenerator wordGenerator; // 引用WordGenerator
    private boolean isOnlineMode = false; // 新增：联机模式标志

    public KeyboardInputHandler(List<String> activeWords, WordGenerator wordGenerator) {
        this.activeWords = activeWords;
        this.wordGenerator = wordGenerator;
        this.score = 0;
    }

    // 新增接口：单词输入监听器
    public interface OnWordTypedListener {
        void onWordTyped(String word);
    }

    private OnWordTypedListener onWordTypedListener;

    public void setOnWordTypedListener(OnWordTypedListener listener) {
        this.onWordTypedListener = listener;
    }

    // 新增：设置联机模式
    public void setOnlineMode(boolean onlineMode) {
        this.isOnlineMode = onlineMode;
        System.out.println("KeyboardInputHandler 设置联机模式: " + onlineMode);
    }

    @Override
    public void keyTyped(KeyEvent e) {
        char keyChar = e.getKeyChar();

        // 处理退格键
        if (keyChar == '\b') {
            if (currentInput.length() > 0) {
                currentInput.deleteCharAt(currentInput.length() - 1);
            }
            return;
        }

        // 只接受字母和数字
        if (!Character.isLetterOrDigit(keyChar)) {
            return;
        }

        currentInput.append(keyChar);
        System.out.println("当前输入: " + currentInput.toString());

        boolean matchFound = false;

        // 获取当前活跃单词（避免并发修改）
        List<String> currentActiveWords = wordGenerator.getActiveWordsCopy();

        for (String word : currentActiveWords) {
            if (word.equals(currentInput.toString())) {
                // 完整匹配到单词
                System.out.println("匹配到单词: " + word);

                if (isOnlineMode) {
                    // 联机模式：通知服务器，不在本地移除
                    if (onWordTypedListener != null) {
                        onWordTypedListener.onWordTyped(word);
                    }
                    System.out.println("联机模式：发送单词到服务器: " + word);
                } else {
                    // 单机模式：本地处理
                    if (wordGenerator.removeWordByText(word)) {
                        score += word.length() * 10;
                        System.out.println("单机模式：移除单词 " + word + "，得分: " + (word.length() * 10));
                    }
                }

                currentInput.setLength(0); // 清空输入
                matchFound = true;
                break;
            }
        }

        if (!matchFound) {
            // 检查是否有部分匹配
            boolean hasPartialMatch = false;
            for (String word : currentActiveWords) {
                if (word.startsWith(currentInput.toString())) {
                    hasPartialMatch = true;
                    break;
                }
            }

            // 如果没有任何部分匹配，清空输入
            if (!hasPartialMatch) {
                System.out.println("没有匹配的单词，清空输入");
                currentInput.setLength(0);
            }
        }
    }

    // 新增方法：检查当前输入是否是任何单词的部分匹配
    private boolean isPartialMatch() {
        List<String> currentActiveWords = wordGenerator.getActiveWordsCopy();
        for (String word : currentActiveWords) {
            if (word.startsWith(currentInput.toString())) {
                return true;
            }
        }
        return false;
    }

    // 新增：联机模式下由服务器更新分数
    public void updateScoreFromServer(int newScore) {
        if (isOnlineMode) {
            this.score = newScore;
            System.out.println("从服务器更新分数: " + newScore);
        }
    }

    // 新增：联机模式下手动增加分数（当服务器确认单词被打中时）
    public void addScore(int points) {
        this.score += points;
        System.out.println("增加分数: " + points + "，总分: " + this.score);
    }

    @Override
    public void keyPressed(KeyEvent e) {
        // 处理特殊按键
        if (e.getKeyCode() == KeyEvent.VK_ESCAPE) {
            currentInput.setLength(0);
            System.out.println("ESC键：清空输入");
        }
    }

    @Override
    public void keyReleased(KeyEvent e) {}

    public int getScore() {
        return score;
    }

    // 获取当前输入
    public String getCurrentInput() {
        return currentInput.toString();
    }

    // 新增：重置输入处理器状态
    public void reset() {
        currentInput.setLength(0);
        score = 0;
        System.out.println("重置输入处理器状态");
    }

    // 新增：设置分数（用于游戏重新开始等情况）
    public void setScore(int score) {
        this.score = score;
    }

    // 新增：清空当前输入
    public void clearCurrentInput() {
        currentInput.setLength(0);
    }

    // 调试方法：打印当前状态
    public void printStatus() {
        System.out.println("=== KeyboardInputHandler Status ===");
        System.out.println("Online Mode: " + isOnlineMode);
        System.out.println("Current Input: '" + currentInput.toString() + "'");
        System.out.println("Score: " + score);
        System.out.println("Active Words Count: " + (activeWords != null ? activeWords.size() : 0));
        System.out.println("==================================");
    }
}
