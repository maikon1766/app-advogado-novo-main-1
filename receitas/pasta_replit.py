# arquivo: pasta_replit.py
# 🗂 Raio-X da pasta da Replit (o que presta e o que é lixo) — Escolha a pasta ou o .zip gigante que você baixou da Replit: mostra quanto é lixo (node_modules, .pythonlibs, .cache…), acha APKs e scripts Python que fazem APK, as skills e a memória da IA (replit.md), e junta numa linha do tempo TODOS os textos que você colou para a Replit. Guarda só o essencial num .zip pequeno. Não apaga nada.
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

import zipfile, re, datetime, html as H
LIXO = re.compile(r"(^|/)(node_modules|\.pythonlibs|\.cache|\.upm|__pycache__|\.npm|\.venv|venv|site-packages|\.git|dist|build|\.next|\.gradle|\.expo|coverage)(/|$)")
z = escolher("Escolha o .zip baixado da Replit (Cancelar = escolher a pasta)", [("ZIP", "*.zip")])
pasta = None if z else escolher("Escolha a PASTA baixada da Replit", pasta=True)
if not z and not pasta:
    import glob
    zs = sorted(glob.glob(os.path.join(DOWN, "*.zip")), key=os.path.getmtime)
    if not zs: print("Não achei .zip em", DOWN); print("PRONTO"); sys.exit()
    z = zs[-1]; print("Usei o .zip mais novo:", z)
itens = []  # (caminho, tamanho)
if z:
    zz = zipfile.ZipFile(z); nome = os.path.splitext(os.path.basename(z))[0]
    for i in zz.infolist():
        if not i.is_dir(): itens.append((i.filename, i.file_size))
    ler = lambda c: zz.read(c)
else:
    nome = os.path.basename(pasta.rstrip("/\\"))
    for r, ds, fs in os.walk(pasta):
        rel = os.path.relpath(r, pasta).replace("\\", "/")
        if LIXO.search(rel + "/"):  # não entra nas pastas de lixo, só soma o tamanho
            tot = 0
            for r2, _, f2 in os.walk(r):
                for f in f2:
                    try: tot += os.path.getsize(os.path.join(r2, f))
                    except OSError: pass
            itens.append((rel + "/(pasta inteira)", tot)); ds[:] = []; continue
        for f in fs:
            c = os.path.join(r, f)
            try: itens.append((os.path.relpath(c, pasta).replace("\\", "/"), os.path.getsize(c)))
            except OSError: pass
    ler = lambda c: open(os.path.join(pasta, c), "rb").read()
print("Arquivos:", len(itens), "| tamanho total: %.1f MB" % (sum(t for _, t in itens) / 1e6))
CAT = [
    ("🗑 Lixo (pode apagar — o app baixa de novo)", lambda c: LIXO.search(c)),
    ("📦 APK / EXE achados", lambda c: c.lower().endswith((".apk", ".aab", ".exe", ".msi"))),
    ("💬 Seus pedidos para a Replit (textos colados)", lambda c: "attached_assets/" in c and c.lower().endswith((".txt", ".md"))),
    ("🖼 Imagens e arquivos que você mandou", lambda c: "attached_assets/" in c),
    ("🧠 Skills (instruções da IA)", lambda c: "/skills/" in "/" + c.lower() or "skill" in c.lower().split("/")[-1]),
    ("🤖 Estado do agente da Replit", lambda c: c.startswith((".local/", ".agents/", ".replit-agent")) or "/.local/state/" in c),
    ("📘 Manuais / memória da IA (.md)", lambda c: c.lower().endswith(".md") or c.split("/")[-1].lower() in ("replit.md", "claude.md", "gemini.md", "agents.md")),
    ("🐍 Scripts Python", lambda c: c.lower().endswith(".py")),
    ("🗣 Voz / TTS", lambda c: re.search(r"tts|voz|voice|speech", c, re.I)),
    ("⚙️ Configuração do projeto", lambda c: c.split("/")[-1] in (".replit", "replit.nix", "package.json", "pyproject.toml", "requirements.txt", "vite.config.ts", "tsconfig.json", "capacitor.config.json", "buildozer.spec")),
    ("💻 Código do app", lambda c: re.search(r"\.(tsx?|jsx?|mjs|cjs|html?|css|json|kt|java|xml|gradle)$", c, re.I)),
    ("❔ Outros", lambda c: True)]
grupos = {n: [] for n, _ in CAT}
for c, t in itens:
    for n, f in CAT:
        if f(c): grupos[n].append((c, t)); break
# scripts que fazem APK
fazApk = []
for c, t in grupos["🐍 Scripts Python"]:
    try:
        s = ler(c).decode("utf-8", "replace")
        if re.search(r"apksigner|zipalign|aapt|keystore|buildozer|AndroidManifest|\.apk\b|jarsigner|p4a|python-for-android", s, re.I): fazApk.append(c)
    except Exception: pass
# linha do tempo dos pedidos (o nome tem a hora: Pasted-...-1733750000000_...)
pedidos = []
for c, t in grupos["💬 Seus pedidos para a Replit (textos colados)"]:
    m = re.search(r"(1[6-9]\d{11})", c)
    quando = datetime.datetime.fromtimestamp(int(m.group(1)) / 1000) if m else None
    try: txt = ler(c).decode("utf-8", "replace")
    except Exception: txt = ""
    pedidos.append((quando, c, txt))
pedidos.sort(key=lambda x: (x[0] or datetime.datetime(1970, 1, 1), x[1]))
# ---------- salvar ----------
saida = os.path.join(DOWN, nome + "-raio-x-replit"); os.makedirs(saida, exist_ok=True)
mb = lambda l: sum(t for _, t in l) / 1e6
with open(os.path.join(saida, "PEDIDOS-REPLIT.md"), "w", encoding="utf-8") as f:
    f.write("# O que você pediu para a Replit (em ordem)\n\n")
    for q, c, txt in pedidos: f.write("## %s — %s\n\n%s\n\n" % (q.strftime("%d/%m/%Y %H:%M") if q else "sem data", c.split("/")[-1], txt.strip()[:20000]))
LEVAR = ["📦 APK / EXE achados", "💬 Seus pedidos para a Replit (textos colados)", "🧠 Skills (instruções da IA)", "🤖 Estado do agente da Replit",
         "📘 Manuais / memória da IA (.md)", "🐍 Scripts Python", "🗣 Voz / TTS", "⚙️ Configuração do projeto", "💻 Código do app", "🖼 Imagens e arquivos que você mandou"]
ess = os.path.join(saida, nome + "-essencial.zip"); n = 0; pulados = 0
with zipfile.ZipFile(ess, "w", zipfile.ZIP_DEFLATED) as out:
    for g in LEVAR:
        for c, t in grupos[g]:
            if c.endswith("(pasta inteira)"): continue
            if t > 25e6 and not c.lower().endswith((".apk", ".exe")): pulados += 1; continue
            try: out.writestr(c, ler(c)); n += 1
            except Exception: pulados += 1
linhas = []
for g, _ in CAT:
    l = grupos[g]
    if not l: continue
    linhas.append("<h2>%s <small>%d arquivo(s) · %.1f MB</small></h2>" % (H.escape(g), len(l), mb(l)))
    mostrar = sorted(l, key=lambda x: -x[1])[:60] if g.startswith("🗑") else l[:200]
    linhas.append("<ul>" + "".join("<li>%s <small>%.0f KB</small>%s</li>" % (H.escape(c), t / 1024, " <b>🔧 faz APK</b>" if c in fazApk else "") for c, t in mostrar) + ("<li>…</li>" if len(l) > len(mostrar) else "") + "</ul>")
pag = ('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Raio-X da pasta</title>'
       '<style>html,body{overscroll-behavior:none}body{font:15px/1.5 system-ui;max-width:860px;margin:0 auto;padding:12px 16px 40px;overflow-wrap:anywhere}h2{font-size:16px;margin-top:20px}small{opacity:.65;font-weight:normal}li{font-size:13px}</style>'
       '<h1 style="font-size:19px">🗂 Raio-X da pasta: %s</h1><p>%.1f MB no total · <b>%.1f MB é lixo</b> (pacotes que o app baixa de novo).</p>'
       '<p>📦 <b>%s</b> tem só o que importa (%d arquivos). 💬 <b>PEDIDOS-REPLIT.md</b> tem os %d textos que você colou para a Replit, em ordem de data.</p>%s') % (
       H.escape(nome), sum(t for _, t in itens) / 1e6, mb(grupos[CAT[0][0]]), H.escape(os.path.basename(ess)), n, len(pedidos), "".join(linhas))
open(os.path.join(saida, "RAIO-X-PASTA.html"), "w", encoding="utf-8").write(pag)
print("\nO que tem na pasta:")
for g, _ in CAT:
    if grupos[g]: print("  %-48s %5d arq. %8.1f MB" % (g, len(grupos[g]), mb(grupos[g])))
if fazApk: print("\n🔧 Scripts que fazem APK:", *fazApk, sep="\n   ")
if grupos["📦 APK / EXE achados"]: print("\n📦 APK/EXE dentro da pasta:", *("%s (%.0f KB)" % (c, t / 1024) for c, t in grupos["📦 APK / EXE achados"]), sep="\n   ")
print("\nGuardei só o essencial em:", ess, "(%d arquivos%s)" % (n, ", %d grandes demais ficaram de fora" % pulados if pulados else ""))
print("Nada foi apagado. A pasta original está intacta.")
abrir_pasta(saida)
print("PRONTO")
