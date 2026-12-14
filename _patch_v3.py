# -*- coding: utf-8 -*-
"""南洋小街 3D · 真实感补丁 v3（天空 / 地面 / 金属 / 电动车）"""
import io, re

P = r'D:\Data\edge\download\WORKBUDDY2\2026-11-30-08-52-47\南洋小街3D\index.html'
html = io.open(P, encoding='utf-8').read()
n0 = len(html)


def rep(old, new, n=1):
    global html
    c = html.count(old)
    assert c == n, '命中 %d 次（期望 %d）：%s' % (c, n, old[:80])
    html = html.replace(old, new)


def rep_re(pat, new, flags=re.S):
    global html
    m = re.findall(pat, html, flags)
    assert len(m) == 1, '正则命中 %d 次：%s' % (len(m), pat[:60])
    html = re.sub(pat, lambda _m: new, html, count=1, flags=flags)


# ---------- 1. 天空：地平线以上保持饱和蓝 ----------
rep('''  const gr = g.createLinearGradient(0, 0, 0, H*0.62);
  gr.addColorStop(0.00, '#0d5a9c');
  gr.addColorStop(0.26, '#2a82c2');
  gr.addColorStop(0.60, '#69acd8');
  gr.addColorStop(0.86, '#a6cde6');
  gr.addColorStop(1.00, '#cde1ec');
  g.fillStyle = gr; g.fillRect(0, 0, W, H);''',
'''  // 天顶 → 地平线（地平线 = 画布中线 H*0.5）
  const gr = g.createLinearGradient(0, 0, 0, H*0.5);
  gr.addColorStop(0.00, '#0b4f92');
  gr.addColorStop(0.34, '#1f78bc');
  gr.addColorStop(0.68, '#4e9bd4');
  gr.addColorStop(0.90, '#86bce2');
  gr.addColorStop(1.00, '#b9d6ea');
  g.fillStyle = gr; g.fillRect(0, 0, W, H);
  // 地平线以下（被地面遮挡，仅防穿帮）
  g.fillStyle = '#c2d8e6'; g.fillRect(0, H*0.5, W, H*0.5);''')

rep('''  // 地平线雾化
  const hz = g.createLinearGradient(0, H*0.30, 0, H*0.62);
  hz.addColorStop(0, 'rgba(200,222,236,0)');
  hz.addColorStop(1, 'rgba(208,226,238,.88)');
  g.fillStyle = hz; g.fillRect(0, H*0.30, W, H*0.32);''',
'''  // 地平线薄雾（只压最后 6% 高度，避免把天空洗白）
  const hz = g.createLinearGradient(0, H*0.44, 0, H*0.5);
  hz.addColorStop(0, 'rgba(196,220,236,0)');
  hz.addColorStop(1, 'rgba(196,220,236,.42)');
  g.fillStyle = hz; g.fillRect(0, H*0.44, W, H*0.06);''')

# 云层下移一点，避开天顶过密
rep("    const cx = r()*W, cy = 150 + r()*250, s = 60 + r()*120;",
    "    const cx = r()*W, cy = 190 + r()*230, s = 55 + r()*110;")

# ---------- 2. 地面：降低色差、减弱湿反光 ----------
rep("      const tone = 0.84 + r()*0.28;\n      const warm = (r() - 0.5) * 12;",
    "      const tone = 0.93 + r()*0.13;\n      const warm = (r() - 0.5) * 6;")
rep("      const br = clamp(Math.round((126 + warm) * tone), 0, 255);\n"
    "      const bg = clamp(Math.round(122 * tone), 0, 255);\n"
    "      const bb = clamp(Math.round((115 - warm) * tone), 0, 255);",
    "      const br = clamp(Math.round((134 + warm) * tone), 0, 255);\n"
    "      const bg = clamp(Math.round(131 * tone), 0, 255);\n"
    "      const bb = clamp(Math.round((124 - warm) * tone), 0, 255);")
rep("    rg2.addColorStop(0, 'rgba(64,64,64,' + (0.28 + r()*0.36) + ')');",
    "    rg2.addColorStop(0, 'rgba(110,110,110,' + (0.18 + r()*0.22) + ')');")
rep("  M.ground.envMap = ENV; M.ground.envMapIntensity = 0.38;",
    "  M.ground.envMap = ENV; M.ground.envMapIntensity = 0.14;")

# ---------- 3. 金属：别把黑色铁件反射成白杆 ----------
rep("  iron   : new THREE.MeshStandardMaterial({ color:0x1c2023, roughness:.42, metalness:.78 }),",
    "  iron   : new THREE.MeshStandardMaterial({ color:0x1a1d20, roughness:.52, metalness:.35 }),")
rep("  metal  : new THREE.MeshStandardMaterial({ color:0x9aa0a4, roughness:.38, metalness:.72 }),",
    "  metal  : new THREE.MeshStandardMaterial({ color:0x8d9397, roughness:.46, metalness:.55 }),")
rep("  M.metal.envMap = ENV;  M.metal.envMapIntensity = 0.8;\n  M.iron.envMap  = ENV;  M.iron.envMapIntensity  = 0.7;",
    "  M.metal.envMap = ENV;  M.metal.envMapIntensity = 0.42;\n  M.iron.envMap  = ENV;  M.iron.envMapIntensity  = 0.22;")

# ---------- 4. 电动车：细化 ----------
rep_re(r"function makeScooter\(x, z, ry, col\)\{.*?\n\}\n", r'''function makeScooter(x, z, ry, col){
  const g = new THREE.Group();
  const mat = new THREE.MeshStandardMaterial({ color:col || 0x2e6fb0, roughness:.38, metalness:.25 });
  const dark = new THREE.MeshStandardMaterial({ color:0x1b1e21, roughness:.62 });

  // 踏板
  const floor = new THREE.Mesh(new THREE.BoxGeometry(0.30, 0.10, 0.62), mat);
  floor.position.set(0, 0.30, 0.02); floor.castShadow = true; g.add(floor);
  // 后车身
  const rear = new THREE.Mesh(new THREE.BoxGeometry(0.32, 0.30, 0.52), mat);
  rear.position.set(0, 0.52, -0.34); rear.castShadow = true; g.add(rear);
  // 座垫
  const seat = new THREE.Mesh(new THREE.BoxGeometry(0.30, 0.10, 0.56), dark);
  seat.position.set(0, 0.72, -0.32); g.add(seat);
  // 前挡板
  const shield = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.52, 0.10), mat);
  shield.position.set(0, 0.60, 0.34); shield.rotation.x = -0.20;
  shield.castShadow = true; g.add(shield);
  // 前叉 + 车把
  const fork = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.50, 6), M.metal);
  fork.position.set(0, 0.62, 0.40); fork.rotation.x = -0.20; g.add(fork);
  const bar = new THREE.Mesh(new THREE.CylinderGeometry(0.022, 0.022, 0.56, 6), dark);
  bar.rotation.z = Math.PI/2; bar.position.set(0, 0.92, 0.36); g.add(bar);
  // 头灯
  const lamp = new THREE.Mesh(new THREE.SphereGeometry(0.07, 8, 6),
    new THREE.MeshStandardMaterial({ color:0xf2efe4, roughness:.22 }));
  lamp.position.set(0, 0.84, 0.42); g.add(lamp);
  // 尾箱
  const trunk = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.26, 0.30), dark);
  trunk.position.set(0, 0.86, -0.68); g.add(trunk);
  // 轮
  for(const sz of [-0.50, 0.46]){
    const w = new THREE.Mesh(new THREE.CylinderGeometry(0.20, 0.20, 0.09, 14), dark);
    w.rotation.z = Math.PI/2; w.position.set(0, 0.20, sz); g.add(w);
  }
  g.position.set(x, 0, z); g.rotation.y = ry || 0;
  scene.add(g);
  return g;
}
''')

io.open(P, 'w', encoding='utf-8').write(html)
print('OK  %d -> %d' % (n0, len(html)))
