package com.nightglass.pixelquestgame;

import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.os.VibrationEffect;
import android.os.Vibrator;
import android.view.Choreographer;
import android.view.MotionEvent;
import android.view.View;
import java.util.ArrayList;
import java.util.Random;

final class GameView extends View implements Choreographer.FrameCallback {
    private final Paint paint = new Paint();
    private final Bitmap pixels = Bitmap.createBitmap(90, 90, Bitmap.Config.ARGB_8888);
    private final Canvas c = new Canvas(pixels);
    private final Random random = new Random();
    private final Vibrator vibrator;
    private final ArrayList<Thing> things = new ArrayList<>();
    private final ArrayList<Spark> sparks = new ArrayList<>();
    private boolean running, held;
    private long last;
    private double accumulator;
    private int state, hearts = 3, coins, level = 1, jumps, best;
    private float y = 59, vy, distance, spawn, invincible, banner, shake, squash, clock, holdTime;
    private static final int WHITE = 0xfffff4cd, GOLD = 0xffffdf38, PINK = 0xffff77bb;
    private static final String LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!:+-/";
    private static final String[] FONT = {
        "010101111101101","110101110101110","011100100100011","110101101101110",
        "111100110100111","111100110100100","011100101101011","101101111101101",
        "111010010010111","001001001101010","101101110101101","100100100100111",
        "101111111101101","101111111111101","010101101101010","110101110100100",
        "010101101111011","110101110101101","011100010001110","111010010010010",
        "101101101101111","101101101101010","101101111111101","101101010101101",
        "101101010010010","111001010100111","111101101101111","010110010010111",
        "110001111100111","110001010001110","101101111001001","111100110001110",
        "011100111101111","111001010010010","111101111101111","111101111001110",
        "010010010000010","000010000010000","000010111010000","000000111000000",
        "001001010100100"
    };
    private static final String[] HERO = {
        "..BBBBB..", ".BSSSSSB.", ".BSWSWSB.", ".BSSSSSB.", "..BBBBB..",
        "RRBBBBB..", "R.BBBBB..", "..BBBBB..", "..DD.DD..", "..DD.DD..", "..DD.DD.."
    };
    GameView(Context context) {
        super(context);
        paint.setAntiAlias(false); paint.setFilterBitmap(false); paint.setDither(false);
        vibrator = (Vibrator) context.getSystemService(Context.VIBRATOR_SERVICE);
        best = context.getSharedPreferences("quest", 0).getInt("best", 0);
        setContentDescription("Pixel Quest. Tap to start. Tap to jump, hold for height, tap again for double jump.");
        setFocusable(true);
    }
    void resume() {
        if (running) return;
        running = true; last = 0; accumulator = 0;
        Choreographer.getInstance().postFrameCallback(this);
    }
    void pause() {
        running = false; held = false; last = 0;
        Choreographer.getInstance().removeFrameCallback(this);
    }
    @Override public void doFrame(long nanos) {
        if (!running) return;
        if (last != 0) accumulator += Math.min(.1, (nanos - last) / 1e9);
        last = nanos;
        while (accumulator >= 1.0 / 60) { update(1f / 60); accumulator -= 1.0 / 60; }
        invalidate();
        Choreographer.getInstance().postFrameCallback(this);
    }
    private void start() {
        state = 1; hearts = 3; coins = 0; level = 1; jumps = 0;
        y = 59; vy = 0; distance = 0; spawn = 60; invincible = 0;
        banner = 0; shake = 0; things.clear(); sparks.clear(); held = false;
        setKeepScreenOn(true);
    }
    private void tick(int ms) {
        if (vibrator != null && vibrator.hasVibrator())
            vibrator.vibrate(VibrationEffect.createOneShot(ms, VibrationEffect.DEFAULT_AMPLITUDE));
    }
    @Override public boolean onTouchEvent(MotionEvent e) {
        if (e.getActionMasked() == MotionEvent.ACTION_DOWN) {
            if (state != 1) { start(); return true; }
            held = true; holdTime = 0;
            if (jumps < 2 && y < 71) {
                vy = GameRules.JUMP; jumps++; squash = .13f; tick(12);
            }
            return true;
        }
        if (e.getActionMasked() == MotionEvent.ACTION_UP || e.getActionMasked() == MotionEvent.ACTION_CANCEL) {
            held = false;
            if (e.getActionMasked() == MotionEvent.ACTION_UP) performClick();
        }
        return true;
    }
    @Override public boolean performClick() { super.performClick(); return true; }
    private int score() { return (int) (distance / 10) + coins * 5; }
    private void burst(float x, float yy, int color) {
        for (int i = 0; i < 8; i++) sparks.add(new Spark(x, yy, random.nextFloat()*28-14,
                -random.nextFloat()*22, color));
    }
    private void hit() {
        if (invincible > 0) return;
        hearts--; invincible = 1; shake = .22f; tick(35); burst(28, y+5, PINK);
        if (hearts == 0) {
            state = 2; held = false; best = Math.max(best, score());
            getContext().getSharedPreferences("quest", 0).edit().putInt("best", best).apply();
            setKeepScreenOn(false);
            announceForAccessibility("Game over. Score " + score() + ". Tap to play.");
        }
    }
    private void spawn() {
        int type = random.nextInt(level == 1 ? 3 : 4);
        float width = type == 3 ? GameRules.pitWidth(level) : 7;
        things.add(new Thing(100, type == 2 ? 49 : 64, width, type));
        for (int i = 0; i < 5; i++) {
            float x = 94 + i * (width + 12) / 4;
            float cy = 57 - (float) Math.sin(i * Math.PI / 4) * 10;
            things.add(new Thing(x, cy, 3, 4));
        }
        spawn = GameRules.spacing(level) + random.nextFloat() * 8;
    }
    private void update(float dt) {
        clock += dt;
        if (state != 1) return;
        float dx = GameRules.speed(level) * dt;
        distance += dx; spawn -= dx;
        if (spawn <= 0) spawn();
        invincible = Math.max(0, invincible-dt); banner = Math.max(0, banner-dt);
        shake = Math.max(0, shake-dt); squash = Math.max(0, squash-dt);
        holdTime += dt;
        vy += (held && holdTime < .24f && vy < 0 ? 48 : GameRules.GRAVITY) * dt;
        y += vy * dt;
        boolean pit = false;
        for (Thing t : things) {
            t.x -= dx;
            if (t.type == 3 && 29 > t.x+1 && 29 < t.x+t.width-1) pit = true;
        }
        if (y >= 59 && vy >= 0 && !pit) {
            if (jumps > 0 || y > 60) { burst(28,70,0xffc68a66); squash = .10f; }
            y = 59; vy = 0; jumps = 0;
        }
        if (y > 82) {
            hit();
            if (state != 1) return;
            y = 59; vy = GameRules.JUMP; jumps = 1;
            // A rescued knight gets a clear landing, even during the invincibility blink.
            for (Thing t : things) if (t.type == 3 && t.x < 36 && t.x+t.width > 20) t.x = -30;
        }
        for (int i = things.size()-1; i >= 0; i--) {
            Thing t = things.get(i);
            boolean overlap = 31 > t.x && 25 < t.x+t.width && y+10 > t.y && y+1 < t.y+(t.type==4?4:6);
            if (t.type == 4 && overlap) {
                coins++; tick(7); burst(t.x,t.y,GOLD); things.remove(i);
                if (coins % 10 == 0) { level++; banner = 1.5f; }
            } else if (t.type < 3 && overlap) hit();
            else if (t.x+t.width < -4) things.remove(i);
            if (state != 1) return;
        }
        for (int i = sparks.size()-1; i >= 0; i--) {
            Spark s = sparks.get(i); s.life -= dt; s.x += s.vx*dt; s.y += s.vy*dt; s.vy += 55*dt;
            if (s.life <= 0) sparks.remove(i);
        }
    }
    private void rect(float x,float yy,float w,float h,int color) {
        paint.setColor(color); c.drawRect((int)x,(int)yy,(int)x+(int)w,(int)yy+(int)h,paint);
    }
    private void text(String s,int x,int yy,int color,int scale) {
        for (int n=0;n<s.length();n++) {
            int index=LETTERS.indexOf(s.charAt(n)); if(index<0) continue;
            String bits=FONT[index];
            for(int i=0;i<15;i++) if(bits.charAt(i)=='1') rect(x+n*4*scale+(i%3)*scale,yy+(i/3)*scale,scale,scale,color);
        }
    }
    private void center(String s,int yy,int color,int scale) { text(s,(90-(s.length()*4-1)*scale)/2,yy,color,scale); }
    private void heart(int x,int yy,boolean full) {
        String[] rows={"0110110","1111111","1111111","0111110","0011100","0001000"};
        for(int j=0;j<rows.length;j++) for(int i=0;i<7;i++) if(rows[j].charAt(i)=='1')
            rect(x+i,yy+j,1,1,full?PINK:0xff533952);
    }
    private void hero() {
        if(invincible>0 && ((int)(invincible*12))%2==0) return;
        int yy=(int)y;
        c.save();
        if(squash>0) { c.translate(0,yy+11); c.scale(1,.85f); c.translate(0,-yy-11); }
        for(int j=0;j<HERO.length;j++) for(int i=0;i<9;i++) {
            char p=HERO[j].charAt(i); if(p=='.') continue;
            int color=p=='B'?0xff345bd3:p=='S'?0xffffcd9d:p=='W'?0xff11102d:p=='R'?0xffff5471:0xff171632;
            rect(24+i,yy+j,1,1,color);
        }
        if(jumps==0 && state==1 && ((int)(distance/3))%2==0) rect(29,yy+10,3,1,0xff9faaf8);
        c.restore();
    }
    @Override protected void onDraw(Canvas screen) {
        int phase=(level-1)%3;
        int[] tops={0xff30265e,0xff402557,0xff100c30};
        int[] lows={0xffa76e9c,0xffed947d,0xff423080};
        for(int j=0;j<90;j++) {
            float f=Math.min(1,j/65f); int a=tops[phase], b=lows[phase];
            int color=Color.rgb((int)(Color.red(a)*(1-f)+Color.red(b)*f),(int)(Color.green(a)*(1-f)+Color.green(b)*f),(int)(Color.blue(a)*(1-f)+Color.blue(b)*f));
            rect(0,j,90,1,color);
        }
        for(int i=0;i<24;i++) rect((i*31+7)%90,(i*17+3)%45,1,1,i%3==0?0xffb1a5d3:WHITE);
        rect(69,17,8,8,WHITE); rect(72,15,7,8,tops[phase]);
        for(int i=0;i<3;i++) {
            int x=(int)((i*37-distance*.12f)%118); if(x< -20)x+=118;
            rect(x,32+i*5,15,2,0xffaf9ac4); rect(x+3,30+i*5,7,2,0xffaf9ac4);
        }
        c.save();
        if(shake>0)c.translate(random.nextInt(3)-1,random.nextInt(3)-1);
        for(int i=-1;i<6;i++) {
            int x=(int)(i*24-(distance*.25f)%24);
            rect(x,58,24,12,0xff303e7c); rect(x+4,54,17,6,0xff303e7c); rect(x+9,51,8,4,0xff303e7c);
            rect(x-8,65,27,5,0xff286276); rect(x-2,62,16,4,0xff286276);
        }
        // Start at x=74 and wrap off the right edge so the castle scrolls in instead of popping in mid-screen.
        int castle=90-(int)((distance*.07f+16)%125);
        rect(castle,53,14,17,0xff674535); rect(castle,52,3,4,0xff674535); rect(castle+6,52,3,4,0xff674535); rect(castle+12,52,3,4,0xff674535);
        rect(castle+5,63,4,7,0xff18142e); rect(castle+3,58,2,3,0xff15152f); rect(castle+10,58,2,3,0xff15152f);
        rect(0,70,90,3,0xff4bc775); rect(0,73,90,17,0xff784c38);
        for(int row=0;row<3;row++) for(int i=-1;i<10;i++) {
            int x=(int)(i*12-(distance%12)+(row%2)*6);
            rect(x,75+row*6,11,5,0xff99664b);
        }
        for(Thing t:things) {
            int x=(int)t.x, yy=(int)t.y;
            if(t.type==3) { rect(x,70,t.width,20,0xff100d29); rect(x,70,1,3,0xffc59a67); rect(x+t.width-1,70,1,3,0xffc59a67); }
            if(t.type==0) { rect(x,66,7,4,0xff72de80); rect(x+1,64,5,3,0xff72de80); rect(x+1,66,1,1,0xff132340);rect(x+5,66,1,1,0xff132340); }
            if(t.type==1) for(int i=0;i<2;i++) { rect(x+i*4,68,3,2,WHITE);rect(x+1+i*4,65,1,3,WHITE); }
            if(t.type==2) { int flap=((int)(clock*8))%2;rect(x+2,yy+2,3,4,0xff17132e);rect(x-2,yy+flap*3,4,2,0xffa27bdf);rect(x+5,yy+flap*3,4,2,0xffa27bdf);rect(x+3,yy+2,1,1,PINK); }
            if(t.type==4) {rect(x,yy+1,3,3,GOLD);rect(x+1,yy,1,5,GOLD);rect(x+1,yy+1,1,2,WHITE);}
        }
        if(state==1) hero();
        for(Spark s:sparks)rect(s.x,s.y,1,1,s.color);
        c.restore();
        if(state==1) {
            String scoreText = ""+score();
            center(scoreText,10,GOLD,scoreText.length()<6?2:1);
            for(int i=0;i<3;i++)heart(32+i*10,21,i<hearts);
            center("C "+coins+"  L "+level,31,WHITE,1);
            if(banner>0) {rect(8,39,74,15,0xff191334);center("LEVEL UP!",42,GOLD,2);}
        } else {
            rect(9,24,72,33,0xff181231);
            if(state==0) {
                center("PIXEL",27,GOLD,2);center("QUEST",39,GOLD,2);
                center("TAP TO START",55,WHITE,1);
                center("HOLD FOR HEIGHT",63,WHITE,1);
                center("TAP TWICE TO FLY",72,WHITE,1);
            } else {
                center("GAME OVER",27,PINK,2);
                center("SCORE "+score(),41,WHITE,1);center("BEST "+best,49,GOLD,1);
                center("TAP TO PLAY",58,WHITE,1);
            }
        }
        screen.drawColor(Color.BLACK);
        float scale=Math.min(5f,Math.min(getWidth(),getHeight())/90f);
        screen.save(); screen.translate((getWidth()-90*scale)/2,(getHeight()-90*scale)/2);
        screen.scale(scale,scale); screen.drawBitmap(pixels,0,0,paint);screen.restore();
    }
    private static final class Thing {
        float x,y,width; final int type;
        Thing(float x,float y,float width,int type){this.x=x;this.y=y;this.width=width;this.type=type;}
    }
    private static final class Spark {
        float x,y,vx,vy,life=.45f; final int color;
        Spark(float x,float y,float vx,float vy,int color){this.x=x;this.y=y;this.vx=vx;this.vy=vy;this.color=color;}
    }
}
