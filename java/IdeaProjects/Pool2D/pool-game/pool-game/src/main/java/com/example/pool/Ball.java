package com.example.pool;

import java.awt.BasicStroke;
import java.awt.Color;
import java.awt.Font;
import java.awt.FontMetrics;
import java.awt.Graphics2D;
import java.awt.Shape;
import java.awt.geom.Ellipse2D;

public class Ball {
    public final int number; // 0 = cue ball
    public final Color color;
    public double x, y, vx, vy;
    public boolean pocketed;

    public Ball(int number, Color color, double x, double y) {
        this.number = number;
        this.color = color;
        this.x = x;
        this.y = y;
    }

    public double speed() {
        return Math.hypot(vx, vy);
    }

    public boolean isMoving() {
        return !pocketed && (vx != 0 || vy != 0);
    }

    public boolean isStriped() {
        return number >= 9;
    }

    /** Draws the ball centred on (x, y) in the current coordinate space. */
    public void draw(Graphics2D g, double r) {
        Shape circle = new Ellipse2D.Double(x - r, y - r, 2 * r, 2 * r);

        // drop shadow
        g.setColor(new Color(0, 0, 0, 60));
        g.fill(new Ellipse2D.Double(x - r + 2, y - r + 3, 2 * r, 2 * r));

        if (number == 0) {
            g.setColor(Color.WHITE);
            g.fill(circle);
        } else if (isStriped()) {
            g.setColor(Color.WHITE);
            g.fill(circle);
            Shape oldClip = g.getClip();
            g.clip(circle);
            g.setColor(color);
            g.fillRect((int) Math.floor(x - r), (int) Math.floor(y - r * 0.55),
                    (int) Math.ceil(2 * r) + 1, (int) Math.ceil(r * 1.1));
            g.setClip(oldClip);
        } else {
            g.setColor(color);
            g.fill(circle);
        }

        if (number != 0) {
            double nr = r * 0.48;
            g.setColor(Color.WHITE);
            g.fill(new Ellipse2D.Double(x - nr, y - nr, 2 * nr, 2 * nr));
            g.setColor(Color.BLACK);
            g.setFont(new Font(Font.SANS_SERIF, Font.BOLD, 8));
            FontMetrics fm = g.getFontMetrics();
            String s = String.valueOf(number);
            g.drawString(s, (float) (x - fm.stringWidth(s) / 2.0),
                    (float) (y + (fm.getAscent() - fm.getDescent()) / 2.0));
        }

        // outline and highlight
        g.setColor(new Color(0, 0, 0, 90));
        g.setStroke(new BasicStroke(1f));
        g.draw(circle);
        g.setColor(new Color(255, 255, 255, 140));
        g.fill(new Ellipse2D.Double(x - r * 0.55, y - r * 0.6, r * 0.5, r * 0.4));
    }
}
