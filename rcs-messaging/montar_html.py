"""Gera dados.json e monta index.html a partir de modelo.html."""
import os, subprocess, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
subprocess.run([sys.executable, "gerar_dados.py"], check=True)
import base64
fontes = "".join(
    f"@font-face{{font-family:Barlow;font-weight:{p};src:url(data:font/woff2;base64,"
    f"{base64.b64encode(open(f'fontes/barlow-latin-{p}-normal.woff2','rb').read()).decode()}) format('woff2')}}\n"
    for p in (400, 500, 700))
html = (open("modelo.html", encoding="utf-8").read()
        .replace("__FONTES__", fontes)
        .replace("__DADOS__", open("dados.json", encoding="utf-8").read()))
open("index.html", "w", encoding="utf-8").write(html)
os.remove("dados.json")
print("index.html gerado")
