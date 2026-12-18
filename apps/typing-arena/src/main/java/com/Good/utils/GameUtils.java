package com.Good.utils;

import java.awt.*;

public class GameUtils {
    private static Image background(String name, Color fallback) {
        java.io.File file = new java.io.File("images", name);
        if (file.isFile()) return Toolkit.getDefaultToolkit().getImage(file.getPath());
        java.awt.image.BufferedImage img = new java.awt.image.BufferedImage(1, 1, java.awt.image.BufferedImage.TYPE_INT_RGB);
        img.setRGB(0, 0, fallback.getRGB());
        return img;
    }
    // 背景图片
    public static Image bgImg=background("bg3.jpg", new Color(236, 245, 255));
    public static Image bgImg2=background("bg4.jpg", new Color(213, 232, 250));
}
