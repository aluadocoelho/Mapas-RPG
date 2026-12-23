"""Monta neural/erosao.rs e grava os bytes em js/erosao-wasm.js. Precisa do Rust com o alvo wasm32-unknown-unknown."""
import base64, os, subprocess, tempfile
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T = os.path.join(tempfile.gettempdir(), 'erosao.wasm')
subprocess.run(['rustc', '--target', 'wasm32-unknown-unknown', '--crate-type', 'cdylib', '--edition', '2021', '-C', 'opt-level=3', '-C', 'target-feature=+simd128', '-C', 'panic=abort', '-C', 'lto=fat', '-C', 'strip=symbols', '-o', T, os.path.join(R, 'neural', 'erosao.rs')], check=True)
b = open(T, 'rb').read(); open(os.path.join(R, 'js', 'erosao-wasm.js'), 'w', encoding='utf-8').write("/* A rede de erosão para o processador (neural/erosao.rs), montada por neural/monta_wasm.py. Não editar à mão. */\nM.EROSAO_WASM='" + base64.b64encode(b).decode() + "';\n"); print(len(b), 'bytes')
