package com.nightglass.pixelquestgame;

final class GameRules {
    static final float GRAVITY = 100, JUMP = -54;
    static float speed(int level) { return Math.min(34, 20 + (level - 1) * 2); }
    static float pitWidth(int level) { return Math.min(14, 10 + level); }
    static float spacing(int level) { return speed(level) * 2.35f; }
}
