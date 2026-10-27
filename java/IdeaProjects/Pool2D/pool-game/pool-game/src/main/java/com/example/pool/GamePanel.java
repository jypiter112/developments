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

/**
 * Renders the table and runs the game loop.
 *
 * Controls: move the mouse to aim, HOLD space to charge the shot, RELEASE to shoot.
 * Shot power is proportional to how long space was held (up to CHARGE_SECONDS).
 */
public class GamePanel extends JPanel {
    private static final double RAIL = 50;
    private static final int HUD_HEIGHT = 56;

    private static final double CHARGE_SECONDS = 1.0;  // hold time for full power
    private static final double MAX_SHOT_SPEED = 1400; // px/s at full power
    private static final double MIN_POWER = 0.03;
    private static final int SUBSTEPS = 8;

    private final Table table = new Table();
    private final List<Ball> balls = new ArrayList<>();
    private Ball cueBall;

    private double mouseX, mouseY; // in playfield coordinates
    private boolean charging;
    private long chargeStartNanos;
    private double power;

    private long lastNanos;
    private final Timer timer;
    GameSpecials gameSpecials;

    public double[] getTableDimensions(){ return new double[]{ Table.WIDTH, Table.HEIGHT}; }

    public GamePanel() {
        this.gameSpecials = new GameSpecials();
        setPreferredSize(new Dimension((int) (Table.WIDTH + 2 * RAIL),
                (int) (Table.HEIGHT + 2 * RAIL) + HUD_HEIGHT));
        setBackground(new Color(30, 30, 34));
        setFocusable(true);

        rackBalls();

        addMouseMotionListener(new MouseAdapter() {
            @Override
            public void mouseMoved(MouseEvent e) {
                updateMouse(e);
            }

            @Override
            public void mouseDragged(MouseEvent e) {
                updateMouse(e);
            }
        });

        addKeyListener(new KeyAdapter() {
            @Override
            public void keyPressed(KeyEvent e) {
                // key auto-repeat fires keyPressed again, so ignore it while already charging
                if (e.getKeyCode() == KeyEvent.VK_SPACE && !charging && canShoot()) {
                    charging = true;
                    chargeStartNanos = System.nanoTime();
                    power = 0;
                }
                // tigerMoveLogic
                if(e.getKeyCode() == KeyEvent.VK_1 && !gameSpecials.isTigerMoveActive()) {
                    gameSpecials.setTigerMove(true);
                    gameSpecials.setTigerMoveStartnanos(System.nanoTime());
                }
            }

            @Override
            public void keyReleased(KeyEvent e) {
                if (e.getKeyCode() == KeyEvent.VK_SPACE && charging) {
                    charging = false;
                    shoot();
                }
            }
        });

        timer = new Timer(16, e -> tick());
    }

    public void start() {
        lastNanos = System.nanoTime();
        timer.start();
    }

    private void updateMouse(MouseEvent e) {
        mouseX = e.getX() - RAIL;
        mouseY = e.getY() - RAIL;
    }

    // ---------------------------------------------------------------- setup

    private void rackBalls() {
        balls.clear();

        cueBall = new Ball(0, Color.WHITE, table.headSpotX(), table.centerY());
        balls.add(cueBall);

        Color[] colors = {
                null,
                new Color(245, 200, 30),  // 1 yellow
                new Color(30, 70, 190),   // 2 blue
                new Color(210, 40, 40),   // 3 red
                new Color(110, 40, 150),  // 4 purple
                new Color(240, 120, 20),  // 5 orange
                new Color(20, 130, 60),   // 6 green
                new Color(120, 30, 40),   // 7 maroon
                new Color(20, 20, 20)     // 8 black
        };
        int[] order = {1, 9, 2, 10, 8, 3, 11, 4, 12, 5, 13, 6, 14, 7, 15};

        double r = Table.BALL_RADIUS;
        double colStep = 2 * r * Math.cos(Math.toRadians(30)) + 0.5;
        double rowStep = 2 * r + 0.2;
        int idx = 0;
        for (int col = 0; col < 5; col++) {
            for (int row = 0; row <= col; row++) {
                int n = order[idx++];
                Color c = n <= 8 ? colors[n] : colors[n - 8];
                double x = table.footSpotX() + col * colStep;
                double y = table.centerY() + (row - col / 2.0) * rowStep;
                balls.add(new Ball(n, c, x, y));
            }
        }
    }
    // ---------------------------------------------------------------- game logic

    private boolean allStopped() {
        for (Ball b : balls) {
            if (b.isMoving()) return false;
        }
        return true;
    }

    private boolean canShoot() {
        return allStopped() && !cueBall.pocketed;
    }

    private void tick() {
        long now = System.nanoTime();
        double dt = Math.min((now - lastNanos) / 1e9, 0.05);
        lastNanos = now;

        for (int i = 0; i < SUBSTEPS; i++) {
            table.step(balls, dt / SUBSTEPS);
        }

        if (cueBall.pocketed) {
            respawnCueBall();
        }

        if (charging) {
            double held = (now - chargeStartNanos) / 1e9;
            power = Math.min(1.0, held / CHARGE_SECONDS);
        }

        // update tigermove bs
        if(gameSpecials.isTigerMoveActive()){
            double tigerElapsed = (now - gameSpecials.getTigerMoveStartnanos()) / 1e9;
            // set to false if time elapsed
            if(tigerElapsed >= GameSpecials.TIGER_DISPLAY_TIME){
                gameSpecials.setTigerMove(false);
                // do tiger move
                destroyAllBalls();
            }
        }

        repaint();
    }

    /** Fires the cue ball toward the mouse with a speed set by how long space was held. */
    private void shoot() {
        if (!canShoot()) {
            power = 0;
            return;
        }
        if (power < MIN_POWER) {
            power = 0;
            return;
        }
        double angle = aimAngle();
        double speed = power * MAX_SHOT_SPEED;
        cueBall.vx = Math.cos(angle) * speed;
        cueBall.vy = Math.sin(angle) * speed;
        power = 0;
    }
    private void destroyAllBalls() {
        charging = false;   // cancel any shot being charged
        power = 0;
        balls.removeIf(b -> b != cueBall);   // delete every object ball, keep the cue ball
    }

    private void respawnCueBall() {
        cueBall.pocketed = false;
        cueBall.vx = 0;
        cueBall.vy = 0;
        cueBall.x = table.headSpotX();
        cueBall.y = table.centerY();
        // slide back if another ball is sitting on the spot
        boolean clear;
        do {
            clear = true;
            for (Ball b : balls) {
                if (b == cueBall || b.pocketed) continue;
                if (Math.hypot(b.x - cueBall.x, b.y - cueBall.y) < 2 * Table.BALL_RADIUS + 1) {
                    cueBall.x -= Table.BALL_RADIUS;
                    clear = false;
                    break;
                }
            }
        } while (!clear && cueBall.x > Table.BALL_RADIUS);
    }

    private double aimAngle() {
        return Math.atan2(mouseY - cueBall.y, mouseX - cueBall.x);
    }

    // ---------------------------------------------------------------- rendering

    @Override
    protected void paintComponent(Graphics g0) {
        super.paintComponent(g0);
        Graphics2D g = (Graphics2D) g0.create();
        g.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
        g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING, RenderingHints.VALUE_TEXT_ANTIALIAS_ON);

        drawTable(g);

        g.translate(RAIL, RAIL);
        drawPockets(g);
        for (Ball b : balls) {
            if (!b.pocketed) b.draw(g, Table.BALL_RADIUS);
        }
        if (canShoot()) {
            drawAimGuide(g);
            drawCue(g);
        }
        g.translate(-RAIL, -RAIL);

        drawHud(g);

        if(gameSpecials.isTigerMoveActive()) gameSpecials.drawTigerMove(g);

        g.dispose();
    }
    private void drawTable(Graphics2D g) {
        int w = (int) (Table.WIDTH + 2 * RAIL);
        int h = (int) (Table.HEIGHT + 2 * RAIL);

        g.setColor(new Color(92, 54, 28));
        g.fillRoundRect(0, 0, w, h, 36, 36);
        g.setColor(new Color(60, 34, 16));
        g.setStroke(new BasicStroke(3f));
        g.drawRoundRect(1, 1, w - 3, h - 3, 36, 36);

        g.setColor(new Color(22, 112, 70));
        g.fillRect((int) RAIL, (int) RAIL, (int) Table.WIDTH, (int) Table.HEIGHT);

        // cushion edge
        g.setColor(new Color(14, 80, 50));
        g.setStroke(new BasicStroke(4f));
        g.drawRect((int) RAIL, (int) RAIL, (int) Table.WIDTH, (int) Table.HEIGHT);

        // head string and spots
        g.translate(RAIL, RAIL);
        g.setColor(new Color(255, 255, 255, 40));
        g.setStroke(new BasicStroke(1f));
        g.draw(new Line2D.Double(table.headSpotX(), 0, table.headSpotX(), Table.HEIGHT));
        g.fill(new Ellipse2D.Double(table.headSpotX() - 2, table.centerY() - 2, 4, 4));
        g.fill(new Ellipse2D.Double(table.footSpotX() - 2, table.centerY() - 2, 4, 4));
        g.translate(-RAIL, -RAIL);
    }

    private void drawPockets(Graphics2D g) {
        g.setColor(new Color(10, 10, 10));
        double pr = Table.POCKET_RADIUS;
        for (double[] p : table.pockets) {
            g.fill(new Ellipse2D.Double(p[0] - pr, p[1] - pr, 2 * pr, 2 * pr));
        }
    }

    /** Dotted aim line plus a ghost ball where the cue ball would first make contact. */
    private void drawAimGuide(Graphics2D g) {
        double angle = aimAngle();
        double dx = Math.cos(angle);
        double dy = Math.sin(angle);
        double r = Table.BALL_RADIUS;

        // distance to the cushions
        double tx = dx > 0 ? (Table.WIDTH - r - cueBall.x) / dx
                : dx < 0 ? (r - cueBall.x) / dx : Double.MAX_VALUE;
        double ty = dy > 0 ? (Table.HEIGHT - r - cueBall.y) / dy
                : dy < 0 ? (r - cueBall.y) / dy : Double.MAX_VALUE;
        double best = Math.min(tx, ty);

        // nearest ball along the ray
        for (Ball b : balls) {
            if (b == cueBall || b.pocketed) continue;
            double fx = b.x - cueBall.x;
            double fy = b.y - cueBall.y;
            double proj = fx * dx + fy * dy;
            if (proj <= 0) continue;
            double perp2 = fx * fx + fy * fy - proj * proj;
            double reach = 2 * r;
            if (perp2 > reach * reach) continue;
            double t = proj - Math.sqrt(reach * reach - perp2);
            if (t < best) best = t;
        }

        double ex = cueBall.x + dx * best;
        double ey = cueBall.y + dy * best;

        g.setColor(new Color(255, 255, 255, 150));
        g.setStroke(new BasicStroke(1.2f, BasicStroke.CAP_ROUND, BasicStroke.JOIN_ROUND,
                10f, new float[]{4f, 6f}, 0f));
        g.draw(new Line2D.Double(cueBall.x, cueBall.y, ex, ey));
        g.setStroke(new BasicStroke(1.2f));
        g.draw(new Ellipse2D.Double(ex - r, ey - r, 2 * r, 2 * r));

        drawPrediction(g);
    }

    /** The cue stick, pulled back further the longer space has been held. */
    private void drawCue(Graphics2D g) {
        double angle = aimAngle();
        double dx = Math.cos(angle);
        double dy = Math.sin(angle);

        double pullBack = 6 + power * 90;
        double startDist = Table.BALL_RADIUS + pullBack;
        double length = 260;

        double x1 = cueBall.x - dx * startDist;
        double y1 = cueBall.y - dy * startDist;
        double x2 = cueBall.x - dx * (startDist + length);
        double y2 = cueBall.y - dy * (startDist + length);

        g.setStroke(new BasicStroke(6f, BasicStroke.CAP_ROUND, BasicStroke.JOIN_ROUND));
        g.setColor(new Color(205, 160, 100));
        g.draw(new Line2D.Double(x1, y1, x2, y2));

        // darker butt end
        g.setColor(new Color(50, 30, 20));
        g.setStroke(new BasicStroke(8f, BasicStroke.CAP_ROUND, BasicStroke.JOIN_ROUND));
        g.draw(new Line2D.Double(x2 + dx * 60, y2 + dy * 60, x2, y2));

        // tip
        g.setColor(new Color(90, 150, 200));
        g.setStroke(new BasicStroke(6f, BasicStroke.CAP_BUTT, BasicStroke.JOIN_ROUND));
        g.draw(new Line2D.Double(x1, y1, x1 - dx * 5, y1 - dy * 5));
    }
    /** Runs the shot on copies of the balls and returns the cue ball's path. */
    private List<double[]> predictPath(double speed, double maxSeconds) {
        List<Ball> sim = new ArrayList<>();
        Ball simCue = null;
        for (Ball b : balls) {
            Ball c = new Ball(b.number, b.color, b.x, b.y);
            c.pocketed = b.pocketed;
            sim.add(c);
            if (b == cueBall) simCue = c;
        }

        double angle = aimAngle();
        simCue.vx = Math.cos(angle) * speed;
        simCue.vy = Math.sin(angle) * speed;

        List<double[]> path = new ArrayList<>();
        path.add(new double[]{simCue.x, simCue.y});

        double dt = 1.0 / 60;
        int frames = (int) (maxSeconds / dt);
        for (int i = 0; i < frames && simCue.isMoving() && !simCue.pocketed; i++) {
            for (int s = 0; s < SUBSTEPS; s++) {
                table.step(sim, dt / SUBSTEPS);
            }
            path.add(new double[]{simCue.x, simCue.y});
        }
        return path;
    }
    private void drawPrediction(Graphics2D g) {
        // while charging, preview the real shot; otherwise show a medium-power preview
        double speed = (charging ? Math.max(power, 0.1) : 0.5) * MAX_SHOT_SPEED;
        List<double[]> path = predictPath(speed, 4.0);

        java.awt.geom.Path2D line = new java.awt.geom.Path2D.Double();
        line.moveTo(path.get(0)[0], path.get(0)[1]);
        for (double[] p : path) line.lineTo(p[0], p[1]);

        g.setColor(new Color(255, 255, 255, 150));
        g.setStroke(new BasicStroke(1.2f, BasicStroke.CAP_ROUND, BasicStroke.JOIN_ROUND,
                10f, new float[]{4f, 6f}, 0f));
        g.draw(line);

        double[] end = path.get(path.size() - 1);
        double r = Table.BALL_RADIUS;
        g.setStroke(new BasicStroke(1.2f));
        g.draw(new Ellipse2D.Double(end[0] - r, end[1] - r, 2 * r, 2 * r));
    }
    private void drawHud(Graphics2D g) {
        int top = (int) (Table.HEIGHT + 2 * RAIL);
        int barX = 20, barY = top + 14, barW = 260, barH = 16;

        g.setColor(new Color(60, 60, 66));
        g.fillRoundRect(barX, barY, barW, barH, 8, 8);
        if (power > 0) {
            float hue = (float) (0.33 * (1 - power)); // green -> red
            g.setColor(Color.getHSBColor(hue, 0.85f, 0.95f));
            g.fillRoundRect(barX, barY, (int) (barW * power), barH, 8, 8);
        }
        g.setColor(new Color(150, 150, 156));
        g.setStroke(new BasicStroke(1f));
        g.drawRoundRect(barX, barY, barW, barH, 8, 8);

        g.setFont(new Font(Font.SANS_SERIF, Font.PLAIN, 12));
        g.setColor(new Color(210, 210, 214));
        g.drawString(String.format("Power: %d%%", (int) Math.round(power * 100)), barX + barW + 12, barY + 13);
        g.drawString("Aim with the mouse. Hold SPACE to charge, release to shoot.", barX, barY + 38);
    }
}
