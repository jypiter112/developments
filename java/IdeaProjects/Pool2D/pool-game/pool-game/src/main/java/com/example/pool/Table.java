package com.example.pool;

import java.util.List;

/**
 * The playing surface: dimensions, pockets, cushions and the physics step.
 * Coordinates are in "playfield space": (0,0) is the top-left corner of the cloth.
 */
public class Table {
    public static final double WIDTH = 800;
    public static final double HEIGHT = 400;
    public static final double BALL_RADIUS = 11;
    public static final double POCKET_RADIUS = 22;

    // Physics tuning
    private static final double FRICTION_CONSTANT = 30;   // px/s^2, constant rolling resistance
    private static final double FRICTION_LINEAR = 0.35;   // 1/s, speed-proportional drag
    private static final double MIN_SPEED = 6;            // below this a ball stops (px/s)
    private static final double CUSHION_RESTITUTION = 0.78;
    private static final double BALL_RESTITUTION = 0.96;

    public final double[][] pockets = {
            {0, 0}, {WIDTH / 2, -4}, {WIDTH, 0},
            {0, HEIGHT}, {WIDTH / 2, HEIGHT + 4}, {WIDTH, HEIGHT}
    };

    public double headSpotX() { return WIDTH * 0.25; }
    public double footSpotX() { return WIDTH * 0.75; }
    public double centerY()   { return HEIGHT / 2; }

    /** Advances all balls by dt seconds. */
    public void step(List<Ball> balls, double dt) {
        for (Ball b : balls) {
            if (b.pocketed) continue;

            applyFriction(b, dt);
            b.x += b.vx * dt;
            b.y += b.vy * dt;

            if (inPocket(b)) {
                b.pocketed = true;
                b.vx = 0;
                b.vy = 0;
                continue;
            }
            bounceOffCushions(b);
        }
        collideBalls(balls);
    }

    private void applyFriction(Ball b, double dt) {
        double speed = b.speed();
        if (speed == 0) return;
        double newSpeed = speed - (FRICTION_CONSTANT + FRICTION_LINEAR * speed) * dt;
        if (newSpeed < MIN_SPEED) {
            b.vx = 0;
            b.vy = 0;
        } else {
            double k = newSpeed / speed;
            b.vx *= k;
            b.vy *= k;
        }
    }

    private boolean inPocket(Ball b) {
        for (double[] p : pockets) {
            if (Math.hypot(b.x - p[0], b.y - p[1]) < POCKET_RADIUS) return true;
        }
        return false;
    }

    private void bounceOffCushions(Ball b) {
        double r = BALL_RADIUS;
        if (b.x < r) {
            b.x = r;
            b.vx = Math.abs(b.vx) * CUSHION_RESTITUTION;
        } else if (b.x > WIDTH - r) {
            b.x = WIDTH - r;
            b.vx = -Math.abs(b.vx) * CUSHION_RESTITUTION;
        }
        if (b.y < r) {
            b.y = r;
            b.vy = Math.abs(b.vy) * CUSHION_RESTITUTION;
        } else if (b.y > HEIGHT - r) {
            b.y = HEIGHT - r;
            b.vy = -Math.abs(b.vy) * CUSHION_RESTITUTION;
        }
    }

    private void collideBalls(List<Ball> balls) {
        double minDist = 2 * BALL_RADIUS;
        for (int i = 0; i < balls.size(); i++) {
            Ball a = balls.get(i);
            if (a.pocketed) continue;
            for (int j = i + 1; j < balls.size(); j++) {
                Ball b = balls.get(j);
                if (b.pocketed) continue;

                double dx = b.x - a.x;
                double dy = b.y - a.y;
                double d2 = dx * dx + dy * dy;
                if (d2 >= minDist * minDist || d2 == 0) continue;

                double dist = Math.sqrt(d2);
                double nx = dx / dist;
                double ny = dy / dist;

                // separate overlapping balls
                double overlap = (minDist - dist) / 2;
                a.x -= nx * overlap;
                a.y -= ny * overlap;
                b.x += nx * overlap;
                b.y += ny * overlap;

                // equal-mass impulse along the collision normal
                double approach = (a.vx - b.vx) * nx + (a.vy - b.vy) * ny;
                if (approach > 0) {
                    double impulse = (1 + BALL_RESTITUTION) / 2 * approach;
                    a.vx -= impulse * nx;
                    a.vy -= impulse * ny;
                    b.vx += impulse * nx;
                    b.vy += impulse * ny;
                }
            }
        }
    }
}
