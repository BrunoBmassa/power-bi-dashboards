"""Gera dados.json e monta index.html a partir de modelo.html."""
import subprocess, sys, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
subprocess.run([sys.executable, "gerar_dados.py"], check=True)
html = open("modelo.html", encoding="utf-8").read().replace("__DADOS__", open("dados.json", encoding="utf-8").read())
open("index.html", "w", encoding="utf-8").write(html)
os.remove("dados.json")
print("index.html gerado")
