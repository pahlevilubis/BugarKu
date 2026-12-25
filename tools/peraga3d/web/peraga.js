/* Peraga 3D BugarKu — WebGL2. Logika & shader sama dengan versi Android (Peraga3D.kt). */
'use strict';
const P3 = (() => {
  const D2R = Math.PI / 180;
  // ── matriks 4x4 kolom-mayor ──
  const mul = (a, b) => { const o = new Float32Array(16); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) { let s = 0; for (let k = 0; k < 4; k++) s += a[k * 4 + r] * b[c * 4 + k]; o[c * 4 + r] = s; } return o; };
  const persp = (fovy, asp, n, f) => { const t = 1 / Math.tan(fovy / 2), o = new Float32Array(16); o[0] = t / asp; o[5] = t; o[10] = (f + n) / (n - f); o[11] = -1; o[14] = 2 * f * n / (n - f); return o; };
  const orto = (w, h, n, f) => { const o = new Float32Array(16); o[0] = 1 / w; o[5] = 1 / h; o[10] = -2 / (f - n); o[14] = -(f + n) / (f - n); o[15] = 1; return o; };
  const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const crs = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const nrm = a => { const l = Math.hypot(...a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
  const lihat = (eye, at, up) => { const z = nrm(sub(eye, at)), x = nrm(crs(up, z)), y = crs(z, x); return new Float32Array([x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -dot(x, eye), -dot(y, eye), -dot(z, eye), 1]); };
  const arah = (yaw, el) => [Math.cos(yaw) * Math.cos(el), Math.sin(yaw) * Math.cos(el), Math.sin(el)];

  function bacaModel(buf) {
    const dv = new DataView(buf); const nV = dv.getUint32(4, true), nI = dv.getUint32(8, true), nB = dv.getUint32(12, true), nG = dv.getUint32(16, true);
    let o = 20; const kt = new Float32Array(buf, o, 10); o += 40;
    const naya = dv.getUint8(3) === 51;   // BPM3: peraga anime
    let grup, jenis = null; if (naya) { const a = new Uint32Array(buf, o, nG * 2); o += 8 * nG; grup = new Uint32Array(nG); jenis = new Uint32Array(nG); for (let i = 0; i < nG; i++) { grup[i] = a[i * 2]; jenis[i] = a[i * 2 + 1]; } } else { grup = new Uint32Array(buf, o, nG); o += 4 * nG; }
    const kepala = new Float32Array(buf, o, nB * 3); o += nB * 12;
    const induk = new Int8Array(buf, o, nB); o += (nB + 3) & ~3;
    const v = new Uint8Array(buf, o, nV * 24); o += nV * 24;
    const idx = new Uint16Array(buf, o, nI); let morf = null;
    if (naya) { o += (nI * 2 + 3) & ~3; const n = dv.getUint32(o, true), nT = dv.getUint32(o + 4, true); o += 8; const sk = new Float32Array(buf.slice(o, o + n * 4)); o += n * 4; morf = { n, nT, sk, d: new Int8Array(buf, o, n * nT * 4) }; }
    return { nV, nI, nB, kt, grup, kepala, induk, v, idx, naya, jenis, morf };
  }
  function bacaBenda(buf) {
    const dv = new DataView(buf); const n = dv.getUint32(4, true); let o = 8; const out = [];
    for (let i = 0; i < n; i++) { const nV = dv.getUint32(o, true), nI = dv.getUint32(o + 4, true); o += 8; const v = new Uint8Array(buf.slice(o, o + nV * 20)); o += nV * 20; const idx = new Uint16Array(buf.slice(o, o + nI * 2)); o += (nI * 2 + 3) & ~3; out.push({ nV, nI, v, idx }); }
    return out;
  }
  function bacaGerak(buf) {
    const dv = new DataView(buf); const n = dv.getUint32(4, true), nB = dv.getUint32(8, true); let o = 12; const out = {};
    for (let i = 0; i < n; i++) {
      const pj = dv.getUint8(o++); let id = ''; for (let k = 0; k < pj; k++) id += String.fromCharCode(dv.getUint8(o++)); o = (o + 3) & ~3;
      const nf = dv.getUint16(o, true), fps = dv.getUint16(o + 2, true), nBenda = dv.getUint16(o + 4, true), nA = dv.getUint16(o + 6, true); o += 8;
      const kam = new Float32Array(buf.slice(o, o + 32)); o += 32;   // yaw, pitch, pusat xyz, setengah ukuran xyz
      const benda = []; for (let k = 0; k < nBenda; k++) { const mesh = dv.getInt16(o, true), tul = dv.getInt16(o + 2, true); o += 4; benda.push({ mesh, tul, m: new Float32Array(buf.slice(o, o + 48)) }); o += 48; }
      const jenis = new Uint8Array(buf.slice(o, o + nB)); o += (nB + 3) & ~3;
      const akar = new Int16Array(buf.slice(o, o + nf * 6)); o += (nf * 6 + 3) & ~3;
      const diam = new Int16Array(buf.slice(o, o + (nB - nA) * 8)); o += (nB - nA) * 8;
      const gerak = new Int16Array(buf.slice(o, o + nf * nA * 8)); o += nf * nA * 8;
      out[id] = { id, nf, fps, kam, benda, jenis, akar, diam, gerak, nA };
    }
    return out;
  }
  /** Hitung matriks 3x4 tiap tulang (baris) untuk posisi frame pecahan. */
  function pose(model, g, pos, M) {
    const nB = model.nB, K = model.kepala, nf = g.nf; const i0 = ((Math.floor(pos) % nf) + nf) % nf, i1 = (i0 + 1) % nf, a = pos - Math.floor(pos);
    const Q = pose.Q || (pose.Q = new Float32Array(4 * 128)), T = pose.T || (pose.T = new Float32Array(3 * 128));
    let di = 0, ai = 0;
    for (let b = 0; b < nB; b++) {
      let x, y, z, w;
      if (g.jenis[b]) { const p = (i0 * g.nA + ai) * 4, q = (i1 * g.nA + ai) * 4; ai++; const A = g.gerak; const s = (A[p] * A[q] + A[p + 1] * A[q + 1] + A[p + 2] * A[q + 2] + A[p + 3] * A[q + 3]) < 0 ? -1 : 1; x = A[p] + (s * A[q] - A[p]) * a; y = A[p + 1] + (s * A[q + 1] - A[p + 1]) * a; z = A[p + 2] + (s * A[q + 2] - A[p + 2]) * a; w = A[p + 3] + (s * A[q + 3] - A[p + 3]) * a; }
      else { const p = di * 4; di++; x = g.diam[p]; y = g.diam[p + 1]; z = g.diam[p + 2]; w = g.diam[p + 3]; }
      const l = 1 / Math.hypot(x, y, z, w); x *= l; y *= l; z *= l; w *= l;
      const par = model.induk[b]; let X = x, Y = y, Z = z, W = w, tx, ty, tz;
      if (par < 0) { const u = 0.01; tx = (g.akar[i0 * 3] + (g.akar[i1 * 3] - g.akar[i0 * 3]) * a) * u; ty = (g.akar[i0 * 3 + 1] + (g.akar[i1 * 3 + 1] - g.akar[i0 * 3 + 1]) * a) * u; tz = (g.akar[i0 * 3 + 2] + (g.akar[i1 * 3 + 2] - g.akar[i0 * 3 + 2]) * a) * u; }
      else {
        const px = Q[par * 4], py = Q[par * 4 + 1], pz = Q[par * 4 + 2], pw = Q[par * 4 + 3];
        X = pw * x + px * w + py * z - pz * y; Y = pw * y - px * z + py * w + pz * x; Z = pw * z + px * y - py * x + pz * w; W = pw * w - px * x - py * y - pz * z;
        const ox = K[b * 3] - K[par * 3], oy = K[b * 3 + 1] - K[par * 3 + 1], oz = K[b * 3 + 2] - K[par * 3 + 2];
        const cx = py * oz - pz * oy, cy = pz * ox - px * oz, cz = px * oy - py * ox;
        tx = T[par * 3] + ox + 2 * (pw * cx + py * cz - pz * cy); ty = T[par * 3 + 1] + oy + 2 * (pw * cy + pz * cx - px * cz); tz = T[par * 3 + 2] + oz + 2 * (pw * cz + px * cy - py * cx);
      }
      Q[b * 4] = X; Q[b * 4 + 1] = Y; Q[b * 4 + 2] = Z; Q[b * 4 + 3] = W; T[b * 3] = tx; T[b * 3 + 1] = ty; T[b * 3 + 2] = tz;
      const m = b * 12; const xx = X * X, yy = Y * Y, zz = Z * Z, xy = X * Y, xz = X * Z, yz = Y * Z, wx = W * X, wy = W * Y, wz = W * Z;
      M[m] = 1 - 2 * (yy + zz); M[m + 1] = 2 * (xy - wz); M[m + 2] = 2 * (xz + wy);
      M[m + 4] = 2 * (xy + wz); M[m + 5] = 1 - 2 * (xx + zz); M[m + 6] = 2 * (yz - wx);
      M[m + 8] = 2 * (xz - wy); M[m + 9] = 2 * (yz + wx); M[m + 10] = 1 - 2 * (xx + yy);
      const hx = K[b * 3], hy = K[b * 3 + 1], hz = K[b * 3 + 2];
      M[m + 3] = tx - (M[m] * hx + M[m + 1] * hy + M[m + 2] * hz); M[m + 7] = ty - (M[m + 4] * hx + M[m + 5] * hy + M[m + 6] * hz); M[m + 11] = tz - (M[m + 8] * hx + M[m + 9] * hy + M[m + 10] * hz);
    }
  }

  class Layar {
    constructor(canvas, shader) {
      const gl = this.gl = canvas.getContext('webgl2', { antialias: true, alpha: true, premultipliedAlpha: false, preserveDrawingBuffer: true }); this.kanvas = canvas;
      if (!gl) throw new Error('WebGL2 tidak tersedia');
      const prog = (v, f) => { const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(h) + '\n' + s.slice(0, 200)); gl.attachShader(p, h); } gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p)); const u = {}; const n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); for (let i = 0; i < n; i++) { const a = gl.getActiveUniform(p, i); u[a.name.replace('[0]', '')] = gl.getUniformLocation(p, a.name); } return { p, u }; };
      this.badan = prog(shader['badan.vert'], shader['badan.frag']); this.peta = prog(shader['peta.vert'], shader['peta.frag']); this.benda = prog(shader['benda.vert'], shader['benda.frag']);
      this.petaBenda = prog(shader['benda.vert'], shader['peta.frag']); this.lantai = prog(shader['lantai.vert'], shader['lantai.frag']); this.latar = prog(shader['latar.vert'], shader['latar.frag']); this.anime = prog(shader['anime.vert'], shader['anime.frag']);
      this.N = 1024; this.fb = gl.createFramebuffer(); this.tp = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, this.tp); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.DEPTH_COMPONENT24, this.N, this.N);
      for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE], [gl.TEXTURE_COMPARE_FUNC, gl.LEQUAL]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
      gl.bindFramebuffer(gl.FRAMEBUFFER, this.fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, this.tp, 0); gl.drawBuffers([gl.NONE]); gl.readBuffer(gl.NONE);
      this.NT = 128; this.fb2 = gl.createFramebuffer(); this.tt = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, this.tt); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.DEPTH_COMPONENT16, this.NT, this.NT);
      for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.NEAREST], [gl.TEXTURE_MAG_FILTER, gl.NEAREST], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
      gl.bindFramebuffer(gl.FRAMEBUFFER, this.fb2); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, this.tt, 0); gl.drawBuffers([gl.NONE]); gl.readBuffer(gl.NONE); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      this.segi = gl.createVertexArray(); gl.bindVertexArray(this.segi); const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); gl.bindVertexArray(null);
      this.M = new Float32Array(12 * 68); this.model = {}; this.mesh = [];
    }
    muatModel(nama, buf, gambar) {   // gambar: {badan, badan_n, kepala, kepala_n, rambut?}
      const gl = this.gl, m = bacaModel(buf); m.vao = gl.createVertexArray(); gl.bindVertexArray(m.vao);
      const vb = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, vb);
      // posisi terkuantisasi -> float supaya vertex shader sederhana
      const f = new Float32Array(m.nV * 3), dv = new DataView(m.v.buffer, m.v.byteOffset); const uvf = new Float32Array(m.nV * 2);
      for (let i = 0; i < m.nV; i++) { for (let k = 0; k < 3; k++) f[i * 3 + k] = m.kt[k] + dv.getUint16(i * 24 + k * 2, true) / 65535 * m.kt[3 + k]; for (let k = 0; k < 2; k++) uvf[i * 2 + k] = m.kt[6 + k] + dv.getUint16(i * 24 + 12 + k * 2, true) / 65535 * m.kt[8 + k]; }
      gl.bufferData(gl.ARRAY_BUFFER, f, gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0);
      const ub = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, ub); gl.bufferData(gl.ARRAY_BUFFER, uvf, gl.STATIC_DRAW); gl.enableVertexAttribArray(2); gl.vertexAttribPointer(2, 2, gl.FLOAT, false, 0, 0);
      const ab = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, ab); gl.bufferData(gl.ARRAY_BUFFER, m.v, gl.STATIC_DRAW);
      gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 4, gl.BYTE, true, 24, 8); gl.enableVertexAttribArray(3); gl.vertexAttribPointer(3, 4, gl.UNSIGNED_BYTE, false, 24, 16); gl.enableVertexAttribArray(4); gl.vertexAttribPointer(4, 4, gl.UNSIGNED_BYTE, true, 24, 20);
      const ib = gl.createBuffer(); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ib); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, m.idx, gl.STATIC_DRAW); gl.bindVertexArray(null);
      if (m.naya) {   // susunan kedua untuk muka: posisi yang sama + geseran ekspresi
        m.vaoMuka = gl.createVertexArray(); gl.bindVertexArray(m.vaoMuka); gl.bindBuffer(gl.ARRAY_BUFFER, vb); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0); gl.bindBuffer(gl.ARRAY_BUFFER, ub); gl.enableVertexAttribArray(2); gl.vertexAttribPointer(2, 2, gl.FLOAT, false, 0, 0); gl.bindBuffer(gl.ARRAY_BUFFER, ab); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 4, gl.BYTE, true, 24, 8); gl.enableVertexAttribArray(3); gl.vertexAttribPointer(3, 4, gl.UNSIGNED_BYTE, false, 24, 16); gl.enableVertexAttribArray(4); gl.vertexAttribPointer(4, 4, gl.UNSIGNED_BYTE, true, 24, 20);
        m.morf.vb = gl.createBuffer(); m.morf.a = new Float32Array(m.morf.nT * 3); gl.bindBuffer(gl.ARRAY_BUFFER, m.morf.vb); gl.bufferData(gl.ARRAY_BUFFER, m.morf.a, gl.DYNAMIC_DRAW); gl.enableVertexAttribArray(5); gl.vertexAttribPointer(5, 3, gl.FLOAT, false, 0, 0); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ib); gl.bindVertexArray(null);
      }
      const tex = im => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); const e = gl.getExtension('EXT_texture_filter_anisotropic'); if (e) gl.texParameterf(gl.TEXTURE_2D, e.TEXTURE_MAX_ANISOTROPY_EXT, 4); return t; };
      m.tex = {}; m.peta = {}; for (const k in gambar) if (k.endsWith('_o')) m.peta[k] = this.bacaPeta(gambar[k]); else m.tex[k] = tex(gambar[k]); this.model[nama] = m;
    }
    /** peta otot: R = id1*16+id2, G,B = bobot */
    bacaPeta(im) { const c = document.createElement('canvas'); c.width = im.width; c.height = im.height; const x = c.getContext('2d', { willReadFrequently: true, colorSpace: 'srgb' }); x.drawImage(im, 0, 0); const gl = this.gl, t = gl.createTexture(); return { n: im.width, d: x.getImageData(0, 0, im.width, im.height).data, t, kunci: null }; }
    /** gabungkan bobot otot aktif menjadi satu tekstur abu-abu */
    susunOtot(p, aktif) {
      const gl = this.gl, kunci = aktif ? Array.from(aktif).join() : ''; if (p.kunci === kunci) return p.t; p.kunci = kunci; const n = p.n, d = p.d, o = new Uint8Array(n * n * 2);
      if (aktif) for (let i = 0, k = 0; i < o.length; i += 2, k += 4) { const id = d[k]; if (!id) continue; const p1 = aktif[id >> 4], p2 = aktif[id & 15], a = p1 > 0 ? d[k + 1] : 0, b = p2 > 0 ? d[k + 2] : 0; if (a >= b) { o[i] = a; o[i + 1] = p1 * 255; } else { o[i] = b; o[i + 1] = p2 * 255; } }
      gl.bindTexture(gl.TEXTURE_2D, p.t); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RG8, n, n, 0, gl.RG, gl.UNSIGNED_BYTE, o); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); return p.t;
    }
    muatBenda(buf) {
      const gl = this.gl; for (const b of bacaBenda(buf)) { b.vao = gl.createVertexArray(); gl.bindVertexArray(b.vao); const vb = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, vb); gl.bufferData(gl.ARRAY_BUFFER, b.v, gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 20, 0); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 3, gl.BYTE, true, 20, 12); gl.enableVertexAttribArray(2); gl.vertexAttribPointer(2, 4, gl.UNSIGNED_BYTE, true, 20, 16); const ib = gl.createBuffer(); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ib); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, b.idx, gl.STATIC_DRAW); gl.bindVertexArray(null); this.mesh.push(b); }
    }
    /** o: {model, gerak, pos (frame), yaw, pitch (derajat, tambahan), zoom, otot:Float32Array16, modeOtot, kuatSorot, gelap, transparan} */
    gambar(o) {
      const gl = this.gl, m = this.model[o.model], g = o.gerak, M = this.M; pose(m, g, o.pos, M);
      const W = gl.drawingBufferWidth, H = gl.drawingBufferHeight, asp = W / H; const k = g.kam;
      const yaw0 = k[0] * D2R, yaw = (k[0] + (o.yaw || 0)) * D2R, el = Math.max(1.5, Math.min(75, k[1] + (o.pitch || 0))) * D2R, pusat = [k[2], k[3], k[4]], ukur = [k[5], k[6], k[7]];
      const fov = 24 * D2R; const d = P3.jarak(ukur, yaw0, k[1] * D2R, fov, asp) / (o.zoom || 1); const cv = arah(yaw, el), mata = [pusat[0] + cv[0] * d, pusat[1] + cv[1] * d, pusat[2] + cv[2] * d];
      const VP = mul(persp(fov, asp, d * 0.2, d * 3 + 400), lihat(mata, pusat, [0, 0, 1]));
      // kotak badan tepat di tengah gambar, sedikit ke atas
      let bw = 9, at = -9; for (let i = 0; i < 8; i++) { const x = pusat[0] + (i & 1 ? 1 : -1) * ukur[0], y = pusat[1] + (i & 2 ? 1 : -1) * ukur[1], z = pusat[2] + (i & 4 ? 1 : -1) * ukur[2]; const cy = (VP[1] * x + VP[5] * y + VP[9] * z + VP[13]) / (VP[3] * x + VP[7] * y + VP[11] * z + VP[15]); bw = Math.min(bw, cy); at = Math.max(at, cy); }
      const gsr = -(at + bw) / 2 + Math.min(0.10, Math.max(0, 1 - (at - bw) / 2) * 0.35); for (let c = 0; c < 4; c++) VP[c * 4 + 1] += gsr * VP[c * 4 + 3]; for (let c = 0; c < 4; c++) { VP[c * 4] += (o.geserX || 0) * VP[c * 4 + 3]; VP[c * 4 + 1] += (o.geserY || 0) * VP[c * 4 + 3]; }
      let sisi = 1; for (const b of g.benda) if (b.mesh === 2 && b.m[0] * Math.cos(yaw0 + 40 * D2R) + b.m[4] * Math.sin(yaw0 + 40 * D2R) > -0.1) sisi = -1;
      const yk = yaw; const kunci = arah(yk + sisi * 40 * D2R, 50 * D2R), isi = arah(yk - sisi * 65 * D2R, 25 * D2R), tepi = arah(yk + 180 * D2R, 35 * D2R);
      const R = Math.hypot(...ukur) + 12; const CV = lihat([pusat[0] + kunci[0] * 400, pusat[1] + kunci[1] * 400, pusat[2] + kunci[2] * 400], pusat, [0, 0, 1]); const C = mul(orto(R, R, 400 - R * 1.6, 400 + R * 2.2), CV);
      const rt = Math.max(ukur[0], ukur[1]) + 40, zt = 80; const TV = lihat([pusat[0], pusat[1], -10], [pusat[0], pusat[1], 100], [0, 1, 0]); // dilihat dari bawah: kedalaman = tinggi titik terendah
      const TP = mul(orto(rt, rt, 10, 10 + zt), TV);
      const T = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]];
      const mg = b => { if (b.tul < 0) return b.m; const t = b.tul * 12, a = b.m, r = new Float32Array(12); for (let i = 0; i < 3; i++) for (let j = 0; j < 4; j++) r[i * 4 + j] = M[t + i * 4] * a[j] + M[t + i * 4 + 1] * a[4 + j] + M[t + i * 4 + 2] * a[8 + j] + (j === 3 ? M[t + i * 4 + 3] : 0); return r; };
      const benda = g.benda.filter(b => !(o.sembunyi || []).includes(b.mesh)).map(b => ({ mesh: this.mesh[b.mesh], id: b.mesh, m: mg(b) }));
      const pakai = pr => { gl.useProgram(pr.p); return pr.u; };
      gl.enable(gl.DEPTH_TEST); gl.disable(gl.BLEND); gl.depthMask(true);
      const kedalaman = (fb, n, vp, denganBenda) => { gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.viewport(0, 0, n, n); gl.clear(gl.DEPTH_BUFFER_BIT); let u = pakai(this.peta); gl.uniform4fv(u.uTulang, M); gl.uniformMatrix4fv(u.uVP, false, vp); gl.bindVertexArray(m.vao); gl.drawElements(gl.TRIANGLES, m.nI, gl.UNSIGNED_SHORT, 0); u = pakai(this.petaBenda); gl.uniformMatrix4fv(u.uVP, false, vp); for (const b of benda) { if (b.id === 0 || !denganBenda(b)) continue; gl.uniform4fv(u.uGerak, b.m); gl.bindVertexArray(b.mesh.vao); gl.drawElements(gl.TRIANGLES, b.mesh.nI, gl.UNSIGNED_SHORT, 0); } };
      gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1.5, 3); kedalaman(this.fb, this.N, C, b => b.id !== 2); gl.disable(gl.POLYGON_OFFSET_FILL); kedalaman(this.fb2, this.NT, TP, b => b.id !== 2);
      gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, W, H); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      const mode = [o.modeOtot || 0, o.kuatSorot === undefined ? 0.7 : o.kuatSorot, o.gelap ? 1 : 0, 1]; let u;
      gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, this.tp); gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, this.tt);
      if (!o.transparan) { gl.disable(gl.DEPTH_TEST); u = pakai(this.latar); gl.uniform4fv(u.uMode, mode); gl.bindVertexArray(this.segi); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.enable(gl.DEPTH_TEST); }
      const kt = [pusat[0], pusat[1], rt, zt];
      // lantai
      gl.enable(gl.BLEND); gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false); u = pakai(this.lantai); gl.uniformMatrix4fv(u.uVP, false, VP); gl.uniformMatrix4fv(u.uCahaya, false, C); gl.uniform4fv(u.uLantai, [pusat[0], pusat[1], rt * 1.5, 0]); gl.uniform4fv(u.uKotakTinggi, kt); gl.uniform4fv(u.uMode, mode); gl.uniform1i(u.uPeta, 2); gl.uniform1i(u.uTinggi, 3); gl.bindVertexArray(this.segi); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.depthMask(true); gl.disable(gl.BLEND);
      const gbBenda = (b, tembus) => { u = pakai(this.benda); gl.uniformMatrix4fv(u.uVP, false, VP); gl.uniformMatrix4fv(u.uCahaya, false, C); gl.uniform4fv(u.uGerak, b.m); gl.uniform3fv(u.uMata, mata); gl.uniform3fv(u.uArahKunci, kunci); gl.uniform3fv(u.uArahIsi, isi); gl.uniform4fv(u.uMode, mode); gl.uniform4fv(u.uKotakTinggi, kt); gl.uniform1f(u.uTembus, tembus); gl.uniform1i(u.uPeta, 2); gl.uniform1i(u.uTinggi, 3); gl.bindVertexArray(b.mesh.vao); gl.drawElements(gl.TRIANGLES, b.mesh.nI, gl.UNSIGNED_SHORT, 0); };
      for (const b of benda) if (b.id !== 2 && b.id !== 3) gbBenda(b, 1);
      if (m.naya) { this.gambarNaya(o, m, M, VP, C, mata, kunci, tepi, mode, fov); gl.enable(gl.BLEND); for (const b of benda) if (b.id === 3) gbBenda(b, 1); for (const b of benda) if (b.id === 2) { const s = b.m[0] * cv[0] + b.m[4] * cv[1]; gl.enable(gl.CULL_FACE); gbBenda(b, s > 0.02 ? 0.16 : 1); gl.disable(gl.CULL_FACE); } gl.disable(gl.BLEND); gl.bindVertexArray(null); return; }
      // badan
      u = pakai(this.badan); gl.uniform4fv(u.uTulang, M); gl.uniformMatrix4fv(u.uVP, false, VP); gl.uniformMatrix4fv(u.uCahaya, false, C); gl.uniform3fv(u.uMata, mata); gl.uniform3fv(u.uArahKunci, kunci); gl.uniform3fv(u.uArahIsi, isi); gl.uniform3fv(u.uArahTepi, tepi); gl.uniform1i(u.uWarna, 0); gl.uniform1i(u.uDetail, 1); gl.uniform1i(u.uPeta, 2); gl.uniform1i(u.uOtot, 4); gl.bindVertexArray(m.vao);
      gl.enable(gl.CULL_FACE); let mulai = 0; ['badan', 'kepala', 'rambut', 'rambut'].forEach((nm, i) => { if (i >= m.grup.length || (i === 3 && mode[0] > 0.5)) return; const rambut = i >= 2; gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, m.tex[nm]); if (!rambut) { gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, m.tex[nm + '_n']); gl.activeTexture(gl.TEXTURE4); this.susunOtot(m.peta[nm + '_o'], o.otot); gl.bindTexture(gl.TEXTURE_2D, m.peta[nm + '_o'].t); } gl.uniform4fv(u.uMode, [mode[0], mode[1], mode[2], rambut ? 0 : 1]);
        if (rambut) { gl.disable(gl.CULL_FACE); if (!o.transparan) { gl.enable(gl.SAMPLE_ALPHA_TO_COVERAGE); gl.colorMask(true, true, true, false); } gl.uniform1f(u.uAlfa, o.transparan ? -0.32 : 0.30); } else gl.uniform1f(u.uAlfa, 0); gl.drawElements(gl.TRIANGLES, m.grup[i], gl.UNSIGNED_SHORT, mulai * 2); mulai += m.grup[i]; if (rambut) { gl.disable(gl.SAMPLE_ALPHA_TO_COVERAGE); gl.colorMask(true, true, true, true); } });
      gl.disable(gl.CULL_FACE);
      // benda tembus pandang terakhir: botol, dinding
      gl.enable(gl.BLEND); for (const b of benda) if (b.id === 3) gbBenda(b, 1); for (const b of benda) if (b.id === 2) { const nx = b.m[0], ny = b.m[4]; const s = nx * cv[0] + ny * cv[1]; gl.enable(gl.CULL_FACE); gbBenda(b, s > 0.02 ? 0.16 : 1); gl.disable(gl.CULL_FACE); } gl.disable(gl.BLEND);
      gl.bindVertexArray(null);
    }
  }
  /** Naya: isi dua tingkat terang, lalu garis tepi (selubung dibalik), lalu mata & alis. morf = [[nomor, bobot], ..] */
  Layar.prototype.gambarNaya = function (o, m, M, VP, C, mata, kunci, tepi, mode, fov) {
    const gl = this.gl, F = m.morf; F.a.fill(0); for (const [k, b] of (o.morf || [])) { const q = b * F.sk[k] / 127, d = F.d, a = k * F.nT * 4; for (let i = 0; i < F.nT; i++) { F.a[i * 3] += d[a + i * 4] * q; F.a[i * 3 + 1] += d[a + i * 4 + 1] * q; F.a[i * 3 + 2] += d[a + i * 4 + 2] * q; } } gl.bindBuffer(gl.ARRAY_BUFFER, F.vb); gl.bufferSubData(gl.ARRAY_BUFFER, 0, F.a);
    gl.useProgram(this.anime.p); const u = this.anime.u; gl.uniform4fv(u.uTulang, M); gl.uniformMatrix4fv(u.uVP, false, VP); gl.uniformMatrix4fv(u.uCahaya, false, C); gl.uniform3fv(u.uMata, mata); gl.uniform3fv(u.uArahKunci, kunci); gl.uniform3fv(u.uArahTepi, tepi); gl.uniform1i(u.uWarna, 0); gl.uniform1i(u.uPeta, 2); gl.uniform1i(u.uOtot, 4);
    const TX = ['badan', 'baju', 'lain', 'muka', 'rambut', 'muka'], JN = [[1, 0, 0, 1], [1, 0, 0, 1], [1, 0, 0, 0], [-1, 0, 0, 0], [.75, 1, 0, 0], [0, 0, 1, 0]];
    const satu = (i, a, garis) => { const j = m.jenis[i], kain = j === 1; gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, m.tex[TX[j]]); if (j < 2) { gl.activeTexture(gl.TEXTURE4); if (m.peta.badan_o) { this.susunOtot(m.peta.badan_o, o.otot); gl.bindTexture(gl.TEXTURE_2D, m.peta.badan_o.t); } } gl.uniform4fv(u.uJenis, j < 2 && !m.peta.badan_o ? [1, 0, 0, 0] : JN[j]); gl.uniform1f(u.uAlfa, kain ? (o.transparan ? 2 : 1) : 0); gl.uniform4fv(u.uMode, [mode[0], mode[1], mode[2], garis ? 1 : 0]);
      gl.bindVertexArray(j === 3 || j === 5 ? m.vaoMuka : m.vao); if (kain && !o.transparan) { gl.enable(gl.SAMPLE_ALPHA_TO_COVERAGE); gl.colorMask(true, true, true, false); } gl.drawElements(gl.TRIANGLES, m.grup[i], gl.UNSIGNED_SHORT, a * 2); if (kain) { gl.disable(gl.SAMPLE_ALPHA_TO_COVERAGE); gl.colorMask(true, true, true, true); } };
    gl.uniform1f(u.uGaris, 0); let a = 0; const awal = []; for (let i = 0; i < m.grup.length; i++) { awal.push(a); a += m.grup[i]; }
    for (let i = 0; i < 5; i++) { if (m.jenis[i] === 1) gl.disable(gl.CULL_FACE); else gl.enable(gl.CULL_FACE); satu(i, awal[i], false); }
    gl.enable(gl.CULL_FACE); gl.cullFace(gl.FRONT); gl.uniform1f(u.uGaris, 2 * Math.tan(fov / 2) * (o.tebalGaris === undefined ? 0.0021 : o.tebalGaris)); for (let i = 0; i < 5; i++) satu(i, awal[i], true); gl.cullFace(gl.BACK); gl.uniform1f(u.uGaris, 0);
    gl.disable(gl.CULL_FACE); gl.enable(gl.BLEND); gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ONE, gl.ONE_MINUS_SRC_ALPHA); satu(5, awal[5], false); gl.disable(gl.BLEND);
  };
  /** Jarak kamera supaya kotak badan muat di layar. */
  function jarak(uk, yaw, el, fov, asp) {
    const c = arah(yaw, el), z = c, x = nrm(crs([0, 0, 1], z)), y = crs(z, x); const ty = Math.tan(fov / 2) * 0.90, tx = ty * asp; let d = 0;
    for (let i = 0; i < 8; i++) { const p = [(i & 1 ? 1 : -1) * uk[0], (i & 2 ? 1 : -1) * uk[1], (i & 4 ? 1 : -1) * uk[2]]; const px = Math.abs(dot(p, x)), py = Math.abs(dot(p, y)), pz = dot(p, z); d = Math.max(d, px / tx + pz, py / ty + pz); }
    return d;
  }
  return { Layar, bacaModel, bacaGerak, jarak };
})();
if (typeof module !== 'undefined') module.exports = P3;
