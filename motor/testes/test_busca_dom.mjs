// Teste de DOM pós-JavaScript da página de busca (AB-03).
// Executa o <script> real de buscar/index.html num DOM mínimo,
// alimenta com o busca.json versionado, faz a busca que antes
// exibia o Tamanduá como imagem de produto (item 55568492536) e
// garante: nenhum <img> criado pelo JS usa asset do mascote, e os
// cartões normais continuam renderizando a imagem da Shopee.
// Uso: node motor/testes/test_busca_dom.mjs  (sai 1 se falhar)
import { readFileSync } from "node:fs";
import path from "node:path";
import vm from "node:vm";
import { fileURLToPath } from "node:url";

const RAIZ = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "..");
const html = readFileSync(path.join(RAIZ, "buscar", "index.html"), "utf-8");
const busca = JSON.parse(readFileSync(path.join(RAIZ, "busca.json"), "utf-8"));
const script = html.match(/<script>([\s\S]*?)<\/script>/)[1];

class El {
  constructor(tag) {
    this.tagName = tag.toUpperCase();
    this.children = [];
    this.className = "";
    this.textContent = "";
    this.hidden = false;
    this.dataset = {};
    this.listeners = {};
    this.value = "";
    this.form = null;
  }
  append(...nodes) { this.children.push(...nodes); }
  appendChild(node) { this.children.push(node); return node; }
  replaceChildren(...nodes) { this.children = [...nodes]; }
  addEventListener(tipo, fn) { this.listeners[tipo] = fn; }
  blur() {}
  *walk() {
    yield this;
    for (const filho of this.children) {
      if (filho instanceof El) yield* filho.walk();
    }
  }
}

const elementos = { q: new El("input"), r: new El("ul"), more: new El("button"), info: new El("p") };
elementos.q.form = new El("form");
const documentStub = {
  getElementById: (id) => elementos[id],
  createElement: (tag) => new El(tag),
  querySelectorAll: () => [],
};
const sandbox = {
  document: documentStub,
  location: { search: "", origin: "https://acheibaratohoje.com.br", href: "https://acheibaratohoje.com.br/buscar/" },
  sessionStorage: { setItem() {}, getItem: () => null },
  history: { replaceState() {} },
  fetch: async () => ({ ok: true, json: async () => busca }),
  URL, URLSearchParams, console, setTimeout, clearTimeout, AbortController,
};
sandbox.window = sandbox;
vm.createContext(sandbox);
vm.runInContext(script, sandbox);

const esperar = () => new Promise((res) => setTimeout(res, 30));

let falhas = 0;
function checar(condicao, mensagem) {
  console.log(`${condicao ? "ok" : "FALHOU"} - ${mensagem}`);
  if (!condicao) falhas++;
}

elementos.q.value = "escova chuveiro";
await elementos.q.listeners.input();
await esperar();
const resultados = [...elementos.r.walk()];
const imagens = resultados.filter((el) => el.tagName === "IMG");
checar(resultados.length > 1, "a busca por 'escova chuveiro' retornou cartões");
checar(
  imagens.every((img) => !String(img.src || "").includes("tamandua")),
  "nenhum <img> criado pelo JS usa asset do mascote (DOM pós-JS)"
);
const alvo = resultados.find((el) => el.tagName === "A" && String(el.href).includes("55568492536"));
checar(Boolean(alvo), "o item 55568492536 continua aparecendo na busca, sem imagem do mascote");

elementos.q.value = "sandalia";
await elementos.q.listeners.input();
await esperar();
const imagens2 = [...elementos.r.walk()].filter((el) => el.tagName === "IMG");
checar(
  imagens2.some((img) => String(img.src || "").includes("cf.shopee.com.br")),
  "cartões normais continuam renderizando a imagem da Shopee"
);
checar(
  imagens2.every((img) => !String(img.src || "").includes("tamandua")),
  "busca comum também não cria <img> do mascote"
);

if (falhas) {
  console.error(`test_busca_dom: ${falhas} falha(s)`);
  process.exit(1);
}
console.log("test_busca_dom: tudo certo");
