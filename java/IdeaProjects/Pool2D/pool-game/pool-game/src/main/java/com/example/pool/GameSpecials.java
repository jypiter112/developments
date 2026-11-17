package com.example.pool;

import javax.swing.JPanel;
import javax.swing.Timer;
import java.awt.BasicStroke;
import java.awt.Color;
import java.awt.Dimension;
import java.awt.Font;
import java.awt.Graphics;
import java.awt.Graphics2D;
import java.awt.RenderingHints;
import java.awt.event.KeyAdapter;
import java.awt.event.KeyEvent;
import java.awt.event.MouseAdapter;
import java.awt.event.MouseEvent;
import java.awt.geom.Ellipse2D;
import java.awt.geom.Line2D;
import java.util.ArrayList;
import java.util.List;
import java.util.function.Function;

public class GameSpecials extends GamePanel {

    public GameSpecials(){
    }
    // Draws tiger move, doesnt check anything
    public void drawTigerMove(Graphics g){
        double[] tableDimensions = getTableDimensions();
        g.drawString("HUHU Shengwei", (int)tableDimensions[0], (int)tableDimensions[1]);
    }
}
