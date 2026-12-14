# -*- coding: utf-8 -*-
"""南洋小街 3D · 真实感升级补丁（v2）"""
import io, re, sys

P = r'D:\Data\edge\download\WORKBUDDY2\2026-11-30-08-52-47\南洋小街3D\index.html'
html = io.open(P, encoding='utf-8').read()
orig_len = len(html)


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


# ---------- 1. 街宽收窄 ----------
rep("  SX: 6.5,        // 柱列 x 坐标（街道半宽）",
    "  SX: 5.6,        // 柱列 x 坐标（街道半宽）")
rep('<div class="row">街道宽度 <span id="iWid">13 m</span></div>',
    '<div class="row">街道宽度 <span id="iWid">11.2 m</span></div>')

# ---------- 2. 曝光 / 雾 ----------
rep("renderer.toneMappingExposure = 1.02;", "renderer.toneMappingExposure = 0.96;")
rep("scene.fog = new THREE.Fog(0xbdd3dc, 62, 190);",
    "scene.fog = new THREE.Fog(0xc4d6de, 72, 215);")

# ---------- 3. 天空：饱和蓝天 + 有明暗的积云 ----------
rep_re(r"\(function sky\(\)\{.*?\}\)\(\);", r'''(function sky(){
  const W = 2048, H = 1024;
  const c = cvs(W, H), g = c.getContext('2d');

  const gr = g.createLinearGradient(0, 0, 0, H*0.62);
  gr.addColorStop(0.00, '#0d5a9c');
  gr.addColorStop(0.26, '#2a82c2');
  gr.addColorStop(0.60, '#69acd8');
  gr.addColorStop(0.86, '#a6cde6');
  gr.addColorStop(1.00, '#cde1ec');
  g.fillStyle = gr; g.fillRect(0, 0, W, H);

  const r = rnd(191);
  // 高空薄云
  for(let i = 0; i < 26; i++){
    const cx = r()*W, cy = 40 + r()*170, s = 90 + r()*190;
    for(let k = 0; k < 9; k++){
      const ox = (r()-.5)*s*3.0, oy = (r()-.5)*s*0.5;
      const rad = s*(0.30 + r()*0.55);
      const rg = g.createRadialGradient(cx+ox, cy+oy, 0, cx+ox, cy+oy, rad);
      rg.addColorStop(0, 'rgba(255,255,255,' + (0.05 + r()*0.10) + ')');
      rg.addColorStop(1, 'rgba(255,255,255,0)');
      g.fillStyle = rg; g.beginPath(); g.arc(cx+ox, cy+oy, rad, 0, 7); g.fill();
    }
  }
  // 积云：先画云底灰蓝阴影，再画亮白云体
  for(let i = 0; i < 17; i++){
    const cx = r()*W, cy = 150 + r()*250, s = 60 + r()*120;
    const puffs = 10 + Math.floor(r()*8);
    for(let k = 0; k < puffs; k++){
      const ox = (r()-.5)*s*3.2, oy = (r()-.2)*s*0.7 + s*0.24;
      const rad = s*(0.34 + r()*0.50);
      const rg = g.createRadialGradient(cx+ox, cy+oy, 0, cx+ox, cy+oy, rad);
      rg.addColorStop(0, 'rgba(146,166,186,.36)');
      rg.addColorStop(1, 'rgba(146,166,186,0)');
      g.fillStyle = rg; g.beginPath(); g.arc(cx+ox, cy+oy, rad, 0, 7); g.fill();
    }
    for(let k = 0; k < puffs; k++){
      const ox = (r()-.5)*s*3.0, oy = (r()-.5)*s*0.75;
      const rad = s*(0.32 + r()*0.52);
      const rg = g.createRadialGradient(cx+ox, cy+oy - rad*0.2, 0, cx+ox, cy+oy, rad);
      rg.addColorStop(0, 'rgba(255,255,255,.94)');
      rg.addColorStop(0.6, 'rgba(250,252,255,.55)');
      rg.addColorStop(1, 'rgba(255,255,255,0)');
      g.fillStyle = rg; g.beginPath(); g.arc(cx+ox, cy+oy, rad, 0, 7); g.fill();
    }
  }
  // 地平线雾化
  const hz = g.createLinearGradient(0, H*0.30, 0, H*0.62);
  hz.addColorStop(0, 'rgba(200,222,236,0)');
  hz.addColorStop(1, 'rgba(208,226,238,.88)');
  g.fillStyle = hz; g.fillRect(0, H*0.30, W, H*0.32);

  const t = new THREE.CanvasTexture(c);
  t.encoding = THREE.sRGBEncoding;
  const dome = new THREE.Mesh(
    new THREE.SphereGeometry(430, 48, 28),
    new THREE.MeshBasicMaterial({ map:t, side:THREE.BackSide, fog:false, depthWrite:false })
  );
  dome.position.y = -30;
  scene.add(dome);
  window.__dome = dome;
})();''')

# ---------- 4. 光照：加大对比 ----------
rep("const sun = new THREE.DirectionalLight(0xfff0d6, 1.45);",
    "const sun = new THREE.DirectionalLight(0xffe7c0, 2.15);")
rep("scene.add(new THREE.HemisphereLight(0xbfdcec, 0x5a5348, 0.52));\nscene.add(new THREE.AmbientLight(0xdceaf0, 0.16));",
    "scene.add(new THREE.HemisphereLight(0xb2d2ee, 0x6c6353, 0.40));\nscene.add(new THREE.AmbientLight(0xdceaf0, 0.10));")

# 环境反射贴图
rep('''  const p = new THREE.PointLight(0xd8ecf6, 0.30, 60, 1.4);
  p.position.set(x, 7, z); scene.add(p);
});''', '''  const p = new THREE.PointLight(0xd8ecf6, 0.30, 60, 1.4);
  p.position.set(x, 7, z); scene.add(p);
});

/* 环境反射贴图：由天空生成，供玻璃 / 金属 / 湿地面使用 */
const ENV = (function(){
  try{
    if(!window.__dome) return null;
    const pm = new THREE.PMREMGenerator(renderer);
    const es = new THREE.Scene();
    const d = window.__dome.clone();
    d.position.set(0, 0, 0); d.scale.setScalar(0.25);
    es.add(d);
    const tex = pm.fromScene(es, 0.02, 0.1, 220).texture;
    pm.dispose();
    return tex;
  }catch(e){ return null; }
})();

/* 画面后期：暗角 + 轻微对比/饱和度提升（纯 CSS，不改渲染管线） */
(function post(){
  const st = document.createElement('style');
  st.textContent =
    '#c{filter:contrast(1.07) saturate(1.10);}' +
    '#vig{position:fixed;inset:0;pointer-events:none;z-index:4;' +
    'background:radial-gradient(ellipse at 50% 46%,rgba(0,0,0,0) 54%,rgba(8,12,18,.36) 100%);}';
  document.head.appendChild(st);
  const d = document.createElement('div'); d.id = 'vig';
  document.body.appendChild(d);
})();''')

# ---------- 5. 地面：不规则花岗岩石板 + 粗糙度图 ----------
rep_re(r"function groundTex\(\)\{.*?\n\}\n", r'''function groundTex(){
  const N = 1024, SPAN = 6;              // 一张贴图 = 6m × 6m
  const PXM = N / SPAN;
  const c = cvs(N, N), g = c.getContext('2d');
  const rc = cvs(N, N), gc = rc.getContext('2d');      // 粗糙度图
  const r = rnd(371);

  g.fillStyle = '#48463f'; g.fillRect(0, 0, N, N);      // 板缝底色
  gc.fillStyle = '#e6e6e6'; gc.fillRect(0, 0, N, N);    // 干燥 = 高粗糙

  // 逐行错缝铺砌，板宽、板高随机
  let y = 0;
  while(y < N){
    const h = (0.34 + r()*0.26) * PXM;
    let x = -(r()*0.9) * PXM;
    while(x < N){
      const w = (0.55 + r()*0.75) * PXM;
      const tone = 0.84 + r()*0.28;
      const warm = (r() - 0.5) * 12;
      const br = clamp(Math.round((126 + warm) * tone), 0, 255);
      const bg = clamp(Math.round(122 * tone), 0, 255);
      const bb = clamp(Math.round((115 - warm) * tone), 0, 255);
      g.fillStyle = 'rgb(' + br + ',' + bg + ',' + bb + ')';
      g.fillRect(x + 1.6, y + 1.6, w - 3.2, h - 3.2);
      // 板面斑驳
      for(let k = 0; k < 26; k++){
        g.fillStyle = 'rgba(' + (r() < .55 ? '0,0,0' : '255,255,255') + ',' + (0.015 + r()*0.05) + ')';
        g.fillRect(x + r()*w, y + r()*h, 1 + r()*5, 1 + r()*3);
      }
      // 板面粗糙度差异
      gc.fillStyle = 'rgba(' + (r() < .5 ? '255,255,255' : '130,130,130') + ',' + (0.06 + r()*0.20) + ')';
      gc.fillRect(x + 1.6, y + 1.6, w - 3.2, h - 3.2);
      x += w;
    }
    y += h;
  }

  // 细颗粒
  for(let i = 0; i < 9000; i++){
    g.fillStyle = 'rgba(' + (r() < .5 ? '0,0,0' : '255,255,255') + ',' + (0.02 + r()*0.05) + ')';
    g.fillRect(r()*N, r()*N, 1 + r()*2, 1 + r()*2);
  }
  // 裂纹
  g.strokeStyle = 'rgba(38,36,32,.55)'; g.lineWidth = 1.4;
  for(let i = 0; i < 9; i++){
    let cx = r()*N, cy = r()*N, a = r()*6.28;
    g.beginPath(); g.moveTo(cx, cy);
    for(let k = 0; k < 9; k++){
      a += (r() - .5)*0.9;
      cx += Math.cos(a)*(8 + r()*22); cy += Math.sin(a)*(8 + r()*22);
      g.lineTo(cx, cy);
    }
    g.stroke();
  }
  // 污渍 / 水渍：同时写入粗糙度图 → 局部反光（雨后微湿）
  for(let i = 0; i < 34; i++){
    const cx = r()*N, cy = r()*N, rad = 26 + r()*120;
    const rg = g.createRadialGradient(cx, cy, 0, cx, cy, rad);
    rg.addColorStop(0, 'rgba(50,48,42,' + (0.07 + r()*0.13) + ')');
    rg.addColorStop(1, 'rgba(50,48,42,0)');
    g.fillStyle = rg; g.beginPath(); g.arc(cx, cy, rad, 0, 7); g.fill();
    const rg2 = gc.createRadialGradient(cx, cy, 0, cx, cy, rad);
    rg2.addColorStop(0, 'rgba(64,64,64,' + (0.28 + r()*0.36) + ')');
    rg2.addColorStop(1, 'rgba(64,64,64,0)');
    gc.fillStyle = rg2; gc.beginPath(); gc.arc(cx, cy, rad, 0, 7); gc.fill();
  }
  // 板缝青苔
  for(let i = 0; i < 60; i++){
    g.fillStyle = 'rgba(72,92,60,' + (0.05 + r()*0.10) + ')';
    g.fillRect(r()*N, r()*N, 6 + r()*40, 1 + r()*3);
  }

  return { map: mkTex(c, 15, 23), rough: mkTex(rc, 15, 23, false) };
}
''')

rep("  ground : new THREE.MeshStandardMaterial({ map:groundTex(), roughness:.88, metalness:.02 }),",
    """  ground : (function(){
    const gt = groundTex();
    return new THREE.MeshStandardMaterial({ map:gt.map, roughnessMap:gt.rough, roughness:1, metalness:0 });
  })(),""")

# ---------- 6. 篷布垂边贴图 ----------
rep('''  return mkTex(c, 2, 2);
}''', '''  return mkTex(c, 2, 2);
}

/* 篷布波浪垂边（透明底，配合 alphaTest） */
function valanceTex(base){
  const W = 512, H = 96;
  const c = cvs(W, H), g = c.getContext('2d');
  g.fillStyle = base; g.fillRect(0, 0, W, H);
  const r = rnd(77);
  for(let i = 0; i < 500; i++){
    g.fillStyle = 'rgba(0,0,0,' + (0.010 + r()*0.04) + ')';
    g.fillRect(r()*W, r()*H, 2, 2 + r()*10);
  }
  g.globalCompositeOperation = 'destination-out';
  const n = 16, w = W / n;
  for(let i = 0; i < n; i++){
    g.beginPath(); g.arc(i*w + w/2, H, w*0.5, Math.PI, 0, true);
    g.closePath(); g.fill();
  }
  g.globalCompositeOperation = 'source-over';
  const t = new THREE.CanvasTexture(c);
  t.encoding = THREE.sRGBEncoding;
  t.wrapS = THREE.RepeatWrapping;
  t.anisotropy = MAXANI;
  return t;
}''')

# ---------- 7. 材质表：深色篷布 / 垂边 / 环境反射 ----------
rep('''  terra  : new THREE.MeshStandardMaterial({ color:0x8a6a52, roughness:.9 }),
};''', '''  terra  : new THREE.MeshStandardMaterial({ color:0x8a6a52, roughness:.9 }),
  tarpD  : new THREE.MeshStandardMaterial({ map:tarpTex('#474c44'), roughness:.92, side:THREE.DoubleSide }),
  valance: new THREE.MeshStandardMaterial({ map:valanceTex('#3d4239'), alphaTest:.5,
             roughness:.92, side:THREE.DoubleSide }),
  valanceW: new THREE.MeshStandardMaterial({ map:valanceTex('#d2cdbd'), alphaTest:.5,
             roughness:.92, side:THREE.DoubleSide }),
};

if(ENV){
  M.glass.envMap = ENV;  M.glass.envMapIntensity = 1.0;
  M.metal.envMap = ENV;  M.metal.envMapIntensity = 0.8;
  M.iron.envMap  = ENV;  M.iron.envMapIntensity  = 0.7;
  M.ac.envMap    = ENV;  M.ac.envMapIntensity    = 0.5;
  M.ground.envMap = ENV; M.ground.envMapIntensity = 0.38;
}''')

# ---------- 8. 立面风格：加深灰石材挂板 ----------
rep('''  sand : { base:'#cfc3a8', brick:null,      trim:'#f3ecda', dark:'#b8ab90', roll:'#c0b498' }
};''', '''  sand : { base:'#cfc3a8', brick:null,      trim:'#f3ecda', dark:'#b8ab90', roll:'#c0b498' },
  stone: { base:'#62666a', brick:'#585c60', trim:'#e8e5db', dark:'#4b4f52', roll:'#5b5f62' }
};''')
rep("const STYLES = ['white','grey','brick','sand','white','cream','grey','brick'];",
    "const STYLES = ['white','stone','brick','sand','white','cream','grey','brick'];")

# ---------- 9. 去掉中线，改收边石带 + 井盖 ----------
rep('''  // 街道中线：铺装分格暗缝（细窄，不抢眼）
  const strip = new THREE.Mesh(new THREE.PlaneGeometry(0.10, L),
    new THREE.MeshStandardMaterial({ color:0x5e5b54, roughness:.98 }));
  strip.rotation.x = -Math.PI/2; strip.position.set(0, .010, 0);
  strip.receiveShadow = true; scene.add(strip);''',
'''  // 沿柱廊一侧的深色收边石带
  for(const s of [-1, 1]){
    const band = new THREE.Mesh(new THREE.PlaneGeometry(0.42, L),
      new THREE.MeshStandardMaterial({ color:0x54524c, roughness:.86 }));
    band.rotation.x = -Math.PI/2;
    band.position.set(s*(CFG.SX - 1.35), .012, 0);
    band.receiveShadow = true; scene.add(band);
  }
  // 井盖
  [[1.4, -30.5], [-2.0, -6.0], [0.8, 19.5], [-1.2, 41.0]].forEach(([x, z]) => {
    const mh = new THREE.Mesh(new THREE.CylinderGeometry(0.36, 0.36, 0.02, 20),
      new THREE.MeshStandardMaterial({ color:0x3c3f41, roughness:.55, metalness:.55 }));
    mh.position.set(x, 0.012, z); mh.receiveShadow = true; scene.add(mh);
  });''')

# ---------- 10. 立面浮雕：壁柱 / 腰线 / 檐口 / 落水管 ----------
rep('''  body.position.set(side * UPPER_X, CFG.GF + upperH/2, zPos);
  body.castShadow = true; body.receiveShadow = true;
  scene.add(body);''',
'''  body.position.set(side * UPPER_X, CFG.GF + upperH/2, zPos);
  body.castShadow = true; body.receiveShadow = true;
  scene.add(body);

  /* --- 立面浮雕：壁柱 / 腰线 / 檐口（有真实厚度，能投阴影） --- */
  const pilMat = new THREE.MeshStandardMaterial({ color:new THREE.Color(S.trim), roughness:.8 });
  const xf = side * (CFG.SX - 0.07);
  for(let b = 0; b <= bays; b++){
    let pz = zPos - W/2 + b*CFG.BAY;
    if(b === 0) pz += 0.19;
    if(b === bays) pz -= 0.19;
    box(0.14, upperH, 0.36, pilMat, xf, CFG.GF + upperH/2, pz);
  }
  for(let f = 0; f < floors-1; f++){
    box(0.11, 0.17, W + 0.06, pilMat, xf, CFG.GF + f*CFG.FH + 0.02, zPos);
  }
  box(0.32, 0.24, W + 0.16, pilMat, side*(CFG.SX - 0.16), CFG.GF + upperH - 0.12, zPos);

  /* --- 落水管 --- */
  for(const b of [1, bays]){
    const pp = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.055, upperH, 8), M.metal);
    pp.position.set(side*(CFG.SX - 0.20), CFG.GF + upperH/2, zPos - W/2 + b*CFG.BAY + 0.30);
    pp.castShadow = true; scene.add(pp);
  }''')

# ---------- 11. 立面贴图：窗下雨痕 + 底部污渍 ----------
rep('''  // 顶部檐口
  const cy0 = py(H);''',
'''  // 窗下雨水痕
  for(let f = 0; f < floors-1; f++){
    const sy = py(f*FH + 0.78);
    for(let b = 0; b < bays; b++){
      for(const cx of [b*BW + 1.30, b*BW + 3.20]){
        const gr = g.createLinearGradient(0, sy, 0, sy + 0.78*PX);
        gr.addColorStop(0, 'rgba(66,60,48,.22)');
        gr.addColorStop(1, 'rgba(66,60,48,0)');
        g.fillStyle = gr; g.fillRect((cx - 0.5)*PX, sy, 0.30*PX, 0.78*PX);
      }
    }
  }
  // 底部污渍带（贴近柱廊顶板）
  const gb = g.createLinearGradient(0, py(0) - 0.95*PX, 0, py(0));
  gb.addColorStop(0, 'rgba(58,52,42,0)');
  gb.addColorStop(1, 'rgba(58,52,42,.24)');
  g.fillStyle = gb; g.fillRect(0, py(0) - 0.95*PX, c.width, 0.95*PX);

  // 顶部檐口
  const cy0 = py(H);''')

# ---------- 12. 路灯：三头欧式玻璃灯 ----------
rep_re(r"  // 顶部横臂 \+ 双灯.*?tip\.position\.set\(sx, topY \+ 0\.53, 0\); g\.add\(tip\);\n  \}",
r'''  // 顶部：三头欧式玻璃灯（照片中的多头灯）
  const topY = 0.75 + H;
  const arm2 = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 1.10, 6), mat);
  arm2.rotation.z = Math.PI/2; arm2.position.y = topY + 0.28; g.add(arm2);
  // 卷涡装饰
  for(const sx of [-0.27, 0.27]){
    const sc = new THREE.Mesh(new THREE.TorusGeometry(0.16, 0.022, 6, 14), mat);
    sc.position.set(sx, topY + 0.12, 0); g.add(sc);
  }
  const glassM = new THREE.MeshStandardMaterial({ color:0xfff2cc, emissive:0xffd28a,
    emissiveIntensity:1.1, roughness:.25, transparent:true, opacity:.88 });

  for(const [hx, hy] of [[-0.52, -0.02], [0.52, -0.02], [0, 0.58]]){
    const lan = new THREE.Group();
    const gl = new THREE.Mesh(new THREE.CylinderGeometry(0.155, 0.115, 0.34, 6), glassM);
    lan.add(gl);
    const capT = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.19, 0.13, 6), mat);
    capT.position.y = 0.235; lan.add(capT);
    const capB = new THREE.Mesh(new THREE.CylinderGeometry(0.125, 0.07, 0.08, 6), mat);
    capB.position.y = -0.21; lan.add(capB);
    const tip = new THREE.Mesh(new THREE.SphereGeometry(0.05, 6, 5), mat);
    tip.position.y = 0.33; lan.add(tip);
    for(let k = 0; k < 6; k++){
      const a = k/6*Math.PI*2;
      const bar = new THREE.Mesh(new THREE.BoxGeometry(0.018, 0.34, 0.018), mat);
      bar.position.set(Math.cos(a)*0.146, 0, Math.sin(a)*0.146);
      lan.add(bar);
    }
    lan.position.set(hx, topY + hy, 0);
    g.add(lan);
  }''')

# ---------- 13. 大排档：深色篷布 + 波浪垂边 + 斜撑 ----------
rep("    const roof = new THREE.Mesh(new THREE.PlaneGeometry(lenZ + 0.3, slopeL + 0.1), M.tarpW);",
    "    const roof = new THREE.Mesh(new THREE.PlaneGeometry(lenZ + 0.3, slopeL + 0.1), M.tarpD);")
rep('''  // 屋脊
  const ridge = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.07, lenZ + 0.3), M.metal);
  ridge.position.set(0, H + rise, 0); g.add(ridge);''',
'''  // 屋脊
  const ridge = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.07, lenZ + 0.3), M.metal);
  ridge.position.set(0, H + rise, 0); g.add(ridge);

  // 檐口波浪垂边
  for(const s of [-1, 1]){
    const vl = new THREE.Mesh(new THREE.PlaneGeometry(lenZ + 0.3, 0.36), M.valance);
    vl.position.set(s*(hw + 0.03), H - 0.16, 0);
    vl.rotation.y = Math.PI/2;
    g.add(vl);
  }
  // 两端钢架斜撑
  for(const sz of [-hl, hl]){
    for(const d of [-1, 1]){
      const br = new THREE.Mesh(new THREE.BoxGeometry(Math.hypot(depX, 1.5), 0.035, 0.035), M.metal);
      br.position.set(0, H - 0.75, sz);
      br.rotation.z = d * Math.atan2(1.5, depX);
      g.add(br);
    }
  }''')

# 白色小棚的垂边换成有波浪的
rep('''    // 檐口垂布
    for(const s of [-1, 1]){
      const fl = new THREE.Mesh(new THREE.PlaneGeometry(lenZ + 0.35, 0.28), M.tarpW);''',
'''    // 檐口垂布
    for(const s of [-1, 1]){
      const fl = new THREE.Mesh(new THREE.PlaneGeometry(lenZ + 0.35, 0.34), M.valanceW);''')

# ---------- 14. 竖幅招牌 / 侧挂灯箱 ----------
rep('''/* ============================================================
   13. 遮阳伞''', '''/* 竖幅招牌（照片中的绿色 / 蓝色竖条幅） */
function makeBanner(side, z, text, bg, fg, yTop){
  const W = 0.72, H = 2.7;
  const c = cvs(144, 540), g = c.getContext('2d');
  g.fillStyle = bg; g.fillRect(0, 0, 144, 540);
  g.strokeStyle = 'rgba(255,255,255,.55)'; g.lineWidth = 4;
  g.strokeRect(8, 8, 128, 524);
  g.fillStyle = fg; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.font = 'bold 72px "Microsoft YaHei","PingFang SC",sans-serif';
  const chars = text.split('');
  const step = Math.min(98, 460 / chars.length);
  let ty = 270 - step*(chars.length - 1)/2;
  chars.forEach(ch => { g.fillText(ch, 72, ty); ty += step; });
  const t = new THREE.CanvasTexture(c);
  t.encoding = THREE.sRGBEncoding; t.anisotropy = MAXANI;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(W, H),
    new THREE.MeshBasicMaterial({ map:t, side:THREE.DoubleSide }));
  m.position.set(side*(CFG.SX - 0.34), yTop - H/2, z);
  m.rotation.y = side < 0 ? Math.PI/2 : -Math.PI/2;
  scene.add(m);
  box(0.36, 0.05, 0.05, M.iron, side*(CFG.SX - 0.17), yTop + 0.05, z);
  box(0.36, 0.05, 0.05, M.iron, side*(CFG.SX - 0.17), yTop - H - 0.05, z);
}

/* 侧挂灯箱招牌（垂直于立面，沿街走时最显眼） */
function makeBlade(side, z, text, bg, fg, yMid){
  const S = 0.92;
  const c = cvs(256, 256), g = c.getContext('2d');
  g.fillStyle = bg; g.fillRect(0, 0, 256, 256);
  g.strokeStyle = 'rgba(255,255,255,.6)'; g.lineWidth = 6;
  g.strokeRect(10, 10, 236, 236);
  g.fillStyle = fg; g.textAlign = 'center'; g.textBaseline = 'middle';
  const chars = text.split('');
  const fs = chars.length > 3 ? 62 : 78;
  g.font = 'bold ' + fs + 'px "Microsoft YaHei","PingFang SC",sans-serif';
  if(chars.length <= 2){
    chars.forEach((ch, i) => g.fillText(ch, 128, 128 + (i - (chars.length-1)/2)*fs*1.05));
  } else {
    g.fillText(chars.slice(0, 2).join(''), 128, 96);
    g.fillText(chars.slice(2, 4).join(''), 128, 176);
  }
  const t = new THREE.CanvasTexture(c);
  t.encoding = THREE.sRGBEncoding; t.anisotropy = MAXANI;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(S, S),
    new THREE.MeshBasicMaterial({ map:t, side:THREE.DoubleSide }));
  m.position.set(side*(CFG.SX - 0.62), yMid, z);
  scene.add(m);
  box(0.62, 0.05, 0.05, M.iron, side*(CFG.SX - 0.31), yMid + S/2 + 0.04, z);
  box(0.62, 0.05, 0.05, M.iron, side*(CFG.SX - 0.31), yMid - S/2 - 0.04, z);
}

/* ============================================================
   13. 遮阳伞''')

# ---------- 15. 街道布置 ----------
rep("  makeStall(-(EDGE - 2.5), -27, 11, 4.4,  1);\n  makeStall( EDGE - 2.5,  15, 11, 4.4, -1);",
    "  makeStall(-(EDGE - 2.2), -27, 11, 3.9,  1);\n  makeStall( EDGE - 2.2,  15, 11, 3.9, -1);")

rep('''  // 遮阳伞
  makeUmbrella(-(EDGE - 1.55), -37.5, 0x9a9384);
  makeUmbrella( EDGE - 1.55, -33.5, 0x6f7a6a);
  makeUmbrella(-(EDGE - 1.55),  24.5, 0x8a8070);
  makeUmbrella( EDGE - 1.55,  45.0, 0x9a9384);''',
'''  // 遮阳伞（照片中的红色 / 墨绿伞）
  makeUmbrella(-(EDGE - 1.55), -37.5, 0xa82a2c);
  makeUmbrella( EDGE - 1.55, -33.5, 0x2f4a3a);
  makeUmbrella(-(EDGE - 1.55),  24.5, 0xa82a2c);
  makeUmbrella( EDGE - 1.55,  45.0, 0x9a9384);

  // 竖幅招牌 / 侧挂灯箱
  makeBanner(-1, -19.5, '康澳台球', '#1f7a4c', '#ffffff', 9.6);
  makeBanner( 1,   4.0, '南洋咖啡', '#1d4f86', '#f2dc9a', 9.4);
  makeBanner(-1,  34.0, '椰香清补凉', '#17805e', '#ffffff', 9.6);
  makeBanner( 1, -36.0, '港式烧腊', '#9c1c1c', '#ffe08a', 9.4);
  makeBlade(-1, -32.0, '猪脚饭', '#b8202a', '#ffe9a8', 5.4);
  makeBlade( 1, -13.5, '清补凉', '#17805e', '#ffffff', 5.4);
  makeBlade(-1,   6.5, '烧腊', '#8c1a1a', '#ffd94a', 5.5);
  makeBlade( 1,  26.0, '咖啡', '#22496a', '#f0d890', 5.4);''')

rep("  PEOPLE.forEach(([x, z, ry], i) => makePerson(x, z, ry, i + 3));",
    "  PEOPLE.forEach(([x, z, ry], i) => makePerson(x*0.82, z, ry, i + 3));")

io.open(P, 'w', encoding='utf-8').write(html)
print('OK  %d -> %d bytes' % (orig_len, len(html)))
