# arquivo: trocar_gemini.py
# 🔁 Trocar o Gemini antigo — Faz uma CÓPIA do projeto trocando modelos velhos (gemini-pro, 1.5, 2.0…) pelo novo. Avisa se usa o SDK antigo. O original fica intacto.
# Feito para o AI Studio / Mini SK (▶ Rodar). Funciona sem IA.
import os, sys, shutil, subprocess, time
WIN = os.name == "nt"
try: sys.stdout.reconfigure(errors="replace"); sys.stderr.reconfigure(errors="replace")
except Exception: pass
CASA = os.path.expanduser("~")
DOWN = os.environ.get("SK_DOWN") or next((p for p in [os.path.join(CASA, "Downloads"), os.path.join(CASA, "storage", "downloads"), "/sdcard/Download"] if os.path.isdir(p)), CASA)
def escolher(titulo, tipos=None, varios=False, pasta=False):
    """Abre a janelinha do Windows para escolher. No AI Studio do celular, usa os arquivos que você escolheu antes de rodar."""
    e = os.environ.get("SK_ESCOLHIDOS")
    if e:
        import json as _j
        l = _j.loads(e)
        if pasta: return os.path.dirname(l[0]) if l else None
        if tipos and l:
            pats = [p.lower() for t in tipos for p in t[1].split()]
            l2 = [x for x in l if "*.*" in pats or (os.path.splitext(x)[1] and ("*" + os.path.splitext(x)[1].lower()) in pats)]
            if l2: l = l2
            else: return [] if varios else None
        return l if varios else (l[0] if l else None)
    try:
        import tkinter as tk
        from tkinter import filedialog
        r = tk.Tk(); r.withdraw(); r.attributes("-topmost", True)
        if pasta: v = filedialog.askdirectory(title=titulo, initialdir=DOWN)
        elif varios: v = list(filedialog.askopenfilenames(title=titulo, initialdir=DOWN, filetypes=tipos or [("Todos", "*.*")]))
        else: v = filedialog.askopenfilename(title=titulo, initialdir=DOWN, filetypes=tipos or [("Todos", "*.*")])
        r.destroy()
        return v or None
    except Exception:
        return None
def abrir_pasta(p):
    try:
        if WIN: os.startfile(p)
        elif shutil.which("termux-open"): subprocess.run(["termux-open", p])
    except Exception: pass
def garantir(pacote, modulo=None):
    try:
        return __import__(modulo or pacote)
    except ImportError:
        print("Instalando", pacote, "(só desta vez)...")
        subprocess.run([sys.executable, "-m", "pip", "install", "--user", "--quiet", pacote])
        return __import__(modulo or pacote)

import re, zipfile, glob
TEXTO = (".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".py", ".md", ".json", ".html", ".htm", ".txt", ".vue")
PULAR = re.compile(r"(^|/)(node_modules|dist|build|\.git|\.cache|\.next|coverage|attached_assets)(/|$)")
def pegar_projeto(titulo):
    """Escolhe o .zip (ou a pasta) do projeto. Devolve (nome, {caminho: texto}, pasta_ou_None)."""
    z = escolher(titulo + " — escolha o .zip (Cancelar = escolher pasta)", [("ZIP", "*.zip")])
    pasta = None
    if not z:
        pasta = escolher("Ou escolha a PASTA do projeto", pasta=True)
    if not z and not pasta:
        zs = sorted(glob.glob(os.path.join(DOWN, "*.zip")), key=os.path.getmtime)
        if not zs: print("Não achei .zip em", DOWN); print("PRONTO"); sys.exit()
        z = zs[-1]; print("Usei o .zip mais novo:", z)
    arqs = {}
    if z:
        nome = os.path.splitext(os.path.basename(z))[0]
        with zipfile.ZipFile(z) as zz:
            ns = [n for n in zz.namelist() if not n.endswith("/")]
            raiz = ns[0].split("/")[0] + "/" if ns and all("/" in n and n.split("/")[0] == ns[0].split("/")[0] for n in ns) else ""
            for n in ns:
                c = n[len(raiz):]
                if c and c.lower().endswith(TEXTO) and not PULAR.search(c):
                    try: arqs[c] = zz.read(n).decode("utf-8", "replace")
                    except Exception: pass
    else:
        nome = os.path.basename(pasta.rstrip("/\\"))
        for r, ds, fs in os.walk(pasta):
            for f in fs:
                c = os.path.relpath(os.path.join(r, f), pasta).replace("\\", "/")
                if c.lower().endswith(TEXTO) and not PULAR.search(c):
                    try: arqs[c] = open(os.path.join(r, f), encoding="utf-8", errors="replace").read()
                    except Exception: pass
    print("Projeto:", nome, "-", len(arqs), "arquivo(s) de código/texto")
    return nome, arqs, (z or pasta)
def linha_de(texto, pos): return texto.count("\n", 0, pos) + 1

NOVO = "gemini-3.8-flash"   # <- troque aqui se quiser outro modelo
VELHOS = r"gemini-(?:pro-vision|pro|ultra|1\.0[\w.\-]*|1\.5[\w.\-]*|2\.0[\w.\-]*|exp[\w.\-]*)(?![\w.])"
nome, A, origem = pegar_projeto("Trocar o Gemini antigo")
saida = os.path.join(DOWN, nome + "-gemini-novo")
if os.path.exists(saida): shutil.rmtree(saida)
# copia o projeto inteiro (o original fica intacto)
if os.path.isdir(origem): shutil.copytree(origem, saida, ignore=shutil.ignore_patterns("node_modules", ".git"))
else:
    with zipfile.ZipFile(origem) as zz:
        ns = [n for n in zz.namelist() if not n.endswith("/")]
        raiz = ns[0].split("/")[0] + "/" if ns and all("/" in n and n.split("/")[0] == ns[0].split("/")[0] for n in ns) else ""
        for n in ns:
            c = n[len(raiz):]
            if not c or "node_modules/" in c: continue
            d = os.path.join(saida, c); os.makedirs(os.path.dirname(d), exist_ok=True)
            open(d, "wb").write(zz.read(n))
trocas, avisos = [], []
for c, t in A.items():
    if not c.lower().endswith((".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".py", ".json", ".html")) or c.endswith("package-lock.json"): continue
    novo, n = re.subn(VELHOS, NOVO, t)
    if n:
        open(os.path.join(saida, c), "w", encoding="utf-8").write(novo)
        trocas.append("%s: %d troca(s)" % (c, n))
    if "@google/generative-ai" in t: avisos.append(c + ": usa o SDK ANTIGO do Gemini (@google/generative-ai) — o novo é @google/genai (peça para a IA trocar)")
rel = ["Troquei modelos antigos do Gemini por: " + NOVO, ""] + (trocas or ["Nenhum modelo antigo achado."]) + [""] + avisos
open(os.path.join(saida, "TROCAS-GEMINI.txt"), "w", encoding="utf-8").write("\n".join(rel))
print("\n".join(rel))
print("\nCópia com as trocas em:", saida, "(o seu original não foi mexido)")
abrir_pasta(saida)
print("PRONTO")
