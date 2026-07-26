# -<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Cyber Focus Monitor</title>
  <style>
    :root {
      --bg: #050816;
      --panel: rgba(8, 20, 44, 0.85);
      --accent: #25f4ff;
      --accent2: #8a5cff;
      --warn: #ff4d6d;
      --text: #eaf7ff;
      --muted: #84a0c1;
    }

    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: "Segoe UI", "Microsoft YaHei", sans-serif;
      color: var(--text);
      background:
        radial-gradient(circle at top left, rgba(37,244,255,0.18), transparent 30%),
        linear-gradient(135deg, var(--bg), #10192f 60%, #06040f);
      min-height: 100vh;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 24px;
    }

    .shell {
      width: min(1200px, 100%);
      background: var(--panel);
      border: 1px solid rgba(37,244,255,0.2);
      box-shadow: 0 0 40px rgba(37,244,255,0.18);
      border-radius: 24px;
      padding: 24px;
      backdrop-filter: blur(18px);
    }

    .hero {
      display: grid;
      grid-template-columns: 1.15fr 0.85fr;
      gap: 20px;
      align-items: center;
    }

    .card {
      background: rgba(255,255,255,0.04);
      border: 1px solid rgba(255,255,255,0.08);
      border-radius: 18px;
      padding: 20px;
    }

    h1 { margin: 0 0 8px; font-size: 2rem; }
    p { color: var(--muted); line-height: 1.6; }

    .status-ring {
      position: relative;
      width: 220px;
      height: 220px;
      margin: auto;
      border-radius: 50%;
      background: conic-gradient(var(--accent) 0deg, var(--accent2) 170deg, rgba(255,255,255,0.08) 170deg);
      display: grid;
      place-items: center;
      box-shadow: inset 0 0 20px rgba(37,244,255,0.25);
    }

    .status-ring::after {
      content: "";
      position: absolute;
      inset: 16px;
      border-radius: 50%;
      background: rgba(3, 8, 20, 0.92);
      border: 1px solid rgba(37,244,255,0.25);
    }

    .status-inner {
      position: relative;
      z-index: 1;
      text-align: center;
    }

    .score { font-size: 3rem; font-weight: 700; }
    .level { font-size: 1rem; color: var(--accent); margin-top: 4px; }

    .controls { display: flex; gap: 12px; flex-wrap: wrap; margin-top: 16px; }
    .mode-switch {
      display: flex;
      gap: 8px;
      margin-bottom: 12px;
      background: rgba(255,255,255,0.04);
      border-radius: 999px;
      padding: 4px;
    }
    .mode-btn {
      flex: 1;
      border: 0;
      border-radius: 999px;
      padding: 10px 18px;
      color: var(--muted);
      background: transparent;
      cursor: pointer;
      font-weight: 600;
      font-size: 0.95rem;
      transition: all 0.3s;
    }
    .mode-btn.active {
      background: linear-gradient(135deg, var(--accent), var(--accent2));
      color: white;
      box-shadow: 0 0 16px rgba(37,244,255,0.35);
    }
    button {
      border: 0;
      border-radius: 999px;
      padding: 10px 14px;
      color: white;
      background: linear-gradient(135deg, var(--accent), var(--accent2));
      cursor: pointer;
      font-weight: 600;
    }
    button.secondary { background: rgba(255,255,255,0.1); }

    /* ---- 游戏模式 ---- */
    .game-container {
      position: relative;
      width: 100%;
      height: 340px;
      display: flex;
      align-items: center;
      justify-content: center;
      overflow: hidden;
    }
    .game-ball {
      border-radius: 50%;
      background: radial-gradient(circle at 35% 35%, rgba(255,255,255,0.45), var(--accent) 30%, var(--accent2) 70%, rgba(74,30,180,0.85) 100%);
      box-shadow:
        0 0 28px rgba(37,244,255,0.55),
        0 0 60px rgba(138,92,255,0.3),
        inset 0 -6px 18px rgba(0,0,0,0.35);
      transition: width 0.35s cubic-bezier(0.34, 1.56, 0.64, 1),
                  height 0.35s cubic-bezier(0.34, 1.56, 0.64, 1);
      display: flex;
      align-items: center;
      justify-content: center;
      position: relative;
    }
    .ball-score {
      font-size: 1rem;
      font-weight: 700;
      color: white;
      text-shadow: 0 0 10px rgba(37,244,255,0.8);
      pointer-events: none;
    }
    .game-hint {
      text-align: center;
      color: var(--muted);
      font-size: 0.9rem;
      margin-top: 12px;
      min-height: 22px;
    }
    .game-panel { display: none; }
    .game-panel.visible { display: block; }

    /* 夸赞弹窗 */
    .praise-overlay {
      display: none;
      position: fixed;
      inset: 0;
      background: rgba(0,0,0,0.7);
      z-index: 999;
      align-items: center;
      justify-content: center;
      backdrop-filter: blur(6px);
    }
    .praise-overlay.show { display: flex; }
    .praise-dialog {
      background: var(--panel);
      border: 1px solid rgba(37,244,255,0.3);
      border-radius: 20px;
      padding: 32px 40px;
      text-align: center;
      box-shadow: 0 0 60px rgba(37,244,255,0.25);
      animation: popIn 0.45s cubic-bezier(0.34, 1.56, 0.64, 1);
    }
    @keyframes popIn {
      from { transform: scale(0.5); opacity: 0; }
      to { transform: scale(1); opacity: 1; }
    }
    .praise-title {
      font-size: 2rem;
      font-weight: 700;
      margin-bottom: 8px;
      background: linear-gradient(135deg, var(--accent), var(--accent2));
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      background-clip: text;
    }
    .praise-sub {
      color: var(--muted);
      margin-bottom: 20px;
      line-height: 1.6;
    }
    .praise-buttons {
      display: flex;
      gap: 12px;
      justify-content: center;
    }
    .ball-glow-ring {
      position: absolute;
      border-radius: 50%;
      border: 2px dashed rgba(37,244,255,0.25);
      pointer-events: none;
      animation: ringPulse 2s ease-in-out infinite;
    }
    @keyframes ringPulse {
      0%, 100% { opacity: 0.3; transform: scale(0.9); }
      50% { opacity: 0.7; transform: scale(1.05); }
    }

    .status-badge { margin-top: 12px; color: var(--accent); font-weight: 600; }
    .metrics { display: grid; gap: 12px; margin-top: 16px; }
    .metric { display: flex; justify-content: space-between; padding: 10px 12px; border-radius: 12px; background: rgba(255,255,255,0.04); }
    .study-panel {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 8px;
      margin-top: 12px;
    }
    .study-item {
      background: rgba(255,255,255,0.04);
      border-radius: 10px;
      padding: 10px;
      border: 1px solid rgba(255,255,255,0.08);
    }
    .study-item strong { display: block; font-size: 0.9rem; color: var(--muted); margin-bottom: 4px; }
    .study-item span { font-size: 1rem; font-weight: 600; }
    .history { list-style: none; padding: 0; margin: 12px 0 0; display: grid; gap: 8px; }
    .history li { display: flex; justify-content: space-between; gap: 8px; padding: 8px 10px; border-radius: 10px; background: rgba(255,255,255,0.04); font-size: 0.92rem; }

    .camera-wrap { margin-top: 20px; }
    .video-frame {
      position: relative;
      overflow: hidden;
      border-radius: 18px;
      border: 1px solid rgba(37,244,255,0.2);
      background: #020611;
      min-height: 320px;
    }
    .heatmap-grid {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 8px;
      margin-top: 12px;
    }
    .heat-cell {
      border-radius: 10px;
      padding: 10px;
      min-height: 70px;
      background: rgba(255,255,255,0.04);
      border: 1px solid rgba(255,255,255,0.08);
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      font-size: 0.9rem;
    }
    .heat-cell.active { box-shadow: 0 0 16px rgba(37,244,255,0.24); border-color: rgba(37,244,255,0.35); }
    video, canvas { width: 100%; display: block; object-fit: cover; }
    canvas { position: absolute; inset: 0; }

    @media (max-width: 800px) {
      .hero { grid-template-columns: 1fr; }
    }

    /* ==================== 覆盖层封面（Splash Screen） ==================== */
    .splash-screen {
      position: fixed;
      inset: 0;
      z-index: 10000;
      display: flex;
      align-items: center;
      justify-content: center;
      background:
        radial-gradient(ellipse 80% 60% at 50% 40%, rgba(37,244,255,0.12) 0%, transparent 70%),
        radial-gradient(ellipse 60% 80% at 20% 80%, rgba(138,92,255,0.10) 0%, transparent 65%),
        linear-gradient(160deg, #030818 0%, #0a1628 35%, #0d0a1f 65%, #050816 100%);
      transition: opacity 0.6s ease-out, visibility 0.6s;
    }
    .splash-screen.hidden {
      opacity: 0;
      visibility: hidden;
      pointer-events: none;
    }

    /* 网格背景 */
    .splash-grid {
      position: absolute;
      inset: 0;
      background-image:
        linear-gradient(rgba(37,244,255,0.04) 1px, transparent 1px),
        linear-gradient(90deg, rgba(37,244,255,0.04) 1px, transparent 1px);
      background-size: 60px 60px;
      mask-image: radial-gradient(circle at 50% 45%, black 25%, transparent 75%);
      -webkit-mask-image: radial-gradient(circle at 50% 45%, black 25%, transparent 75%);
    }

    /* 浮动光球装饰 */
    .splash-orb {
      position: absolute;
      border-radius: 50%;
      filter: blur(60px);
      opacity: 0.5;
      animation: orbFloat 8s ease-in-out infinite;
    }
    .splash-orb.orb1 {
      width: 300px; height: 300px;
      background: rgba(37,244,255,0.2);
      top: 10%; left: 15%;
      animation-delay: 0s;
    }
    .splash-orb.orb2 {
      width: 200px; height: 200px;
      background: rgba(138,92,255,0.22);
      bottom: 15%; right: 12%;
      animation-delay: -3s;
    }
    .splash-orb.orb3 {
      width: 150px; height: 150px;
      background: rgba(255,77,109,0.12);
      top: 55%; right: 35%;
      animation-delay: -5s;
    }
    @keyframes orbFloat {
      0%, 100% { transform: translate(0, 0) scale(1); }
      33% { transform: translate(20px, -25px) scale(1.08); }
      66% { transform: translate(-15px, 15px) scale(0.95); }
    }

    /* 扫描线特效 */
    .splash-scanline {
      position: absolute;
      width: 100%; height: 2px;
      background: linear-gradient(90deg, transparent, rgba(37,244,255,0.6), transparent);
      animation: scanDown 3.5s linear infinite;
    }
    @keyframes scanDown {
      0% { top: -2px; opacity: 0; }
      10% { opacity: 1; }
      90% { opacity: 1; }
      100% { top: 100%; opacity: 0; }
    }

    /* 主内容区 */
    .splash-content {
      position: relative;
      z-index: 2;
      text-align: center;
      padding: 48px;
    }

    /* 图标环 */
    .splash-icon-ring {
      width: 110px; height: 110px;
      margin: 0 auto 28px;
      border-radius: 50%;
      border: 2px solid rgba(37,244,255,0.3);
      display: flex;
      align-items: center;
      justify-content: center;
      box-shadow:
        0 0 40px rgba(37,244,255,0.15),
        inset 0 0 25px rgba(37,244,255,0.08);
      animation: iconPulse 3s ease-in-out infinite;
    }
    @keyframes iconPulse {
      0%, 100% { transform: scale(1); box-shadow: 0 0 40px rgba(37,244,255,0.15), inset 0 0 25px rgba(37,244,255,0.08); }
      50% { transform: scale(1.05); box-shadow: 0 0 60px rgba(37,244,255,0.3), inset 0 0 35px rgba(37,244,255,0.14); }
    }

    /* SVG 图标 */
    .splash-icon-svg {
      width: 52px; height: 52px;
      stroke: var(--accent);
      fill: none;
      stroke-width: 1.5;
      filter: drop-shadow(0 0 8px rgba(37,244,255,0.7));
    }

    /* 标题 */
    .splash-title {
      font-size: clamp(2rem, 5vw, 3.2rem);
      font-weight: 800;
      letter-spacing: 3px;
      margin: 0 0 10px;
      background: linear-gradient(135deg, #ffffff 0%, var(--accent) 45%, var(--accent2) 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      background-clip: text;
      text-shadow: none;
      line-height: 1.2;
    }

    /* 副标题 */
    .splash-subtitle {
      color: var(--muted);
      font-size: 1rem;
      margin: 0 0 42px;
      max-width: 420px;
      margin-left: auto;
      margin-right: auto;
      line-height: 1.7;
    }

    /* 进入按钮 —— 核心交互元素 */
    .splash-enter-btn {
      position: relative;
      display: inline-flex;
      align-items: center;
      gap: 10px;
      padding: 16px 44px;
      font-size: 1.05rem;
      font-weight: 700;
      letter-spacing: 2px;
      color: #fff;
      background: linear-gradient(135deg, rgba(37,244,255,0.12), rgba(138,92,255,0.16));
      border: 1.5px solid rgba(37,244,255,0.45);
      border-radius: 999px;
      cursor: pointer;
      overflow: hidden;
      transition: all 0.35s cubic-bezier(0.34, 1.56, 0.64, 1);
      outline: none;
      user-select: none;
    }
    .splash-enter-btn::before {
      content: '';
      position: absolute;
      inset: 0;
      border-radius: inherit;
      background: linear-gradient(135deg, var(--accent), var(--accent2));
      opacity: 0;
      transition: opacity 0.35s;
    }
    .splash-enter-btn:hover {
      border-color: var(--accent);
      box-shadow:
        0 0 30px rgba(37,244,255,0.3),
        0 0 70px rgba(138,92,255,0.15),
        inset 0 0 20px rgba(37,244,255,0.08);
      transform: translateY(-2px) scale(1.03);
    }
    .splash-enter-btn:hover::before { opacity: 1; }
    .splash-enter-btn:active {
      transform: translateY(0) scale(0.98);
      transition-duration: 0.1s;
    }

    /* 按钮内部文字和箭头（在 ::before 之上） */
    .splash-enter-btn span,
    .splash-enter-btn svg { position: relative; z-index: 1; }

    /* 按钮箭头旋转 */
    .splash-enter-btn svg {
      width: 18px; height: 18px;
      stroke: currentColor;
      fill: none;
      stroke-width: 2.5;
      transition: transform 0.35s;
    }
    .splash-enter-btn:hover svg { transform: translateX(4px); }

    /* 按钮涟漪效果容器 */
    .splash-ripple-wrap {
      position: absolute;
      inset: 0;
      border-radius: 999px;
      overflow: hidden;
      pointer-events: none;
      z-index: 0;
    }
    .splash-ripple {
      position: absolute;
      border-radius: 50%;
      background: rgba(255,255,255,0.35);
      transform: scale(0);
      animation: rippleAnim 0.65s ease-out forwards;
      pointer-events: none;
    }
    @keyframes rippleAnim {
      to { transform: scale(4); opacity: 0; }
    }

    /* 底部版本信息 */
    .splash-footer {
      position: absolute;
      bottom: 24px;
      left: 50%;
      transform: translateX(-50%);
      color: rgba(132,160,193,0.4);
      font-size: 0.78rem;
      letter-spacing: 1px;
    }

    /* ==================== 赛博矿工模式 ==================== */
    .miner-panel {
      display: none;
      position: relative;
    }
    .miner-panel.visible { display: block; }
    .miner-hud {
      display: flex;
      align-items: center;
      gap: 22px;
      flex-wrap: wrap;
      margin-bottom: 14px;
    }
    .miner-hud-item {
      font-size: 0.95rem;
      color: var(--muted);
    }
    .miner-hud-item strong {
      color: var(--accent);
      font-size: 1.25rem;
      margin-left: 4px;
    }
    #minerStatus {
      color: var(--accent2);
      font-weight: 600;
      letter-spacing: 0.5px;
    }
    .miner-canvas-wrap {
      position: relative;
      border-radius: 18px;
      overflow: hidden;
      border: 1px solid rgba(37,244,255,0.2);
      background: #030816;
      box-shadow: inset 0 0 40px rgba(37,244,255,0.06);
      width: 100%;
      height: 280px;
    }
    #minerCanvas {
      display: block;
      width: 100%;
      height: 100%;
      cursor: crosshair;
    }
    .miner-hint {
      text-align: center;
      color: var(--muted);
      font-size: 0.9rem;
      margin-top: 12px;
      min-height: 22px;
      line-height: 1.6;
    }
  </style>
</head>
<body>
  <!-- ====== 赛博风格封面（Splash Screen） ====== -->
  <div class="splash-screen" id="splashScreen">
    <!-- 网格 + 光球 + 扫描线装饰 -->
    <div class="splash-grid"></div>
    <div class="splash-orb orb1"></div>
    <div class="splash-orb orb2"></div>
    <div class="splash-orb orb3"></div>
    <div class="splash-scanline"></div>

    <div class="splash-content">
      <!-- 图标环 -->
      <div class="splash-icon-ring">
        <svg class="splash-icon-svg" viewBox="0 0 24 24">
          <circle cx="12" cy="12" r="9.5"/>
          <path d="M12 6v6l4 2"/>
          <path d="M2 12h3M19 12h3M12 2v3M12 19v3"/>
        </svg>
      </div>

      <h1 class="splash-title">CYBER FOCUS</h1>
      <p class="splash-subtitle">实时注意力监测系统 · 面部分析 · 智能预警 · 游戏互动</p>

      <!-- 交互进入按钮 -->
      <button class="splash-enter-btn" id="splashEnterBtn">
        <span>进入系统</span>
        <svg viewBox="0 0 24 24"><path d="M5 12h14M13 6l6 6-6 6"/></svg>
        <div class="splash-ripple-wrap"></div>
      </button>
    </div>

    <div class="splash-footer">v2.0 // CYBER FOCUS MONITOR</div>
  </div>

  <main class="shell">
    <section class="hero">
      <div class="card">
        <h1>Cyber Focus Monitor</h1>
        <p>实时接入摄像头，分析面部中心、眼部状态与头部姿态，并在注意力偏离时发出警告。</p>
        <div class="mode-switch">
          <button class="mode-btn active" data-mode="normal">普通模式</button>
          <button class="mode-btn" data-mode="game">小游戏模式</button>
          <button class="mode-btn" data-mode="miner">赛博矿工</button>
        </div>
        <div class="controls">
          <button id="startBtn">启动采样</button>
          <button id="stopBtn" class="secondary">停止</button>
          <button id="demoBtn" class="secondary">演示模式</button>
        </div>
        <div class="status-badge" id="cameraState">等待摄像头连接…</div>
        <div class="status-badge" id="analysisState" style="color: var(--muted);">检测状态：未启动</div>
        <div class="study-panel">
          <div class="study-item"><strong>实验编号</strong><span id="studyId">EXP-001</span></div>
          <div class="study-item"><strong>采样窗口</strong><span id="windowLabel">250ms</span></div>
          <div class="study-item"><strong>当前区域</strong><span id="regionLabel">center</span></div>
        </div>
        <div class="metrics">
          <div class="metric"><span>面部中心对齐</span><strong id="face">0.50</strong></div>
          <div class="metric"><span>眼动中心对齐</span><strong id="eye">0.50</strong></div>
          <div class="metric"><span>眼睛睁开度</span><strong id="openness">0.90</strong></div>
          <div class="metric"><span>头部偏移</span><strong id="tilt">0.00</strong></div>
          <div class="metric"><span>注视方向</span><strong id="gazeDirection">center</strong></div>
          <div class="metric"><span>警报计时</span><strong id="warningTimer">0.0s</strong></div>
        </div>
        <ul class="history" id="history"></ul>
      </div>
      <div class="card">
        <!-- 普通模式：状态圆环 -->
        <div class="status-ring" id="statusRing">
          <div class="status-inner">
            <div class="score" id="score">0.00</div>
            <div class="level" id="level">待检测</div>
          </div>
        </div>
        <!-- 游戏模式：动态球体 -->
        <div class="game-panel" id="gamePanel">
          <div class="game-container" id="gameContainer">
            <div class="ball-glow-ring" id="ballGlowRing"></div>
            <div class="game-ball" id="gameBall" style="width:60px;height:60px;">
              <span class="ball-score" id="ballScore">0.00</span>
            </div>
          </div>
          <div class="game-hint" id="gameHint">请集中注意力，让圆球长大吧！</div>
        </div>
        <!-- 赛博矿工模式：太空钩子游戏 -->
        <div class="miner-panel" id="minerPanel">
          <div class="miner-hud">
            <div class="miner-hud-item">第 <strong id="minerLevel">1</strong>/3 关</div>
            <div class="miner-hud-item">得分 <strong id="minerScore">0</strong></div>
            <div class="miner-hud-item">剩余 <strong id="minerTime">60</strong>s</div>
            <div class="miner-hud-item" id="minerStatus">点击画面出钩</div>
            <button id="minerRestart" class="secondary" style="margin-left:auto;">重开本局</button>
          </div>
          <div class="miner-canvas-wrap">
            <canvas id="minerCanvas" width="800" height="480"></canvas>
          </div>
          <div class="miner-hint" id="minerHint">眼动左右移动＝钩子瞄准方向；点击游戏画面出钩！抓矿石加分，抓太空垃圾扣分。各关目标 60 / 80 / 100 分。</div>
        </div>
      </div>
    </section>

    <!-- 夸赞弹窗 -->
    <div class="praise-overlay" id="praiseOverlay">
      <div class="praise-dialog">
        <div class="praise-title" id="praiseTitle">太棒了！</div>
        <div class="praise-sub" id="praiseSub">你的专注力让能量球达到了巅峰，继续保持！</div>
        <div class="praise-buttons">
          <button id="praiseContinue">继续游戏</button>
          <button id="praiseStop" class="secondary">结束游戏</button>
        </div>
      </div>
    </div>

    <section class="card camera-wrap">
      <div class="video-frame">
        <video id="video" autoplay playsinline muted></video>
        <canvas id="overlay"></canvas>
      </div>
      <div class="heatmap-grid" id="heatmapGrid"></div>
      <div class="study-panel" style="margin-top: 12px;">
        <div class="study-item"><strong>平均注视时长</strong><span id="avgFixation">0.00s</span></div>
        <div class="study-item"><strong>偏移频次</strong><span id="driftCount">0</span></div>
        <div class="study-item"><strong>状态标签</strong><span id="statusTag">待采样</span></div>
      </div>
    </section>
  </main>

  <script>
    const video = document.getElementById('video');
    const overlayCanvas = document.getElementById('overlay');
    const overlayCtx = overlayCanvas.getContext('2d');
    const startBtn = document.getElementById('startBtn');
    const stopBtn = document.getElementById('stopBtn');
    const analysisCanvas = document.createElement('canvas');
    const analysisCtx = analysisCanvas.getContext('2d');

    const state = {
      face_center: 0.5,
      eye_center: 0.5,
      eye_openness: 0.9,
      head_tilt: 0.0,
      gaze_direction: 'center',
      score: 0.0,
      level: '待检测',
      message: '等待摄像头连接。',
      warningDuration: 0,
      lastAlertAt: 0,
      backendOnline: false,
      history: [],
      heatmap: {
        left_upper: 0,
        center_upper: 0,
        right_upper: 0,
        left_center: 0,
        center: 0,
        right_center: 0,
        left_lower: 0,
        center_lower: 0,
        right_lower: 0
      },
      heatmap_region: 'center',
      gazePath: [],
      driftCount: 0,
      fixationTime: 0,
      currentRegion: 'center'
    };

    let stream = null;
    let isActive = false;
    let lastSendAt = 0;
    let audioContext = null;
    let requestSeq = 0;

    /* ---- 游戏模式状态 ---- */
    let currentMode = 'normal';            // 'normal' | 'game'
    let gameBallRadius = 30;               // 当前球半径 (px)
    const GAME_BALL_MIN = 30;             // 最小半径
    const GAME_BALL_MAX = 145;            // 达到夸赞的目标半径
    const GAME_BALL_GROW_THRESHOLD = 0.82; // 注意力高于此值球才会长大
    const GAME_GROW_SPEED = 0.85;          // 每次循环的半径增量（分）
    const GAME_SHRINK_SPEED = 0.55;        // 每次循环的半径缩量（分）
    let gameRound = 0;                     // 当前轮次
    let gamePaused = false;               // 弹窗时暂停

    /* ---- 演示模式（无摄像头也能体验） ---- */
    let demoMode = false;                 // 是否处于演示模式
    let demoScore = 0.7;                  // 模拟注意力分数
    let lastMouseMoveAt = 0;              // 上次鼠标移动时间

    /* ---- 赛博矿工模式 ---- */
    let minerSimScore = 0.7;              // 无摄像头时模拟注意力
    let minerSimEye = 0.5;                // 无摄像头时鼠标X映射的眼动方向
    let minerMouseX = 0.5;                // 鼠标水平位置(0~1)
    document.addEventListener('mousemove', (e) => {
      lastMouseMoveAt = performance.now();
      minerMouseX = e.clientX / window.innerWidth;
    });

    function clamp(value, min, max) {
      return Math.min(max, Math.max(min, value));
    }

    function computeLocalScore(features) {
      const faceCenter = clamp(Number(features.face_center ?? state.face_center ?? 0.5), 0, 1);
      const eyeCenter = clamp(Number(features.eye_center ?? state.eye_center ?? 0.5), 0, 1);
      const eyeOpenness = clamp(Number(features.eye_openness ?? state.eye_openness ?? 0.5), 0, 1);
      const headTilt = clamp(Number(features.head_tilt ?? state.head_tilt ?? 0), -1, 1);
      const gazeDrift = Math.abs(eyeCenter - 0.5);
      const gazeDirection = inferHeatmapRegionFromFeatures({ face_center: faceCenter, eye_center: eyeCenter });
      const faceAlignment = 1 - Math.abs(faceCenter - 0.5) * 2;
      const eyeAlignment = 1 - Math.abs(eyeCenter - 0.5) * 2;
      const opennessScore = Math.max(0, Math.min(1, eyeOpenness));
      const tiltPenalty = Math.max(0, 1 - Math.abs(headTilt));
      const gazePenalty = Math.max(0, 1 - gazeDrift * 2);
      const directionPenalty = gazeDirection === 'center' ? 0 : 0.15;
      const score = faceAlignment * 0.2 + eyeAlignment * 0.3 + opennessScore * 0.25 + tiltPenalty * 0.1 + gazePenalty * 0.1 - directionPenalty;
      return clamp(score, 0, 1);
    }

    /**
     * 矿工模式专属「出钩专注度」：与眼动左右方向解耦。
     * 只衡量「是否真的在盯着目标」——眼睛睁开度 + 面部是否大致居中稳定，
     * 不再因 eye_center 偏左/偏右而扣分（那个只用来控制钩子角度）。
     */
    function computeMinerFocus(st) {
      const faceCenter = clamp(Number(st.face_center ?? 0.5), 0, 1);
      const eyeOpenness = clamp(Number(st.eye_openness ?? 0.7), 0, 1);
      const faceAlign = 1 - Math.abs(faceCenter - 0.5) * 1.4; // 宽松：仅明显转头才扣分
      const focus = faceAlign * 0.45 + eyeOpenness * 0.55;
      return clamp(focus, 0, 1);
    }

    function inferHeatmapRegionFromFeatures(features) {
      const eyeCenter = clamp(Number(features.eye_center ?? 0.5), 0, 1);
      const faceCenter = clamp(Number(features.face_center ?? 0.5), 0, 1);
      const gazeX = eyeCenter;
      const gazeY = 0.5 + (faceCenter - 0.5) * 0.2;
      if (Math.abs(gazeX - 0.5) < 0.12 && Math.abs(gazeY - 0.5) < 0.12) return 'center';
      const xBucket = gazeX < 0.35 ? 'left' : gazeX < 0.65 ? 'center' : 'right';
      const yBucket = gazeY < 0.5 ? 'upper' : gazeY > 0.5 ? 'lower' : 'center';
      if (xBucket === 'left' && yBucket === 'upper') return 'left_upper';
      if (xBucket === 'center' && yBucket === 'upper') return 'center_upper';
      if (xBucket === 'right' && yBucket === 'upper') return 'right_upper';
      if (xBucket === 'left' && yBucket === 'center') return 'left_center';
      if (xBucket === 'center' && yBucket === 'center') return 'center';
      if (xBucket === 'right' && yBucket === 'center') return 'right_center';
      if (xBucket === 'left' && yBucket === 'lower') return 'left_lower';
      if (xBucket === 'center' && yBucket === 'lower') return 'center_lower';
      if (xBucket === 'right' && yBucket === 'lower') return 'right_lower';
      return 'center';
    }

    function pushHistory(level, score, message) {
      state.history.unshift({ time: new Date().toLocaleTimeString(), level, score, message });
      state.history = state.history.slice(0, 6);
      const historyEl = document.getElementById('history');
      if (historyEl) {
        historyEl.innerHTML = state.history.map(item => `
          <li>
            <span>${item.time}</span>
            <strong>${item.level}</strong>
            <small>${item.score.toFixed(2)}</small>
          </li>
        `).join('');
      }
    }

    function triggerAlert() {
      if (state.lastAlertAt && performance.now() - state.lastAlertAt < 4000) {
        return;
      }
      state.lastAlertAt = performance.now();
      if (window.Notification && Notification.permission === 'granted') {
        new Notification('注意力告警', { body: '请重新集中注意力。' });
      }
      if (!audioContext) {
        audioContext = new (window.AudioContext || window.webkitAudioContext)();
      }
      if (audioContext.state === 'suspended') {
        audioContext.resume();
      }
      const oscillator = audioContext.createOscillator();
      const gain = audioContext.createGain();
      oscillator.type = 'sine';
      oscillator.frequency.value = 700;
      gain.gain.value = 0.08;
      oscillator.connect(gain);
      gain.connect(audioContext.destination);
      oscillator.start();
      gain.gain.exponentialRampToValueAtTime(0.0001, audioContext.currentTime + 0.25);
      oscillator.stop(audioContext.currentTime + 0.25);
    }

    function renderHeatmap() {
      const grid = document.getElementById('heatmapGrid');
      const regions = [
        ['left_upper', 'center_upper', 'right_upper'],
        ['left_center', 'center', 'right_center'],
        ['left_lower', 'center_lower', 'right_lower']
      ];
      grid.innerHTML = regions.flat().map(region => {
        const value = state.heatmap[region] || 0;
        const active = state.heatmap_region === region ? 'active' : '';
        return `<div class="heat-cell ${active}">
          <strong>${region}</strong>
          <span>${value.toFixed(1)}x</span>
        </div>`;
      }).join('');
    }

    function updateUI() {
      document.getElementById('face').textContent = state.face_center.toFixed(2);
      document.getElementById('eye').textContent = state.eye_center.toFixed(2);
      document.getElementById('openness').textContent = state.eye_openness.toFixed(2);
      document.getElementById('tilt').textContent = state.head_tilt.toFixed(2);
      document.getElementById('score').textContent = state.score.toFixed(2);
      document.getElementById('level').textContent = state.level;
      document.getElementById('gazeDirection').textContent = state.gaze_direction || 'center';
      document.getElementById('cameraState').textContent = isActive ? '实时采样进行中' : '等待摄像头连接…';
      const analysisStateEl = document.getElementById('analysisState');
      if (analysisStateEl) {
        if (!isActive) {
          analysisStateEl.textContent = '检测状态：未启动';
          analysisStateEl.style.color = 'var(--muted)';
        } else if (state.backendOnline) {
          analysisStateEl.textContent = '检测状态：实时分析中 ✓';
          analysisStateEl.style.color = '#25f4ff';
        } else {
          analysisStateEl.textContent = '检测状态：本地估算中（后端未连接）';
          analysisStateEl.style.color = '#ffb020';
        }
      }
      document.getElementById('warningTimer').textContent = `${state.warningDuration.toFixed(1)}s`;
      document.getElementById('regionLabel').textContent = state.gaze_direction || 'center';
      document.getElementById('windowLabel').textContent = '250ms';
      document.getElementById('avgFixation').textContent = `${state.fixationTime.toFixed(2)}s`;
      document.getElementById('driftCount').textContent = state.driftCount;
      document.getElementById('statusTag').textContent = state.level === 'warning' ? '警报' : state.score >= 0.8 ? '聚焦' : '偏移';
      const statusRingEl = document.querySelector('.status-ring');
      if (statusRingEl && currentMode === 'normal') {
        statusRingEl.style.background = `conic-gradient(${state.level === 'warning' ? '#ff4d6d' : '#25f4ff'} 0deg, ${state.level === 'warning' ? '#ff7f50' : '#8a5cff'} ${state.score * 360}deg, rgba(255,255,255,0.08) ${state.score * 360}deg)`;
      }
      const levelEl = document.querySelector('.level');
      if (levelEl) levelEl.style.color = state.level === 'warning' ? '#ff4d6d' : '#25f4ff';
    }

    function drawOverlay() {
      const w = overlayCanvas.width;
      const h = overlayCanvas.height;
      overlayCtx.clearRect(0, 0, w, h);
      overlayCtx.drawImage(video, 0, 0, w, h);

      const focusX = state.face_center * w;
      const focusY = Math.min(h * 0.75, Math.max(h * 0.25, state.eye_center * h));
      overlayCtx.strokeStyle = state.level === 'warning' ? '#ff4d6d' : '#25f4ff';
      overlayCtx.lineWidth = 3;
      overlayCtx.beginPath();
      overlayCtx.arc(focusX, focusY, 56, 0, Math.PI * 2);
      overlayCtx.stroke();

      overlayCtx.fillStyle = state.level === 'warning' ? 'rgba(255,77,109,0.2)' : 'rgba(37,244,255,0.2)';
      overlayCtx.fillRect(16, 16, 260, 50);
      overlayCtx.fillStyle = '#ffffff';
      overlayCtx.font = '14px sans-serif';
      overlayCtx.fillText(`${state.message} | 计时 ${state.warningDuration.toFixed(1)}s`, 24, 42);

      if (state.gazePath.length > 1) {
        overlayCtx.strokeStyle = 'rgba(37,244,255,0.8)';
        overlayCtx.lineWidth = 2;
        overlayCtx.beginPath();
        state.gazePath.forEach((point, index) => {
          const px = point.x * w;
          const py = point.y * h;
          if (index === 0) overlayCtx.moveTo(px, py);
          else overlayCtx.lineTo(px, py);
        });
        overlayCtx.stroke();
      }
    }

    function estimateFeaturesFromFrame(width, height) {
      analysisCanvas.width = width;
      analysisCanvas.height = height;
      try {
        analysisCtx.drawImage(video, 0, 0, width, height);
      } catch (err) {
        console.error('[FocusMonitor] 无法将视频绘制到分析画布:', err);
        return null;
      }
      let sample;
      try {
        sample = analysisCtx.getImageData(0, 0, width, height);
      } catch (err) {
        // 画布被污染（部分浏览器/系统下本地摄像头也会触发）时无法读取像素，
        // 返回 null，由调用方回退到上一帧的数值特征，避免整条循环崩溃。
        console.error('[FocusMonitor] 无法读取视频像素（画布可能被污染）:', err);
        return null;
      }
      const step = Math.max(1, Math.floor(width / 160));
      let skinCount = 0;
      let skinX = 0;
      let skinY = 0;
      let upperBrightness = 0;
      let upperPixels = 0;
      let centerBrightness = 0;
      let centerPixels = 0;

      for (let y = 0; y < height; y += step) {
        for (let x = 0; x < width; x += step) {
          const index = (y * width + x) * 4;
          const r = sample.data[index];
          const g = sample.data[index + 1];
          const b = sample.data[index + 2];
          const brightness = (0.299 * r + 0.587 * g + 0.114 * b) / 255;

          if (r > 90 && g > 50 && b < 140 && Math.abs(r - g) > 10) {
            skinCount += 1;
            skinX += x;
            skinY += y;
          }

          if (y < height * 0.35 && x > width * 0.3 && x < width * 0.7) {
            upperBrightness += brightness;
            upperPixels += 1;
          }

          if (x > width * 0.3 && x < width * 0.7 && y > height * 0.3 && y < height * 0.7) {
            centerBrightness += brightness;
            centerPixels += 1;
          }
        }
      }

      const faceCenter = skinCount ? clamp(skinX / skinCount / width, 0.0, 1.0) : 0.5;
      const faceVertical = skinCount ? clamp(skinY / skinCount / height, 0.0, 1.0) : 0.5;
      const gazeX = clamp(faceCenter, 0.0, 1.0);
      const gazeY = clamp(faceVertical, 0.0, 1.0);
      const upperAvg = upperPixels ? upperBrightness / upperPixels : 0.5;
      const centerAvg = centerPixels ? centerBrightness / centerPixels : 0.5;
      const eyeOpenness = clamp(1 - upperAvg * 0.85 + centerAvg * 0.05, 0.05, 0.95);
      const headTilt = clamp((faceVertical - 0.5) * 0.8, -1.0, 1.0);

      return {
        face_center: faceCenter,
        eye_center: gazeX,
        eye_openness: eyeOpenness,
        head_tilt: headTilt,
      };
    }

    /**
     * 异步发送特征到后端做融合优化。
     * ★ 分数已由主循环同步计算（computeLocalScore），此函数只做优化微调，
     *   即使失败也不影响 UI 实时显示。
     */
    function sendToBackend(features) {
      const requestId = ++requestSeq;

      let image = null;
      try {
        image = analysisCanvas.toDataURL('image/jpeg', 0.7);
      } catch (_err) {
        /* 画布被污染时仅发送数值特征 */
      }

      const body = image ? { ...features, image } : { ...features };

      fetch('/api/assess', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body)
      }).then(async (response) => {
        if (requestId !== requestSeq) return;
        const result = await response.json().catch(() => null);
        if (!result || !Number.isFinite(Number(result.score))) return;

        const localScore = computeLocalScore(features);
        const prevLevel = state.level;

        /* 融合后端分数 */
        state.backendOnline = true;
        state.score = clamp(localScore * 0.5 + Number(result.score) * 0.5, 0, 1);
        state.level = state.score < 0.65 ? 'warning' : state.score < 0.8 ? 'watch' : 'focus';
        state.message = result.message || state.message || '';
        if (result.gaze_direction) state.gaze_direction = result.gaze_direction;
        if (result.heatmap_region) state.heatmap_region = result.heatmap_region;

        /* 统计与告警 */
        if (state.heatmap[state.heatmap_region] !== undefined) {
          state.heatmap[state.heatmap_region] += 1;
        }
        if (state.gaze_direction !== state.currentRegion) {
          state.driftCount += 1;
          state.currentRegion = state.gaze_direction;
        }
        if (state.level !== 'warning') {
          state.fixationTime += 0.25;
        }
        state.gazePath = [...state.gazePath.slice(-15), { x: state.face_center, y: state.eye_center }];
        renderHeatmap();
        if (state.level === 'warning') {
          state.warningDuration += 0.25;
        } else {
          state.warningDuration = 0;
        }
        if (state.level === 'warning' && prevLevel !== 'warning' && state.warningDuration >= 0.25) {
          pushHistory(state.level, state.score, state.message);
        }
        if (state.level === 'warning' && state.warningDuration >= 3) {
          triggerAlert();
        }

        updateUI();
      }).catch((_err) => {
        if (requestId === requestSeq) {
          state.backendOnline = false;
          updateUI();
        }
      });
    }

    /* ---- 模式切换 ---- */
    function switchMode(mode) {
      if (currentMode === mode) return;
      currentMode = mode;
      document.querySelectorAll('.mode-btn').forEach(btn => {
        btn.classList.toggle('active', btn.dataset.mode === mode);
      });
      const statusRing = document.getElementById('statusRing');
      const gamePanel = document.getElementById('gamePanel');
      const minerPanel = document.getElementById('minerPanel');
      const cameraWrap = document.querySelector('.camera-wrap');

      // 复位各模式可见性
      statusRing.style.display = '';
      gamePanel.classList.remove('visible');
      minerPanel.classList.remove('visible');
      cameraWrap.style.display = '';

      if (mode === 'game') {
        statusRing.style.display = 'none';
        gamePanel.classList.add('visible');
        // 重置游戏状态
        gameBallRadius = GAME_BALL_MIN;
        gameRound = 0;
        gamePaused = false;
        updateGameBall();
        document.getElementById('gameHint').textContent = '请集中注意力，让圆球长大吧！';
        if (!isActive && !demoMode) startCamera();   // 需要摄像头：未连接则自动重试
      } else if (mode === 'miner') {
        statusRing.style.display = 'none';
        minerPanel.classList.add('visible');
        cameraWrap.style.display = 'none';   // 隐藏摄像头画面，避免遮挡游戏，只用眼动仪数据
        MinerGame.reset();
        document.getElementById('minerHint').textContent = '眼动左右移动＝钩子瞄准方向；点击游戏画面出钩！抓矿石加分，抓太空垃圾扣分。各关目标 60 / 80 / 100 分。';
      } else {
        statusRing.style.display = '';
        if (!isActive && !demoMode) startCamera();   // 普通模式需要摄像头：未连接则自动重试
      }
    }

    document.querySelectorAll('.mode-btn').forEach(btn => {
      btn.addEventListener('click', () => switchMode(btn.dataset.mode));
    });

    /* ---- 游戏球体更新 ---- */
    function updateGameBall() {
      const ball = document.getElementById('gameBall');
      const glowRing = document.getElementById('ballGlowRing');
      const ballScoreEl = document.getElementById('ballScore');
      const diameter = gameBallRadius * 2;
      ball.style.width = diameter + 'px';
      ball.style.height = diameter + 'px';
      ballScoreEl.textContent = state.score.toFixed(2);

      // 发光环跟随球大小
      glowRing.style.width = (diameter + 24) + 'px';
      glowRing.style.height = (diameter + 24) + 'px';

      // 纯度映射：分值越高颜色越赛博
      const hue = 185 + gameBallRadius * 0.4;
      const saturation = 55 + (gameBallRadius / GAME_BALL_MAX) * 45;
      const lightness = 48 + (gameBallRadius / GAME_BALL_MAX) * 18;
      ball.style.background = `radial-gradient(circle at 35% 35%, rgba(255,255,255,0.5), hsl(${hue},${saturation}%,${lightness}%) 30%, hsl(${Math.min(hue+30,260)},${saturation}%,${Math.max(lightness-18,25)}%) 70%, rgba(74,30,180,0.85) 100%)`;
      ball.style.boxShadow = `0 0 ${24 + gameBallRadius*0.3}px rgba(37,244,255,${0.4 + gameBallRadius/400}), 0 0 ${50 + gameBallRadius*0.3}px rgba(138,92,255,${0.2 + gameBallRadius/500}), inset 0 -6px 18px rgba(0,0,0,0.35)`;
    }

    function showPraise() {
      gamePaused = true;
      gameRound += 1;
      const titles = [
        '太棒了！', '完美专注！', '能量爆棚！', '无人能挡！',
        '你是焦点！', '势不可挡！', '绝佳状态！', '注意力大师！'
      ];
      const subs = [
        `第 ${gameRound} 轮挑战完成！你的专注力让能量球达到了巅峰，继续保持！`,
        `你已经连续 ${gameRound} 轮让能量球充满，真是了不起的专注力！`,
        `能量球再次充满光芒，你的注意力像激光一样精准！`,
        `难以置信的专注！第 ${gameRound} 轮圆满达成！`,
      ];
      document.getElementById('praiseTitle').textContent = titles[Math.floor(Math.random() * titles.length)];
      document.getElementById('praiseSub').textContent = subs[Math.min(gameRound - 1, subs.length - 1)];
      document.getElementById('praiseOverlay').classList.add('show');
    }

    function hidePraise() {
      document.getElementById('praiseOverlay').classList.remove('show');
    }

    function resetGameBall() {
      gameBallRadius = GAME_BALL_MIN;
      document.getElementById('gameHint').textContent = '新的一轮！请继续集中注意力~';
      updateGameBall();
      gamePaused = false;
    }

    function stopGameRound() {
      hidePraise();
      gameBallRadius = GAME_BALL_MIN;
      document.getElementById('gameHint').textContent = '游戏已结束，可以切换到普通模式。';
      updateGameBall();
      gamePaused = false;
    }

    document.getElementById('praiseContinue').addEventListener('click', () => {
      hidePraise();
      resetGameBall();
    });

    document.getElementById('praiseStop').addEventListener('click', () => {
      stopGameRound();
    });

    document.getElementById('minerRestart').addEventListener('click', () => {
      MinerGame.reset();
    });

    /* ---- 游戏每帧逻辑 ---- */
    function gameTick(deltaSec) {
      if (gamePaused) return;

      const prevRadius = gameBallRadius;
      if (state.score > GAME_BALL_GROW_THRESHOLD) {
        // 注意力高：球变大（分值越高越快）
        const overFactor = (state.score - GAME_BALL_GROW_THRESHOLD) / (1.0 - GAME_BALL_GROW_THRESHOLD);
        gameBallRadius += GAME_GROW_SPEED * overFactor * deltaSec * 10;
      } else {
        // 注意力涣散：球缩小（分值越低越快）
        const underFactor = (GAME_BALL_GROW_THRESHOLD - state.score) / GAME_BALL_GROW_THRESHOLD;
        gameBallRadius -= GAME_SHRINK_SPEED * Math.min(underFactor, 1.0) * deltaSec * 10;
      }

      gameBallRadius = clamp(gameBallRadius, GAME_BALL_MIN, GAME_BALL_MAX);

      // 到达目标：夸赞
      if (gameBallRadius >= GAME_BALL_MAX) {
        gameBallRadius = GAME_BALL_MAX;
        updateGameBall();
        showPraise();
        return;
      }

      // 更新提示文字
      const hint = document.getElementById('gameHint');
      if (state.score > GAME_BALL_GROW_THRESHOLD) {
        hint.textContent = `专注力在线！能量球正在长大… (${Math.round(gameBallRadius / GAME_BALL_MAX * 100)}%)`;
      } else if (state.score > 0.65) {
        hint.textContent = '注意力有些波动，请更专注一些~';
      } else {
        hint.textContent = '注意力涣散！能量球正在缩小…请重新聚焦！';
      }

      // 每帧刷新球体显示，保证分数数字与实时 state.score 保持一致
      updateGameBall();
    }

    /* ==================== 赛博矿工模式（黄金矿工玩法） ==================== */
    const MinerGame = (function () {
      const canvas = document.getElementById('minerCanvas');
      const ctx = canvas.getContext('2d');
      const MW = 800, MH = 480;
      const ANCHOR_X = MW / 2, ANCHOR_Y = 80;          // 钩子锚点（人物小车处）
      const MAX_ANGLE = 1.15;                           // 钩子最大偏角(rad)
      const HOOK_SPEED = 540;                           // 伸出速度 px/s
      const ROUND_TIME = 60;                            // 单关时长(s)
      const HOOK_THRESHOLD = 0.60;                      // （已弃用）注意力阈值
      const LEVEL_TARGETS = [60, 80, 100];              // 每关达标分数（第1/2/3关）
      const MAX_LEVEL = 3;                              // 总关卡数
      function levelTarget() { return LEVEL_TARGETS[level - 1]; }

      // 物体类型：矿石(加分) / 太空垃圾(扣分)
      const TYPES = {
        meteor:  { kind: 'ore',  value: 12, rMin: 20, rMax: 34, color: '#ff8a4c', glow: 'rgba(255,138,76,0.55)' },
        diamond: { kind: 'ore',  value: 30, rMin: 13, rMax: 22, color: '#7ff0ff', glow: 'rgba(127,240,255,0.65)' },
        can:     { kind: 'trash', value: -6,  rMin: 14, rMax: 20, color: '#9fb3a8', glow: 'rgba(159,179,168,0.3)' },
        wreck:   { kind: 'trash', value: -12, rMin: 30, rMax: 46, color: '#c0566b', glow: 'rgba(192,86,107,0.4)' },
        ufo:     { kind: 'trash', value: -18, rMin: 24, rMax: 38, color: '#b08cff', glow: 'rgba(176,140,255,0.45)' },
      };
      // 生成权重：矿石稍少，更具挑战
      const SPAWN_POOL = [
        'meteor','meteor','diamond','diamond',
        'can','can','can','wreck','wreck','ufo',
      ];

      let hook = { angle: 0, length: 0, state: 'idle', caught: null };
      let objects = [];
      let stars = [];
      let score = 0;
      let lastScore = 0;            // 最近一次传入的注意力分数（用于点击出钩判定）
      let timeLeft = ROUND_TIME;
      let level = 1;
      let win = false;                                   // 是否通关
      let msgTimer = 0;
      let msg = '';

      function rand(a, b) { return a + Math.random() * (b - a); }
      function pick(arr) { return arr[Math.floor(Math.random() * arr.length)]; }

      function initStars() {
        stars = [];
        for (let i = 0; i < 90; i++) {
          stars.push({ x: Math.random() * MW, y: Math.random() * MH, r: rand(0.4, 1.6), a: rand(0.2, 0.9), s: rand(0.2, 0.8) });
        }
      }

      function spawnObjects() {
        objects = [];
        const count = 11;
        let tries = 0;
        while (objects.length < count && tries < 400) {
          tries++;
          const key = pick(SPAWN_POOL);
          const t = TYPES[key];
          const r = rand(t.rMin, t.rMax);
          const x = rand(40 + r, MW - 40 - r);
          const y = rand(170, MH - 30 - r);
          // 避免与已有物体重叠
          let overlap = false;
          for (const o of objects) {
            if (Math.hypot(o.x - x, o.y - y) < o.r + r + 14) { overlap = true; break; }
          }
          if (overlap) continue;
          objects.push({ key, x, y, r, rot: rand(0, Math.PI * 2), spin: rand(-0.6, 0.6), color: t.color, glow: t.glow, kind: t.kind, value: t.value });
        }
      }

      function startLevel() {
        hook = { angle: 0, length: 0, state: 'idle', caught: null };
        score = 0;
        timeLeft = ROUND_TIME;
        win = false;
        msg = '';
        spawnObjects();
      }

      // 进入下一关 / 通关判定
      function gotoNextLevel() {
        if (level >= MAX_LEVEL) {
          win = true;
          flash('🎉 全部通关！最终得分 ' + score);
          return;
        }
        level += 1;
        startLevel();
        flash('进入第 ' + level + ' 关！目标 ' + levelTarget() + ' 分');
      }

      function reset() {
        level = 1;
        win = false;
        initStars();
        startLevel();
      }

      function getTip() {
        return {
          x: ANCHOR_X + Math.sin(hook.angle) * hook.length,
          y: ANCHOR_Y + Math.cos(hook.angle) * hook.length,
        };
      }

      function flash(text) { msg = text; msgTimer = 2.2; }

      function update(dt, scoreVal, eyeVal) {
        lastScore = scoreVal;
        if (win) { syncHud(scoreVal); return; }   // 已通关，停止推进
        // 眼动方向决定钩子角度（0.5 为正下方）
        let targetAngle = (clamp(eyeVal, 0, 1) - 0.5) * 2 * MAX_ANGLE;
        // 摆动态平滑过渡
        hook.angle += (targetAngle - hook.angle) * Math.min(1, dt * 8);

        // 出钩改由鼠标点击触发（见下方 canvas 的 click 监听），不再自动出钩

        if (hook.state === 'extending') {
          hook.length += HOOK_SPEED * dt;
          const tip = getTip();
          // 碰撞检测
          let hit = null;
          for (const o of objects) {
            if (Math.hypot(o.x - tip.x, o.y - tip.y) < o.r * 0.85) { hit = o; break; }
          }
          if (hit) {
            hook.caught = hit;
            hook.state = 'retracting';
          } else if (
            hook.length >= 620 ||
            tip.y > MH - 8 || tip.x < 8 || tip.x > MW - 8
          ) {
            hook.state = 'retracting';
          }
        } else if (hook.state === 'retracting') {
          const speed = hook.caught ? HOOK_SPEED * 0.62 : HOOK_SPEED * 0.95;
          hook.length -= speed * dt;
          if (hook.caught) {
            const tip = getTip();
            hook.caught.x = tip.x;
            hook.caught.y = tip.y;
            hook.caught.rot += dt * 2;
          }
          if (hook.length <= 0) {
            hook.length = 0;
            if (hook.caught) {
              score += hook.caught.value;
              flash((hook.caught.kind === 'ore' ? '✓ 获得矿石 +' : '✗ 抓到太空垃圾 ') + Math.abs(hook.caught.value));
              objects = objects.filter(o => o !== hook.caught);
              hook.caught = null;
            }
            hook.state = 'idle';
          }
        }

        // 物体自转
        for (const o of objects) o.rot += o.spin * dt;

        // 加分项目（矿石）全部抓完：达标则直接进下一关，否则补充矿石继续
        const oreLeft = objects.filter(o => o.kind === 'ore').length;
        if (oreLeft === 0) {
          if (score >= levelTarget()) {
            gotoNextLevel();
          } else {
            flash('矿石已抓完！需满 ' + levelTarget() + ' 分才能进下一关，继续抓取～');
            spawnObjects();
          }
        } else if (objects.length === 0) {
          spawnObjects();
        }

        // 计时结束
        timeLeft -= dt;
        if (timeLeft <= 0) {
          if (score >= levelTarget()) {
            gotoNextLevel();
          } else {
            flash('时间到！本关需满 ' + levelTarget() + ' 分，再来一次');
            startLevel();   // 重启本关（关卡不变）
          }
        }

        if (msgTimer > 0) { msgTimer -= dt; if (msgTimer <= 0) msg = ''; }

        syncHud(scoreVal);
      }

      function syncHud(scoreVal) {
        const sEl = document.getElementById('minerScore');
        const tEl = document.getElementById('minerTime');
        const lEl = document.getElementById('minerLevel');
        const stEl = document.getElementById('minerStatus');
        const hEl = document.getElementById('minerHint');
        if (sEl) sEl.textContent = score;
        if (tEl) tEl.textContent = Math.ceil(timeLeft);
        if (lEl) lEl.textContent = level;
        if (stEl) {
          if (hook.state === 'idle') {
            stEl.textContent = '● 点击画面出钩';
            stEl.style.color = '#25f4ff';
          } else {
            stEl.textContent = '○ 钩子行动中…';
            stEl.style.color = '#8a5cff';
          }
        }
        if (hEl && msg) hEl.textContent = msg;
        else if (hEl) hEl.textContent = '眼动左右移动＝钩子瞄准方向；点击游戏画面出钩！抓矿石加分，抓太空垃圾扣分。各关目标 ' + LEVEL_TARGETS.join(' / ') + ' 分。';
      }

      /* ---------- 绘制 ---------- */
      function draw() {
        ctx.clearRect(0, 0, MW, MH);
        // 背景
        const bg = ctx.createLinearGradient(0, 0, 0, MH);
        bg.addColorStop(0, '#03081a');
        bg.addColorStop(1, '#0a0a1f');
        ctx.fillStyle = bg;
        ctx.fillRect(0, 0, MW, MH);
        // 星空
        for (const st of stars) {
          ctx.globalAlpha = st.a;
          ctx.fillStyle = '#bfe9ff';
          ctx.beginPath();
          ctx.arc(st.x, st.y, st.r, 0, Math.PI * 2);
          ctx.fill();
        }
        ctx.globalAlpha = 1;

        // 物体
        for (const o of objects) drawObject(o);
        if (hook.caught) drawObject(hook.caught);

        // 瞄准辅助线
        ctx.save();
        ctx.strokeStyle = 'rgba(37,244,255,0.18)';
        ctx.setLineDash([6, 8]);
        ctx.beginPath();
        ctx.moveTo(ANCHOR_X, ANCHOR_Y);
        const aimLen = 560;
        ctx.lineTo(ANCHOR_X + Math.sin(hook.angle) * aimLen, ANCHOR_Y + Math.cos(hook.angle) * aimLen);
        ctx.stroke();
        ctx.restore();

        // 钩子
        drawHook();

        // 矿工小人 + 浮空小车
        drawMiner();

        // 通关遮罩（恭喜画面）
        if (win) {
          ctx.save();
          ctx.fillStyle = 'rgba(3,8,26,0.78)';
          ctx.fillRect(0, 0, MW, MH);
          // 庆祝星点
          for (const st of stars) {
            ctx.globalAlpha = 0.5 + 0.5 * Math.sin(performance.now() * 0.002 + st.x);
            ctx.fillStyle = '#25f4ff';
            ctx.beginPath();
            ctx.arc(st.x, st.y, st.r * 1.4, 0, Math.PI * 2);
            ctx.fill();
          }
          ctx.globalAlpha = 1;
          ctx.textAlign = 'center';
          ctx.fillStyle = '#25f4ff';
          ctx.shadowColor = 'rgba(37,244,255,0.9)';
          ctx.shadowBlur = 24;
          ctx.font = 'bold 46px sans-serif';
          ctx.fillText('🎉 恭喜通关！🎉', MW / 2, MH / 2 - 26);
          ctx.shadowBlur = 0;
          ctx.fillStyle = '#eaf7ff';
          ctx.font = 'bold 24px sans-serif';
          ctx.fillText('三关全部达成 · 最终得分 ' + score, MW / 2, MH / 2 + 16);
          ctx.fillStyle = '#8a5cff';
          ctx.font = '16px sans-serif';
          ctx.fillText('点击「重开本局」可再次挑战', MW / 2, MH / 2 + 50);
          ctx.restore();
        }
      }

      function drawObject(o) {
        ctx.save();
        ctx.translate(o.x, o.y);
        ctx.rotate(o.rot);
        ctx.shadowColor = o.glow;
        ctx.shadowBlur = 18;
        switch (o.key) {
          case 'meteor': drawMeteor(o.r); break;
          case 'diamond': drawDiamond(o.r); break;
          case 'can': drawCan(o.r); break;
          case 'wreck': drawWreck(o.r); break;
          case 'ufo': drawUFO(o.r); break;
        }
        ctx.restore();
        // 分值标签
        ctx.save();
        ctx.shadowBlur = 0;
        ctx.fillStyle = o.kind === 'ore' ? '#7ff0ff' : '#ff7d97';
        ctx.font = 'bold 12px sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText((o.value > 0 ? '+' : '') + o.value, o.x, o.y + o.r + 14);
        ctx.restore();
      }

      function drawMeteor(r) {
        ctx.fillStyle = '#ff8a4c';
        ctx.beginPath();
        const pts = 7;
        for (let i = 0; i < pts; i++) {
          const a = (i / pts) * Math.PI * 2;
          const rr = r * (0.78 + (i % 2 ? 0.22 : 0));
          ctx.lineTo(Math.cos(a) * rr, Math.sin(a) * rr);
        }
        ctx.closePath();
        ctx.fill();
        ctx.fillStyle = 'rgba(255,200,120,0.6)';
        ctx.beginPath();
        ctx.arc(-r * 0.2, -r * 0.2, r * 0.3, 0, Math.PI * 2);
        ctx.fill();
      }

      function drawDiamond(r) {
        const g = ctx.createLinearGradient(-r, -r, r, r);
        g.addColorStop(0, '#eafcff');
        g.addColorStop(1, '#39c6ff');
        ctx.fillStyle = g;
        ctx.beginPath();
        ctx.moveTo(0, -r);
        ctx.lineTo(r * 0.8, 0);
        ctx.lineTo(0, r);
        ctx.lineTo(-r * 0.8, 0);
        ctx.closePath();
        ctx.fill();
        ctx.strokeStyle = 'rgba(255,255,255,0.8)';
        ctx.lineWidth = 1.5;
        ctx.stroke();
      }

      function drawCan(r) {
        ctx.fillStyle = '#9fb3a8';
        ctx.strokeStyle = 'rgba(255,255,255,0.5)';
        ctx.lineWidth = 1.5;
        const w = r * 0.9, h = r * 1.6;
        ctx.beginPath();
        ctx.roundRect(-w / 2, -h / 2, w, h, 4);
        ctx.fill();
        ctx.stroke();
        ctx.fillStyle = '#c7d6cd';
        ctx.fillRect(-w / 2, -h / 2, w, h * 0.18);
      }

      function drawWreck(r) {
        ctx.fillStyle = '#c0566b';
        ctx.beginPath();
        ctx.moveTo(-r, r * 0.4);
        ctx.lineTo(-r * 0.5, -r * 0.6);
        ctx.lineTo(r * 0.3, -r * 0.3);
        ctx.lineTo(r, r * 0.2);
        ctx.lineTo(r * 0.2, r * 0.7);
        ctx.closePath();
        ctx.fill();
        // 破洞
        ctx.fillStyle = 'rgba(20,8,14,0.7)';
        ctx.beginPath();
        ctx.arc(r * 0.1, 0, r * 0.25, 0, Math.PI * 2);
        ctx.fill();
      }

      function drawUFO(r) {
        ctx.fillStyle = '#b08cff';
        ctx.beginPath();
        ctx.ellipse(0, r * 0.1, r, r * 0.45, 0, 0, Math.PI * 2);
        ctx.fill();
        ctx.fillStyle = '#d9c8ff';
        ctx.beginPath();
        ctx.ellipse(0, -r * 0.25, r * 0.55, r * 0.4, 0, 0, Math.PI * 2);
        ctx.fill();
        // 灯
        ctx.fillStyle = '#fff3b0';
        for (let i = -1; i <= 1; i++) {
          ctx.beginPath();
          ctx.arc(i * r * 0.45, r * 0.1, r * 0.1, 0, Math.PI * 2);
          ctx.fill();
        }
      }

      function drawHook() {
        const tip = getTip();
        ctx.strokeStyle = '#25f4ff';
        ctx.lineWidth = 3;
        ctx.shadowColor = 'rgba(37,244,255,0.7)';
        ctx.shadowBlur = 10;
        ctx.beginPath();
        ctx.moveTo(ANCHOR_X, ANCHOR_Y);
        ctx.lineTo(tip.x, tip.y);
        ctx.stroke();
        ctx.shadowBlur = 0;
        // 钩爪
        ctx.save();
        ctx.translate(tip.x, tip.y);
        ctx.rotate(hook.angle);
        ctx.strokeStyle = '#8a5cff';
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.arc(0, 6, 9, Math.PI * 0.15, Math.PI * 0.85, false);
        ctx.stroke();
        ctx.beginPath();
        ctx.moveTo(0, 0); ctx.lineTo(-9, 14);
        ctx.moveTo(0, 0); ctx.lineTo(9, 14);
        ctx.stroke();
        ctx.restore();
      }

      function drawMiner() {
        // 浮空小车
        ctx.save();
        ctx.translate(ANCHOR_X, ANCHOR_Y - 26);
        // 推进光
        const grd = ctx.createLinearGradient(0, 8, 0, 40);
        grd.addColorStop(0, 'rgba(37,244,255,0.6)');
        grd.addColorStop(1, 'rgba(37,244,255,0)');
        ctx.fillStyle = grd;
        ctx.beginPath();
        ctx.moveTo(-22, 10);
        ctx.lineTo(22, 10);
        ctx.lineTo(10, 42);
        ctx.lineTo(-10, 42);
        ctx.closePath();
        ctx.fill();
        // 车体
        ctx.fillStyle = '#11203c';
        ctx.strokeStyle = 'rgba(37,244,255,0.7)';
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.roundRect(-30, -6, 60, 22, 8);
        ctx.fill();
        ctx.stroke();
        // 小人（宇航员）
        ctx.fillStyle = '#eaf7ff';
        ctx.beginPath();
        ctx.arc(0, -22, 9, 0, Math.PI * 2);  // 头盔
        ctx.fill();
        ctx.fillStyle = '#1b3a5c';
        ctx.beginPath();
        ctx.arc(0, -22, 5, 0, Math.PI * 2);  // 面罩
        ctx.fill();
        ctx.fillStyle = '#eaf7ff';
        ctx.beginPath();
        ctx.roundRect(-8, -14, 16, 14, 5);   // 身体
        ctx.fill();
        ctx.restore();

        // 锚点小圆环
        ctx.strokeStyle = 'rgba(37,244,255,0.5)';
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.arc(ANCHOR_X, ANCHOR_Y, 5, 0, Math.PI * 2);
        ctx.stroke();
      }

      // 鼠标点击游戏画面出钩（任意状态均可，无专注度门槛）
      canvas.addEventListener('click', () => {
        if (win) return;                 // 已通关，点击不再出钩
        if (hook.state === 'idle') {
          hook.state = 'extending';
        }
      });

      return { reset, update, draw };
    })();

    function loop() {
      const now = performance.now();
      const deltaSec = Math.min((now - (loop._lastTime || now)) / 1000, 0.5);
      loop._lastTime = now;

      if (demoMode) {
        demoTick(deltaSec);
      } else if (isActive && video.readyState >= 2) {
        const width = video.videoWidth || 640;
        const height = video.videoHeight || 480;
        overlayCanvas.width = width;
        overlayCanvas.height = height;
        try {
          drawOverlay();
        } catch (err) {
          console.error('[FocusMonitor] 叠加层绘制失败:', err);
        }

        const nowMs = performance.now();
        if (nowMs - lastSendAt > 250) {
          let features = null;
          try {
            features = estimateFeaturesFromFrame(width, height);
          } catch (err) {
            console.error('[FocusMonitor] 特征提取异常:', err);
          }
          if (!features) {
            features = {
              face_center: state.face_center,
              eye_center: state.eye_center,
              eye_openness: state.eye_openness,
              head_tilt: state.head_tilt
            };
          }
          Object.assign(state, features);

          // ★ 关键修复：同步即时算分，不等后端。
          // 这样每一帧 score/level 都立即更新，UI 永远有值。
          const localScore = computeLocalScore(features);
          state.score = clamp(localScore, 0, 1);
          state.level = state.score < 0.65 ? 'warning' : state.score < 0.8 ? 'watch' : 'focus';
          state.gaze_direction = inferHeatmapRegionFromFeatures(features) || 'center';
          state.heatmap_region = state.gaze_direction;

          // 立即刷新 UI（此时分数已可用）
          updateUI();

          // 异步发送到后端做融合优化（成功后微调分数）
          sendToBackend(features);
          lastSendAt = nowMs;
        }
      } else {
        // 无摄像头且非演示：用鼠标静止模拟注意力（与矿工模式一致），保证小球/圆环实时响应
        const moving = (performance.now() - lastMouseMoveAt) < 400;
        state.face_center = 0.5;
        state.eye_center = minerMouseX;
        state.eye_openness = moving ? 0.6 : 0.9;
        state.score = clamp(state.score + (moving ? -0.28 : 0.16) * deltaSec, 0.3, 0.98);
        state.level = state.score < 0.65 ? 'warning' : state.score < 0.8 ? 'watch' : 'focus';
        updateUI();
      }

      // 游戏模式每帧更新
      if (currentMode === 'game') {
        gameTick(deltaSec);
      } else if (currentMode === 'miner') {
        // 赛博矿工：摄像头/演示提供实时注意力与眼动方向
        let s, eye;
        if (isActive) {
          // 出钩专注度用解耦后的 computeMinerFocus（不受眼动左右偏移影响）
          s = computeMinerFocus(state);
          eye = state.eye_center;
        } else {
          // 无摄像头：用鼠标静止模拟注意力、鼠标X模拟眼动方向
          const moving = (performance.now() - lastMouseMoveAt) < 400;
          minerSimScore = clamp(minerSimScore + (moving ? -0.28 : 0.16) * deltaSec, 0.3, 0.98);
          minerSimEye = clamp(minerMouseX, 0, 1);
          s = minerSimScore;
          eye = minerSimEye;
        }
        MinerGame.update(deltaSec, s, eye);
        MinerGame.draw();
      }

      requestAnimationFrame(loop);
    }

    /* ---- 演示模式逻辑 ---- */
    document.addEventListener('mousemove', () => { lastMouseMoveAt = performance.now(); });

    function demoTick(deltaSec) {
      // 鼠标静止 => 注意力上升；鼠标移动 => 注意力下降
      const moving = (performance.now() - lastMouseMoveAt) < 400;
      if (moving) {
        demoScore -= 0.28 * deltaSec;
      } else {
        demoScore += 0.16 * deltaSec;
      }
      demoScore = clamp(demoScore, 0.3, 0.98);

      state.face_center = 0.5;
      state.eye_center = 0.5;
      state.eye_openness = 0.85;
      state.head_tilt = 0.0;
      state.score = demoScore;
      state.level = demoScore < 0.65 ? 'warning' : demoScore < 0.8 ? 'watch' : 'focus';
      state.message = moving ? '你在移动鼠标，注意力正在下降…' : '保持静止，注意力正在集中！';
      renderHeatmap();
      updateUI();
    }

    const demoBtn = document.getElementById('demoBtn');
    demoBtn.addEventListener('click', () => {
      demoMode = !demoMode;
      if (demoMode) {
        if (isActive) stopCamera();
        demoBtn.textContent = '退出演示';
        demoBtn.classList.add('active');
        demoScore = 0.7;
        lastMouseMoveAt = 0;
        state.message = '演示模式：保持鼠标静止让能量球长大，移动鼠标会分散注意力。';
        updateUI();
      } else {
        demoBtn.textContent = '演示模式';
        demoBtn.classList.remove('active');
        state.score = 0.0;
        state.level = '待检测';
        state.message = '已退出演示模式。';
        updateUI();
      }
    });

    async function startCamera() {
      if (isActive) return;
      if (demoMode) return;
      if (!window.isSecureContext) {
        state.message = '提示：摄像头需在 https 或 localhost 下才能使用。可改用「演示模式」。';
        updateUI();
        return;
      }
      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        state.message = '当前浏览器不支持摄像头访问，请改用「演示模式」。';
        updateUI();
        return;
      }
      try {
        if (window.Notification && Notification.permission === 'default') {
          Notification.requestPermission().catch(() => {});
        }
        stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'user' }, audio: false });
        video.srcObject = stream;
        await video.play();
        isActive = true;
        state.message = '摄像头已连接，正在分析注意力。';
        updateUI();
      } catch (error) {
        const reason = error && error.name ? error.name : '未知错误';
        state.message = `摄像头启动失败（${reason}）。若无摄像头，请点击「演示模式」体验。`;
        document.getElementById('cameraState').textContent = '摄像头不可用：' + reason;
        updateUI();
      }
    }

    function stopCamera() {
      if (stream) {
        stream.getTracks().forEach(track => track.stop());
      }
      stream = null;
      isActive = false;
      state.warningDuration = 0;
      state.message = '摄像头已停止。';
      state.gazePath = [];
      state.fixationTime = 0;
      state.driftCount = 0;
      state.currentRegion = 'center';
      // 重置游戏状态
      gameBallRadius = GAME_BALL_MIN;
      gameRound = 0;
      gamePaused = false;
      if (currentMode === 'game') {
        updateGameBall();
        document.getElementById('gameHint').textContent = '请集中注意力，让圆球长大吧！';
      }
      hidePraise();
      updateUI();
      overlayCtx.clearRect(0, 0, overlayCanvas.width, overlayCanvas.height);
    }

    /* ---- 封面交互（Splash Screen） ---- */
    (function initSplash() {
      const screen = document.getElementById('splashScreen');
      const btn = document.getElementById('splashEnterBtn');
      const rippleWrap = btn.querySelector('.splash-ripple-wrap');

      // 涟漪点击效果
      function createRipple(e) {
        const rect = btn.getBoundingClientRect();
        const size = Math.max(rect.width, rect.height);
        const x = e.clientX - rect.left - size / 2;
        const y = e.clientY - rect.top - size / 2;

        const ripple = document.createElement('span');
        ripple.className = 'splash-ripple';
        ripple.style.cssText = `width:${size}px;height:${size}px;left:${x}px;top:${y}px;`;
        rippleWrap.appendChild(ripple);

        setTimeout(() => ripple.remove(), 700);
      }

      // 进入主界面
      function enterApp(e) {
        if (e) createRipple(e);
        // 按钮先缩小反馈
        btn.style.transform = 'scale(0.95)';
        btn.style.opacity = '0.6';

        setTimeout(() => {
          screen.classList.add('hidden');
          // 确保封面不再占用事件
          setTimeout(() => {
            screen.style.display = 'none';
          }, 650);
        }, 280);
      }

      btn.addEventListener('click', enterApp);

      // 键盘支持：按 Enter / Space 也可进入
      btn.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          enterApp();
        }
      });
    })();

    startBtn.addEventListener('click', startCamera);
    stopBtn.addEventListener('click', stopCamera);
    updateUI();
    renderHeatmap();
    pushHistory('待检测', 0, '等待摄像头连接');
    loop();
    startCamera();
  </script>
</body>
</html>
