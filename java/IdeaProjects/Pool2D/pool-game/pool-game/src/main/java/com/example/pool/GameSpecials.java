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
    private boolean tigerMoveActive = false;
    private long tigerMoveStartnanos;
    // finals
    public static final float TIGER_DISPLAY_TIME = 2.0f; // seconds

    public GameSpecials(){
        this.tigerMoveStartnanos = 0;
        this.tigerMoveActive = false;
    }
    public boolean isTigerMoveActive() { return this.tigerMoveActive; }
    public void setTigerMove(boolean newValue) { this.tigerMoveActive = newValue;}
    public void setTigerMoveStartnanos(long nanos){ this.tigerMoveStartnanos = nanos;}
    public long getTigerMoveStartnanos() { return this.tigerMoveStartnanos;}
    // Draws tiger move, doesnt check anything
    public void drawTigerMove(Graphics g){
        double[] tableDimensions = getTableDimensions();
        g.drawString("HUHU Shengwei", (int)tableDimensions[0], (int)tableDimensions[1]);
    }
}
