package com.nightglass.pixelquestgame;

public class RulesCheck {
    public static void main(String[] args) {
        for (int level = 1; level <= 100; level++) {
            float y = 0, v = GameRules.JUMP, t = 0, clearanceTime = 0;
            do {
                v += GameRules.GRAVITY / 60;
                y += v / 60;
                if (y < -6) clearanceTime += 1f / 60;
                t += 1f / 60;
            } while (y < 0);
            if (GameRules.speed(level) * t < GameRules.pitWidth(level) + 3)
                throw new AssertionError("Pit cannot be cleared: " + level);
            // Seven-pixel obstacle + six-pixel collision box + two pixels of timing margin.
            if (GameRules.speed(level) * clearanceTime < 15)
                throw new AssertionError("Tap cannot clear obstacle: " + level);
            if (GameRules.spacing(level) / GameRules.speed(level) < t + 1)
                throw new AssertionError("Unsafe obstacle timing: " + level);
        }
        System.out.println("Jump clearance and recovery spacing passed for levels 1..100");
    }
}
