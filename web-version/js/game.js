/* =========================================================
   PONG — MODERN EDITION (Browser build)
   Ported from the Python/pygame-ce version — same structure,
   same states, same feel. Pure HTML5 Canvas + JS, no deps.
   ========================================================= */

// ---------- Settings ----------
const W = 900, H = 600, FPS = 60;
const COLOR_BG = '#121218';
const COLOR_FG = '#ebebf5';
const COLOR_ACCENT = '#5ac8fa';
const COLOR_MUTED = '#6e6e7d';
const COLOR_WARN = '#fa6e6e';

const PADDLE_W = 14, PADDLE_H = 100, PADDLE_SPEED = 7, PADDLE_MARGIN = 40;
const BALL_R = 9, BALL_START_SPEED = 6.0, BALL_SPEEDUP = 1.05, BALL_MAX_SPEED = 16.0, TRAIL_LEN = 10;
const WINNING_SCORE = 10;
const COUNTDOWN_SECONDS = 3;
const SHAKE_DURATION_MS = 220, SHAKE_MAGNITUDE = 8;

const AI_DIFFICULTIES = {
  EASY:   { speedMult: 0.55, reactionMs: 220, errorMargin: 55 },
  NORMAL: { speedMult: 0.75, reactionMs: 120, errorMargin: 28 },
  HARD:   { speedMult: 0.95, reactionMs: 40,  errorMargin: 10 },
};

const MODE_SINGLE = 'SINGLE', MODE_MULTI = 'MULTI';

const STATE = {
  MENU:'MENU', MODE_SELECT:'MODE_SELECT', DIFFICULTY_SELECT:'DIFFICULTY_SELECT',
  COUNTDOWN:'COUNTDOWN', PLAYING:'PLAYING', PAUSED:'PAUSED', GAME_OVER:'GAME_OVER',
};

// ---------- Audio (Web Audio API, procedural — no sound files needed) ----------
class Sfx {
  constructor(){
    this.ctx = null;
    this.enabled = true;
  }
  ensureCtx(){
    if (!this.ctx) this.ctx = new (window.AudioContext || window.webkitAudioContext)();
    if (this.ctx.state === 'suspended') this.ctx.resume();
  }
  tone(freq, dur, vol=0.3, type='sine'){
    if (!this.enabled) return;
    this.ensureCtx();
    const t0 = this.ctx.currentTime;
    const osc = this.ctx.createOscillator();
    const gain = this.ctx.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(freq, t0);
    gain.gain.setValueAtTime(0, t0);
    gain.gain.linearRampToValueAtTime(vol, t0 + dur*0.1);
    gain.gain.linearRampToValueAtTime(0, t0 + dur);
    osc.connect(gain).connect(this.ctx.destination);
    osc.start(t0);
    osc.stop(t0 + dur + 0.02);
  }
  sweep(fStart, fEnd, dur, vol=0.3){
    if (!this.enabled) return;
    this.ensureCtx();
    const t0 = this.ctx.currentTime;
    const osc = this.ctx.createOscillator();
    const gain = this.ctx.createGain();
    osc.type = 'sine';
    osc.frequency.setValueAtTime(fStart, t0);
    osc.frequency.linearRampToValueAtTime(fEnd, t0 + dur);
    gain.gain.setValueAtTime(0, t0);
    gain.gain.linearRampToValueAtTime(vol, t0 + dur*0.15);
    gain.gain.linearRampToValueAtTime(0, t0 + dur);
    osc.connect(gain).connect(this.ctx.destination);
    osc.start(t0);
    osc.stop(t0 + dur + 0.02);
  }
  hit(){ this.tone(440, 0.06, 0.35, 'square'); }
  wall(){ this.tone(300, 0.05, 0.28, 'square'); }
  score(){ this.tone(200, 0.35, 0.32, 'sine'); }
  menuMove(){ this.tone(600, 0.04, 0.2, 'sine'); }
  menuSelect(){ this.tone(800, 0.08, 0.3, 'square'); }
  win(){ this.sweep(400, 900, 0.6, 0.3); }
  countdown(){ this.tone(500, 0.12, 0.28, 'sine'); }
}
const sfx = new Sfx();

// ---------- Helpers ----------
function clamp(v, a, b){ return Math.max(a, Math.min(v, b)); }
function drawText(ctx, text, size, x, y, color=COLOR_FG, bold=false, align='center'){
  ctx.fillStyle = color;
  ctx.font = `${bold?'700':'500'} ${size}px 'JetBrains Mono', monospace`;
  ctx.textAlign = align;
  ctx.textBaseline = 'middle';
  ctx.fillText(text, x, y);
}

// ---------- Paddle ----------
class Paddle {
  constructor(x, y, speed=PADDLE_SPEED, color=COLOR_FG){
    this.x = x; this.y = y; this.w = PADDLE_W; this.h = PADDLE_H;
    this.speed = speed; this.color = color; this.dir = 0;
  }
  move(dir){ this.dir = clamp(dir, -1, 1); }
  update(){
    this.y += this.dir * this.speed;
    this.y = clamp(this.y, 0, H - this.h);
  }
  get centerY(){ return this.y + this.h/2; }
  draw(ctx){
    ctx.fillStyle = this.color;
    roundRect(ctx, this.x, this.y, this.w, this.h, 4);
    ctx.fill();
  }
}
function roundRect(ctx, x, y, w, h, r){
  ctx.beginPath();
  ctx.moveTo(x+r, y);
  ctx.arcTo(x+w, y, x+w, y+h, r);
  ctx.arcTo(x+w, y+h, x, y+h, r);
  ctx.arcTo(x, y+h, x, y, r);
  ctx.arcTo(x, y, x+w, y, r);
  ctx.closePath();
}

// ---------- Ball ----------
class Ball {
  constructor(){ this.trail = []; this.reset(Math.random()<0.5?-1:1); }
  reset(direction=1){
    this.x = W/2; this.y = H/2;
    this.speed = BALL_START_SPEED;
    this.trail = [];
    const angle = (Math.random()*70 - 35) * Math.PI/180;
    this.vx = Math.cos(angle) * this.speed * direction;
    this.vy = Math.sin(angle) * this.speed;
  }
  move(){
    this.trail.push([this.x, this.y]);
    if (this.trail.length > TRAIL_LEN) this.trail.shift();
    this.x += this.vx; this.y += this.vy;
  }
  bounceWall(){
    if (this.y - BALL_R <= 0){ this.y = BALL_R; this.vy *= -1; return true; }
    if (this.y + BALL_R >= H){ this.y = H - BALL_R; this.vy *= -1; return true; }
    return false;
  }
  bouncePaddle(paddle){
    let rel = (this.y - paddle.centerY) / (paddle.h/2);
    rel = clamp(rel, -1, 1);
    const bounceAngle = rel * (60 * Math.PI/180);
    const direction = this.vx < 0 ? 1 : -1;
    this.speed = Math.min(this.speed * BALL_SPEEDUP, BALL_MAX_SPEED);
    this.vx = Math.cos(bounceAngle) * this.speed * direction;
    this.vy = Math.sin(bounceAngle) * this.speed;
  }
  rect(){ return { x: this.x-BALL_R, y: this.y-BALL_R, w: BALL_R*2, h: BALL_R*2 }; }
  draw(ctx){
    const n = this.trail.length;
    this.trail.forEach(([tx,ty], i)=>{
      const fade = (i+1)/(n+1);
      const r = Math.max(1, BALL_R*fade*0.8);
      ctx.globalAlpha = fade*0.5;
      ctx.fillStyle = COLOR_FG;
      ctx.beginPath(); ctx.arc(tx, ty, r, 0, Math.PI*2); ctx.fill();
    });
    ctx.globalAlpha = 1;
    ctx.fillStyle = COLOR_FG;
    ctx.beginPath(); ctx.arc(this.x, this.y, BALL_R, 0, Math.PI*2); ctx.fill();
  }
}

// ---------- AI ----------
class AI {
  constructor(paddle, difficulty='NORMAL'){
    this.paddle = paddle;
    this.setDifficulty(difficulty);
    this.targetY = paddle.centerY;
    this.reactionTimer = 0;
  }
  setDifficulty(difficulty){
    this.difficulty = difficulty;
    const s = AI_DIFFICULTIES[difficulty];
    this.reactionMs = s.reactionMs;
    this.errorMargin = s.errorMargin;
    this.paddle.speed = PADDLE_SPEED * s.speedMult;
  }
  update(ball, dtMs){
    this.reactionTimer += dtMs;
    if (this.reactionTimer >= this.reactionMs){
      this.reactionTimer = 0;
      const error = (Math.random()*2 - 1) * this.errorMargin;
      this.targetY = ball.y + error;
    }
    if (this.paddle.centerY < this.targetY - 5) this.paddle.move(1);
    else if (this.paddle.centerY > this.targetY + 5) this.paddle.move(-1);
    else this.paddle.move(0);
  }
}

// ---------- Score ----------
class Score {
  constructor(label, x){ this.label = label; this.x = x; this.value = 0; }
  add(){ this.value++; }
  reset(){ this.value = 0; }
  draw(ctx){
    drawText(ctx, String(this.value), 48, this.x, 60, COLOR_FG, true);
    drawText(ctx, this.label, 16, this.x, 92, COLOR_MUTED, false);
  }
}

// ---------- Menu ----------
class Menu {
  constructor(title, options){
    this.title = title; this.options = options; this.selected = 0;
  }
  handleKey(key){
    if (key === 'up'){ this.selected = (this.selected - 1 + this.options.length) % this.options.length; sfx.menuMove(); }
    else if (key === 'down'){ this.selected = (this.selected + 1) % this.options.length; sfx.menuMove(); }
    else if (key === 'enter'){ sfx.menuSelect(); return this.options[this.selected][1]; }
    return null;
  }
  draw(ctx, {centerX=W/2, startY=220, spacing=54, titleY=130, subtitle=null}={}){
    if (this.title) drawText(ctx, this.title, 42, centerX, titleY, COLOR_FG, true);
    if (subtitle) drawText(ctx, subtitle, 16, centerX, titleY+38, COLOR_MUTED);
    this.options.forEach(([label], i)=>{
      const y = startY + i*spacing;
      const sel = i === this.selected;
      const color = sel ? COLOR_ACCENT : COLOR_FG;
      const text = sel ? `> ${label} <` : label;
      drawText(ctx, text, 28, centerX, y, color, sel);
    });
  }
}

// ---------- Game ----------
class Game {
  constructor(ctx){
    this.ctx = ctx;
    this.state = STATE.MENU;
    this.mode = MODE_SINGLE;
    this.difficulty = 'NORMAL';
    this.shakeTimer = 0;
    this.shakeOffset = [0,0];
    this.countdownValue = COUNTDOWN_SECONDS;
    this.countdownTimerMs = 0;
    this.lastScorer = null;

    this.mainMenu = new Menu('PONG', [['Play','play'],['Mode','mode'],['Options','options'],['Exit','exit']]);
    this.modeMenu = new Menu('Select Mode', [['Single Player', MODE_SINGLE],['Local Multiplayer', MODE_MULTI],['Back','back']]);
    this.difficultyMenu = new Menu('AI Difficulty', [['Easy','EASY'],['Normal','NORMAL'],['Hard','HARD'],['Back','back']]);
    this.pauseMenu = new Menu('Paused', [['Resume','resume'],['Restart','restart'],['Main Menu','menu']]);
    this.winMenu = new Menu(null, [['Play Again','again'],['Main Menu','menu']]);
  }

  startNewMatch(){
    const leftX = PADDLE_MARGIN, rightX = W - PADDLE_MARGIN - PADDLE_W, midY = H/2 - 50;
    this.leftPaddle = new Paddle(leftX, midY);
    this.rightPaddle = new Paddle(rightX, midY);
    this.ball = new Ball();
    this.scoreLeft = new Score('PLAYER 1', W/2 - 80);
    this.scoreRight = new Score(this.mode===MODE_SINGLE?'AI':'PLAYER 2', W/2 + 80);
    this.ai = this.mode===MODE_SINGLE ? new AI(this.rightPaddle, this.difficulty) : null;
    this.lastScorer = null;
    this.beginCountdown();
  }

  beginCountdown(direction=null){
    this.state = STATE.COUNTDOWN;
    this.countdownValue = COUNTDOWN_SECONDS;
    this.countdownTimerMs = 0;
    const dir = direction!==null ? direction : (Math.random()<0.5?-1:1);
    this.ball.reset(dir);
  }

  handleKey(key){
    const S = STATE;
    if (this.state === S.MENU){
      const r = this.mainMenu.handleKey(key);
      if (r==='play') this.startNewMatch();
      else if (r==='mode') this.state = S.MODE_SELECT;
      else if (r==='options') this.state = this.mode===MODE_SINGLE ? S.DIFFICULTY_SELECT : S.MODE_SELECT;
      else if (r==='exit') { /* no-op in browser */ }
    }
    else if (this.state === S.MODE_SELECT){
      const r = this.modeMenu.handleKey(key);
      if (r===MODE_SINGLE){ this.mode=MODE_SINGLE; this.state=S.DIFFICULTY_SELECT; }
      else if (r===MODE_MULTI){ this.mode=MODE_MULTI; this.state=S.MENU; }
      else if (r==='back') this.state = S.MENU;
    }
    else if (this.state === S.DIFFICULTY_SELECT){
      const r = this.difficultyMenu.handleKey(key);
      if (['EASY','NORMAL','HARD'].includes(r)){ this.difficulty=r; this.state=S.MENU; }
      else if (r==='back') this.state = S.MENU;
    }
    else if (this.state === S.PLAYING){
      if (key==='esc') this.state = S.PAUSED;
    }
    else if (this.state === S.PAUSED){
      if (key==='esc'){ this.state = S.PLAYING; return; }
      const r = this.pauseMenu.handleKey(key);
      if (r==='resume') this.state = S.PLAYING;
      else if (r==='restart') this.startNewMatch();
      else if (r==='menu') this.state = S.MENU;
    }
    else if (this.state === S.GAME_OVER){
      const r = this.winMenu.handleKey(key);
      if (r==='again') this.startNewMatch();
      else if (r==='menu') this.state = S.MENU;
    }
  }

  update(dtMs, keysHeld){
    if (this.state === STATE.COUNTDOWN) this.updateCountdown(dtMs);
    else if (this.state === STATE.PLAYING) this.updatePlaying(dtMs, keysHeld);

    if (this.shakeTimer > 0){
      this.shakeTimer -= dtMs;
      this.shakeOffset = [
        (Math.random()*2-1)*SHAKE_MAGNITUDE,
        (Math.random()*2-1)*SHAKE_MAGNITUDE,
      ];
      if (this.shakeTimer <= 0) this.shakeOffset = [0,0];
    }
  }

  updateCountdown(dtMs){
    this.countdownTimerMs += dtMs;
    if (this.countdownTimerMs >= 1000){
      this.countdownTimerMs = 0;
      this.countdownValue -= 1;
      sfx.countdown();
      if (this.countdownValue <= 0) this.state = STATE.PLAYING;
    }
  }

  updatePlaying(dtMs, keys){
    let p1 = 0;
    if (keys.has('w')) p1 -= 1;
    if (keys.has('s')) p1 += 1;
    this.leftPaddle.move(p1);
    this.leftPaddle.update();

    if (this.mode === MODE_MULTI){
      let p2 = 0;
      if (keys.has('arrowup')) p2 -= 1;
      if (keys.has('arrowdown')) p2 += 1;
      this.rightPaddle.move(p2);
      this.rightPaddle.update();
    } else {
      this.ai.update(this.ball, dtMs);
      this.rightPaddle.update();
    }

    this.ball.move();
    if (this.ball.bounceWall()) sfx.wall();
    this.checkCollision();
    this.checkScore();
  }

  checkCollision(){
    const b = this.ball;
    const br = b.rect();
    const overlap = (rectA, p) => rectA.x < p.x+p.w && rectA.x+rectA.w > p.x && rectA.y < p.y+p.h && rectA.y+rectA.h > p.y;
    if (b.vx < 0 && overlap(br, this.leftPaddle)){
      b.x = this.leftPaddle.x + this.leftPaddle.w + BALL_R;
      b.bouncePaddle(this.leftPaddle);
      sfx.hit();
    } else if (b.vx > 0 && overlap(br, this.rightPaddle)){
      b.x = this.rightPaddle.x - BALL_R;
      b.bouncePaddle(this.rightPaddle);
      sfx.hit();
    }
  }

  checkScore(){
    const b = this.ball;
    if (b.x + BALL_R < 0){
      this.scoreRight.add(); this.lastScorer='right'; this.triggerScoreFx(); this.checkWinner();
    } else if (b.x - BALL_R > W){
      this.scoreLeft.add(); this.lastScorer='left'; this.triggerScoreFx(); this.checkWinner();
    }
  }

  triggerScoreFx(){ sfx.score(); this.shakeTimer = SHAKE_DURATION_MS; }

  checkWinner(){
    if (this.scoreLeft.value >= WINNING_SCORE){
      this.state = STATE.GAME_OVER; this.winnerLabel = this.scoreLeft.label; this.winMenu.selected=0; sfx.win();
    } else if (this.scoreRight.value >= WINNING_SCORE){
      this.state = STATE.GAME_OVER; this.winnerLabel = this.scoreRight.label; this.winMenu.selected=0; sfx.win();
    } else {
      const dir = this.lastScorer === 'left' ? 1 : -1;
      this.beginCountdown(dir);
    }
  }

  render(){
    const ctx = this.ctx;
    ctx.save();
    ctx.fillStyle = COLOR_BG;
    ctx.fillRect(0,0,W,H);
    ctx.translate(this.shakeOffset[0], this.shakeOffset[1]);

    const S = STATE;
    if (this.state === S.MENU) this.mainMenu.draw(ctx);
    else if (this.state === S.MODE_SELECT) this.modeMenu.draw(ctx);
    else if (this.state === S.DIFFICULTY_SELECT) this.difficultyMenu.draw(ctx);
    else if ([S.COUNTDOWN, S.PLAYING, S.PAUSED].includes(this.state)){
      this.renderField(ctx);
      if (this.state === S.COUNTDOWN) this.renderCountdown(ctx);
      else if (this.state === S.PAUSED) this.renderPause(ctx);
    } else if (this.state === S.GAME_OVER){
      this.renderField(ctx);
      this.renderGameOver(ctx);
    }
    ctx.restore();
  }

  renderField(ctx){
    ctx.fillStyle = COLOR_MUTED;
    for (let y=0; y<H; y+=24) ctx.fillRect(W/2-2, y, 4, 12);
    this.leftPaddle.draw(ctx);
    this.rightPaddle.draw(ctx);
    this.ball.draw(ctx);
    this.scoreLeft.draw(ctx);
    this.scoreRight.draw(ctx);
  }

  renderCountdown(ctx){
    const text = this.countdownValue > 0 ? String(this.countdownValue) : 'GO!';
    drawText(ctx, text, 88, W/2, H/2-40, COLOR_ACCENT, true);
  }

  renderPause(ctx){
    ctx.fillStyle = 'rgba(0,0,0,0.55)';
    ctx.fillRect(0,0,W,H);
    this.pauseMenu.draw(ctx, {startY:260});
  }

  renderGameOver(ctx){
    ctx.fillStyle = 'rgba(0,0,0,0.6)';
    ctx.fillRect(0,0,W,H);
    let title, color;
    if (this.mode === MODE_SINGLE){
      if (this.winnerLabel === 'PLAYER 1'){ title = 'YOU WIN'; color = COLOR_ACCENT; }
      else { title = 'GAME OVER'; color = COLOR_WARN; }
    } else {
      title = `${this.winnerLabel} WINS`; color = COLOR_ACCENT;
    }
    drawText(ctx, title, 60, W/2, 170, color, true);
    this.winMenu.draw(ctx, {startY:300});
  }
}

// ---------- Bootstrapping / input loop ----------
const canvas = document.getElementById('game');
const ctx = canvas.getContext('2d');
const game = new Game(ctx);

const keysHeld = new Set();
const keyMap = {
  'w':'w','W':'w','s':'s','S':'s',
  'ArrowUp':'arrowup','ArrowDown':'arrowdown',
};

function dispatchMenuKey(rawKey){
  if (rawKey === 'ArrowUp') game.handleKey('up');
  else if (rawKey === 'ArrowDown') game.handleKey('down');
  else if (rawKey === 'w' || rawKey === 'W') game.handleKey('up');
  else if (rawKey === 's' || rawKey === 'S') game.handleKey('down');
  else if (rawKey === 'Enter') game.handleKey('enter');
  else if (rawKey === 'Escape') game.handleKey('esc');
}

window.addEventListener('keydown', (e)=>{
  sfx.ensureCtx();
  const k = keyMap[e.key];
  if (k) { keysHeld.add(k); e.preventDefault(); }
  if (['ArrowUp','ArrowDown','Enter','Escape'].includes(e.key)) e.preventDefault();
  dispatchMenuKey(e.key);
});
window.addEventListener('keyup', (e)=>{
  const k = keyMap[e.key];
  if (k) keysHeld.delete(k);
});

// Mobile touch controls
document.querySelectorAll('.mbtn').forEach(btn=>{
  const key = btn.dataset.key;
  const press = (down)=>{
    sfx.ensureCtx();
    if (key==='p1up') { if(down) keysHeld.add('w'); else keysHeld.delete('w'); }
    if (key==='p1down') { if(down) keysHeld.add('s'); else keysHeld.delete('s'); }
    if (key==='p2up') { if(down) keysHeld.add('arrowup'); else keysHeld.delete('arrowup'); }
    if (key==='p2down') { if(down) keysHeld.add('arrowdown'); else keysHeld.delete('arrowdown'); }
    if (key==='enter' && down) dispatchMenuKey('Enter');
    if (key==='esc' && down) dispatchMenuKey('Escape');
  };
  btn.addEventListener('touchstart', (e)=>{ e.preventDefault(); press(true); });
  btn.addEventListener('touchend', (e)=>{ e.preventDefault(); press(false); });
  btn.addEventListener('mousedown', ()=>press(true));
  btn.addEventListener('mouseup', ()=>press(false));
  btn.addEventListener('mouseleave', ()=>press(false));
});

// Sound toggle
const soundBtn = document.getElementById('soundToggle');
soundBtn.addEventListener('click', ()=>{
  sfx.enabled = !sfx.enabled;
  soundBtn.textContent = `SOUND: ${sfx.enabled ? 'ON' : 'OFF'}`;
});

// Main loop
let lastTime = performance.now();
function loop(now){
  const dt = Math.min(now - lastTime, 50); // clamp to avoid huge jumps on tab switch
  lastTime = now;
  game.update(dt, keysHeld);
  game.render();
  requestAnimationFrame(loop);
}
requestAnimationFrame(loop);
