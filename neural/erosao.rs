// A rede de erosão para o processador, com SIMD: serve ao computador sem placa de vídeo.
// Dá o mesmo resultado que os sombreadores ENTRADA, REDE e SAIDA de js/motor.js.
// Montar: python neural/monta_wasm.py
use std::arch::wasm32::*;
const D: [i32; 8] = [1, 1, 2, 4, 8, 4, 2, 1];
static mut PES: Vec<f32> = Vec::new(); static mut H: Vec<f32> = Vec::new(); static mut SAI: Vec<f32> = Vec::new(); static mut A: Vec<f32> = Vec::new(); static mut B: Vec<f32> = Vec::new();
fn h1(x: i32, y: i32, s: i32) -> f32 { let a = (x.wrapping_add(s * 131 + 40000) as u32).wrapping_mul(1597334677); let b = (y.wrapping_add(s * 719 + 40000) as u32).wrapping_mul(3812015801); let n = (a ^ b).wrapping_mul(1597334677); ((n ^ (n >> 15)) & 0xffffff) as f32 / 16777215. }
#[no_mangle] #[allow(static_mut_refs)] pub unsafe extern "C" fn pesos(n: usize) -> *mut f32 { PES.resize(n, 0.); PES.as_mut_ptr() }
#[no_mangle] #[allow(static_mut_refs)] pub unsafe extern "C" fn altura(n: usize) -> *mut f32 { H.resize(n, 0.); H.as_mut_ptr() }
// soma em o o ruído em gradiente de quatro oitavas (fbg do GLSL)
fn ruido(o: &mut [f32], w: i32, h: i32, ox: f32, oy: f32, sem: i32) {
    let mut a = 1f32; let mut t = 0f32; let mut e = 1f32; for _ in 0..4 { t += a; a *= 0.55; } a = 1.;
    for k in 0..4 {
        let co = |i: i32, o: f32| (i as f32 + 0.5 + o) / 16. * e; let xs: Vec<(i32, f32, f32)> = (0..w).map(|i| { let x = co(i, ox); let c = x.floor(); let f = x - c; (c as i32, f, f * f * f * (f * (f * 6. - 15.) + 10.)) }).collect(); let x0 = xs[0].0; let n = (xs[w as usize - 1].0 - x0 + 2) as usize;
        let linha = |y: i32| -> Vec<(f32, f32)> { (0..n).map(|i| { let g = h1(x0 + i as i32, y, sem + k) * 6.28318; (g.cos(), g.sin()) }).collect() }; let mut cy = i32::MIN; let mut l0 = vec![]; let mut l1 = vec![];
        for j in 0..h { let y = co(j, oy); let c = y.floor(); let f = y - c; let v = f * f * f * (f * (f * 6. - 15.) + 10.); if c as i32 != cy { l0 = if cy != i32::MIN && c as i32 == cy + 1 { std::mem::take(&mut l1) } else { linha(c as i32) }; cy = c as i32; l1 = linha(cy + 1); }
            for i in 0..w as usize { let (c, g, u) = xs[i]; let q = (c - x0) as usize; let d = |p: (f32, f32), x: f32, y: f32| p.0 * x + p.1 * y; let (p, q2, r, s) = (d(l0[q], g, f), d(l0[q + 1], g - 1., f), d(l1[q], g, f - 1.), d(l1[q + 1], g - 1., f - 1.)); let m = p + (q2 - p) * u; let n = r + (s - r) * u; o[(j * w) as usize + i] += 1.41 * (m + (n - m) * v) * a / t; } }
        a *= 0.55; e *= 2.;
    }
}
/* A folha recebida tem w x h pontos; sai o retângulo [x0,x1) x [y0,y1) dela. Onde a folha encosta na borda do mapa, a borda se repete. */
#[no_mangle] #[allow(static_mut_refs)] pub unsafe extern "C" fn erosao(w: i32, h: i32, x0: i32, y0: i32, x1: i32, y1: i32, ox: f32, oy: f32, sem: i32) -> *const f32 {
    let n = (w * h) as usize; A.resize(n * 16, 0.); B.resize(n * 16, 0.); let mut r = vec![0f32; n]; ruido(&mut r, w, h, ox, oy, sem);
    let at = |x: i32, y: i32| H[(y.clamp(0, h - 1) * w + x.clamp(0, w - 1)) as usize].max(0.);
    for y in 0..h { for x in 0..w { let k = (y * w + x) as usize; let a = k * 16; A[a] = at(x, y) / 3.; A[a + 1] = r[k] * 1.6; A[a + 2] = (at(x + 1, y) - at(x - 1, y)) * 3.; A[a + 3] = (at(x, y + 1) - at(x, y - 1)) * 3.; } }
    let mut mg: i32 = D.iter().sum(); let mut p = PES.as_ptr(); let (mut de, mut pa) = (A.as_ptr(), B.as_mut_ptr()); let dec = f32x4_splat(0.1); let zero = f32x4_splat(0.);
    for (k, d) in D.iter().enumerate() {
        mg -= d; let ci = if k > 0 { 16 } else { 4 }; let b = p.add(9 * ci * 16); let (bx, by, cx, cy) = ((x0 - mg).max(0), (y0 - mg).max(0), (x1 + mg).min(w), (y1 + mg).min(h));
        for y in by..cy { for x in bx..cx {
            let q = pa.add(((y * w + x) * 16) as usize); let mut s = [v128_load(b as *const v128), v128_load(b.add(4) as *const v128), v128_load(b.add(8) as *const v128), v128_load(b.add(12) as *const v128)]; let mut c = p;
            for v in 0..9 { let u = de.add((((y + (v / 3 - 1) * d).clamp(0, h - 1) * w + (x + (v % 3 - 1) * d).clamp(0, w - 1)) * 16) as usize);
                for e in 0..ci { let z = v128_load32_splat(u.add(e) as *const u32); for g in 0..4 { s[g] = f32x4_add(s[g], f32x4_mul(z, v128_load(c.add(g * 4) as *const v128))); } c = c.add(16); } }
            let u = de.add(((y * w + x) * 16) as usize); for g in 0..4 { if k > 0 { s[g] = f32x4_add(s[g], v128_load(u.add(g * 4) as *const v128)); } let m = f32x4_ge(s[g], zero); v128_store(q.add(g * 4) as *mut v128, v128_bitselect(s[g], f32x4_mul(s[g], dec), m)); }
        } }
        p = b.add(16); let t = de as *mut f32; de = pa; pa = t;
    }
    SAI.resize(((x1 - x0) * (y1 - y0)) as usize, 0.); let mut o = 0;
    for y in y0..y1 { for x in x0..x1 { let q = de.add(((y * w + x) * 16) as usize); let mut d = *p.add(16); for s in 0..16 { d += *q.add(s) * *p.add(s); } let t = ((at(x, y) - 0.02) / 0.33).clamp(0., 1.); SAI[o] = d * t * t * (3. - 2. * t); o += 1; } }
    SAI.as_ptr()
}
