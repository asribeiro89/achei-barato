"""AB-03. Regressão estática e visual offline. Executar com Python e Chrome do CI."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from urllib.parse import urlsplit

MOTOR = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MOTOR))
import validar_tamandua as trava

RAIZ = MOTOR.parent


class Contrato(unittest.TestCase):
    def test_classes_extras(self):
        pagina = (RAIZ / "index.html").read_text(encoding="utf-8")
        outro = "<section class='feature hero'><div class='hero-box extra'></div></section>"
        erros = trava.problemas_pagina(pagina.replace("</main>", outro + "</main>"), "index")
        self.assertTrue(any("hero" in erro for erro in erros), erros)

    def test_mascote_css(self):
        with tempfile.TemporaryDirectory() as pasta:
            raiz = pathlib.Path(pasta)
            css = (RAIZ / "estilo.css").read_text(encoding="utf-8")
            for regra, falha in [
                (".hero:not(.hero-compact) .hero-box::after{background-image:none!important}", True),
                (".top .brand::before{background-image:none!important}", True),
                ("@media(max-width:680px){.hero .hero-box::after{content:none!important}}", True),
                (".hero .hero-box::after{opacity:0.95}", False),
            ]:
                with self.subTest(regra=regra):
                    (raiz / "estilo.css").write_text(css + regra, encoding="utf-8")
                    self.assertEqual(bool(trava.problemas_visibilidade_css(raiz)), falha)


# Um iframe com largura exata evita o limite mínimo da janela do Chrome.
# A página recebe seu CSS e script reais. O CSP bloqueia recursos externos.
PROVA = r"""<!doctype html><meta charset="utf-8"><body><script>
async function testar(path, width) {
  const frame = document.createElement('iframe');
  frame.width = width;
  frame.height = 980;
  frame.src = '/' + path;
  await new Promise(resolve => { frame.onload = resolve; document.body.append(frame); });
  const w = frame.contentWindow, d = frame.contentDocument;
  const check = (ok, what) => {if(!ok) throw Error(path + ' ' + width + ': ' + what)};
  check(w.innerWidth === width, 'largura incorreta');
  const compact = path === 'baixou-hoje.html';
  const target = compact ? 'tamandua.webp' : 'tamandua-busca.webp';
  const img = new Image();
  img.src = '/' + target;
  await img.decode();
  function conferir() {
    check(d.querySelectorAll('.hero').length === 1 &&
          d.querySelectorAll('.hero .hero-box').length === 1, 'hero');
    const visible = [];
    for (const el of d.querySelectorAll('.brand,.hero-box')) {
      const pseudo = el.matches('.brand') ? '::before' : '::after';
      const s = w.getComputedStyle(el, pseudo);
      if (!el.checkVisibility({opacityProperty:true,visibilityProperty:true}) ||
          s.display === 'none' || s.visibility !== 'visible' || +s.opacity === 0 ||
          ['none','normal'].includes(s.content)) continue;
      check(parseFloat(s.width)>0 && parseFloat(s.height)>0, 'tamanho do mascote');
      check(s.backgroundImage.includes('/' + target) &&
            el.matches(compact ? '.brand' : '.hero-box'), 'asset ou posição');
      if (!compact) check(s.backgroundSize.split(',')[0].trim() === 'contain', 'recorte');
      visible.push(el);
    }
    check(visible.length === 1, 'mascotes visíveis: ' + visible.length);
    check(![...d.images].some(i => /tamandua(?:-busca)?\.webp/i.test(i.src)),
          'mascote extra em imagem');
  }
  conferir();
  if (!compact) {
    const q=d.getElementById('q'), r=d.getElementById('r');
    const alterou = new Promise(resolve => {
      const obs = new MutationObserver(() => {
        if (r.querySelector('a')) { obs.disconnect(); resolve(); }
      });
      obs.observe(r, {childList:true, subtree:true});
    });
    q.value='escova chuveiro';
    q.dispatchEvent(new w.Event('input', {bubbles:true}));
    await alterou;
    check(r.querySelector('a[href*="55568492536"]'), 'guia ausente');
    conferir();
  }
}
Promise.all(['index.html','baixou-hoje.html','buscar/index.html'].flatMap(
  path => [390,1440].map(width => testar(path,width))
)).then(() => document.body.dataset.resultado = 'ok')
  .catch(e => {document.body.dataset.erro = String(e)});
</script></body>"""


class Local(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        nome = urlsplit(self.path).path.lstrip("/")
        if nome == "prova":
            dados = PROVA.encode()
            tipo = "text/html"
        elif nome in trava.PAGINAS:
            html = (RAIZ / nome).read_text(encoding="utf-8")
            html = re.sub(r'<link[^>]*https://fonts[^>]*>', '', html)
            dados = html.replace("https://acheibaratohoje.com.br", "").encode()
            tipo = "text/html"
        elif nome in (*trava.ASSETS, "estilo.css", "busca.json"):
            dados = (RAIZ / nome).read_bytes()
            tipo = {"estilo.css": "text/css", "busca.json": "application/json"}.get(nome, "image/webp")
        else:
            return self.send_error(404)
        self.send_response(200)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(dados)))
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; img-src 'self' data:; "
                         "script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'")
        self.end_headers()
        self.wfile.write(dados)


class Navegador(unittest.TestCase):
    def test_visibilidade(self):
        chrome = shutil.which("google-chrome") or shutil.which("chromium")
        self.assertTrue(chrome, "Chrome ou Chromium é obrigatório para validar o layout")
        with ThreadingHTTPServer(("127.0.0.1", 0), Local) as srv, tempfile.TemporaryDirectory() as perfil:
            thread = threading.Thread(target=srv.serve_forever, daemon=True)
            thread.start()
            try:
                proc = subprocess.run([
                    chrome, "--headless", "--disable-background-networking", "--no-first-run",
                    "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1",
                    "--user-data-dir=" + perfil, "--virtual-time-budget=12000", "--dump-dom",
                    f"http://127.0.0.1:{srv.server_port}/prova",
                ], capture_output=True, text=True, timeout=60)
            finally:
                srv.shutdown()
                thread.join()
            self.assertEqual(proc.returncode, 0, proc.stderr[-1000:])
            self.assertIn('data-resultado="ok"', proc.stdout, proc.stdout[:500])


if __name__ == "__main__":
    unittest.main(verbosity=2)
