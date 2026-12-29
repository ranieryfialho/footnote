#!/usr/bin/env python3
"""Instala skills do catálogo revisado, sempre no commit travado."""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
from pathlib import Path

CATALOGO = Path(__file__).resolve().parent.parent / "catalogo.json"
REGRAS = CATALOGO.parent / "regras" / "trabalho.md"
AUDITORIA = "https://www.skills.sh/tele/audit"
AUDITORES = ("ath", "socket", "snyk")
RISCO_OK = {"safe", "low"}

# Os demais harnesses leem .agents/skills. "outro" vale para qualquer um fora da lista.
HARNESSES = ("claude", "codex", "cursor", "opencode", "antigravity", "gemini", "outro")
MARCA = "<!-- footnote -->"
AVISO = "Antes de pesquisar, escrever, citar ou analisar dados para o trabalho, leia e siga"


class Erro(Exception):
    pass


def caminho_interno(texto):
    return bool(texto) and not Path(texto).is_absolute() and ".." not in Path(texto).parts


def descobrir_harness(informado):
    if informado:
        return informado
    if ".claude" in Path(__file__).absolute().parts:
        return "claude"
    raise Erro(f"informe --harness antes do comando ({', '.join(HARNESSES)})")


def carregar(harness):
    """Lê o catálogo e confere cada campo antes de usar."""
    skills = json.loads(CATALOGO.read_text(encoding="utf-8"))["skills"]
    for nome, s in skills.items():
        s["pasta"] = ".claude" if harness == "claude" else ".agents"
        if not re.fullmatch(r"[a-z0-9-]+", nome):
            raise Erro(f"nome inválido no catálogo: {nome}")
        if not re.fullmatch(r"[0-9a-f]{40}", s["commit"]):
            raise Erro(f"{nome}: o commit precisa ser um SHA completo")
        if not re.fullmatch(r"[\w.-]+/[\w.-]+", s["repo"]):
            raise Erro(f"{nome}: repositório inválido")
        for campo in ("ignorar", "extras"):
            for item in s.get(campo, []):
                if not caminho_interno(item):
                    raise Erro(f"{nome}: caminho inválido em {campo}: {item!r}")
        if not caminho_interno(s["caminho"]):
            raise Erro(f"{nome}: caminho inválido")
    return skills


def escolher(skills, nomes):
    fora = [n for n in nomes if n not in skills]
    if fora:
        raise Erro(f"fora do catálogo: {', '.join(fora)}")
    return list(dict.fromkeys(nomes))


def auditar(nome, skill):
    """Devolve a lista de problemas; vazia quando todos os auditores aprovam."""
    query = urllib.parse.urlencode({"source": skill["repo"], "skills": nome})
    req = urllib.request.Request(f"{AUDITORIA}?{query}", headers={"User-Agent": "footnote"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            dados = json.load(r)[nome]
        riscos = {a: dados.get(a, {}).get("risk", "sem resultado") for a in AUDITORES}
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
        return [f"auditoria indisponível ({type(e).__name__})"]
    return [f"{a}: {risco}" for a, risco in riscos.items() if risco not in RISCO_OK]


def git(pasta, *args):
    r = subprocess.run(
        ["git", "-c", f"core.hooksPath={os.devnull}", "-C", str(pasta), *args],
        capture_output=True, text=True,
    )
    if r.returncode:
        raise Erro(f"git {args[0]} falhou: {r.stderr.strip()}")
    return r.stdout.strip()


def baixar(repo, commit, pasta):
    pasta.mkdir()
    git(pasta, "init", "-q")
    git(pasta, "fetch", "-q", "--depth", "1", f"https://github.com/{repo}.git", commit)
    git(pasta, "checkout", "-q", commit)
    if git(pasta, "rev-parse", "HEAD") != commit:
        raise Erro(f"{repo}: o commit baixado não é o revisado")


def remover_ignorados(nome, origem, padroes):
    """Tira da cópia baixada o que não foi revisado ou não é usado."""
    for padrao in padroes:
        achados = list(origem.glob(padrao))
        if not achados:
            raise Erro(f"{nome}: nada corresponde a '{padrao}', que deveria ser ignorado")
        for p in achados:
            shutil.rmtree(p) if p.is_dir() else p.unlink()


def copiar_extras(nome, repo, origem, extras):
    """Junta à skill os arquivos que ela usa e que ficam em outra parte do repositório."""
    for extra in extras:
        fonte, alvo = repo / extra, origem / extra
        if not fonte.exists():
            raise Erro(f"{nome}: extra não encontrado: {extra}")
        if any(p.is_symlink() for p in [fonte, *fonte.parents, *fonte.rglob("*")] if p.is_relative_to(repo)):
            raise Erro(f"{nome}: extra contém links simbólicos: {extra}")
        if alvo.exists():
            raise Erro(f"{nome}: extra já existe na skill: {extra}")
        alvo.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(fonte, alvo) if fonte.is_dir() else shutil.copyfile(fonte, alvo)


def ler_json(caminho):
    if not caminho.exists():
        return {}
    try:
        dados = json.loads(caminho.read_text(encoding="utf-8"))
    except ValueError as e:
        raise Erro(f"{caminho} não é um JSON válido: {e}")
    if not isinstance(dados, dict):
        raise Erro(f"{caminho} não contém um objeto JSON")
    return dados


def gravar_json(caminho, dados):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(json.dumps(dados, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def destino(skill, nome):
    return Path.cwd() / skill["pasta"] / "skills" / nome


def instalar_regras(harness):
    """No Claude Code, as regras carregam sozinhas. Nos demais, o arquivo de instruções aponta para elas."""
    claude = harness == "claude"
    arq = Path(".claude/rules" if claude else ".agents") / "footnote-trabalho.md"
    if arq.exists():
        print(f"[MANTIDO] {arq} já existia")
    else:
        arq.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(REGRAS, arq)
        print(f"[OK] regras em {arq}")
    if claude:
        return
    instrucoes = Path("GEMINI.md" if harness == "gemini" else "AGENTS.md")
    atual = instrucoes.read_text(encoding="utf-8") if instrucoes.exists() else ""
    if MARCA in atual:
        return
    espaco = "" if not atual else "\n" if atual.endswith("\n") else "\n\n"
    with instrucoes.open("a", encoding="utf-8") as f:
        f.write(f"{espaco}{MARCA}\n{AVISO} `{arq.as_posix()}`.\n")
    print(f"[OK] aviso acrescentado ao fim de {instrucoes}")


def cmd_listar(skills, args):
    for nome, s in skills.items():
        s["instalada"] = destino(s, nome).exists()
    print(json.dumps(skills, indent=2, ensure_ascii=False))
    return 0


def cmd_auditar(skills, args):
    alerta = False
    for nome in escolher(skills, args.skills):
        problemas = auditar(nome, skills[nome])
        alerta = alerta or bool(problemas)
        print(f"{'[ALERTA]' if problemas else '[OK]'} {nome}: {'; '.join(problemas) or 'sem alertas'}")
        print(f"    revisão {skills[nome]['revisao']}. {skills[nome]['nota']}")
    return 1 if alerta else 0


def cmd_instalar(skills, args):
    nomes = escolher(skills, args.skills)
    aceitas = set(escolher(skills, args.aceitar_risco))
    existentes = [n for n in nomes if destino(skills[n], n).exists()]
    if existentes:
        raise Erro(f"já existe no projeto: {', '.join(existentes)}. Nada foi alterado.")

    alertas = {n: auditar(n, skills[n]) for n in nomes}
    bloqueadas = [n for n in nomes if alertas[n] and n not in aceitas]
    if bloqueadas:
        for n in bloqueadas:
            print(f"[BLOQUEADA] {n}: {'; '.join(alertas[n])}", file=sys.stderr)
        raise Erro("há alertas não aceitos pelo usuário. Nada foi instalado.")

    lock_arq = Path.cwd() / (".claude" if args.harness == "claude" else ".agents") / "footnote-lock.json"
    lock = ler_json(lock_arq)

    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        repos = {}
        for nome in nomes:
            s = skills[nome]
            chave = (s["repo"], s["commit"])
            if chave not in repos:
                repos[chave] = Path(tmp) / str(len(repos))
                baixar(*chave, repos[chave])
            origem = repos[chave] / s["caminho"]
            if not (origem / "SKILL.md").is_file():
                raise Erro(f"{nome}: SKILL.md não encontrado")
            if any(p.is_symlink() for p in [origem, *origem.rglob("*")]):
                raise Erro(f"{nome}: contém links simbólicos")
            remover_ignorados(nome, origem, s.get("ignorar", []))
            copiar_extras(nome, repos[chave], origem, s.get("extras", []))

        # Só altera o projeto depois que tudo foi baixado e conferido.
        for nome in nomes:
            s = skills[nome]
            shutil.copytree(repos[(s["repo"], s["commit"])] / s["caminho"], destino(s, nome))
            lock[nome] = {
                "repo": s["repo"], "commit": s["commit"], "caminho": s["caminho"],
                "ignorados": s.get("ignorar", []), "extras": s.get("extras", []),
                "alertas_aceitos": alertas[nome],
            }
            gravar_json(lock_arq, lock)
            print(f"[OK] {nome} @ {s['commit'][:12]}")

    instalar_regras(args.harness)
    print("Reinicie a sessão para carregar as skills.")
    return 0


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--harness", choices=HARNESSES, help="padrão: claude, se instalada em .claude")
    sub = p.add_subparsers(required=True)
    sub.add_parser("listar").set_defaults(f=cmd_listar)
    a = sub.add_parser("auditar")
    a.add_argument("skills", nargs="+")
    a.set_defaults(f=cmd_auditar)
    i = sub.add_parser("instalar")
    i.add_argument("skills", nargs="+")
    i.add_argument("--aceitar-risco", action="append", default=[], metavar="SKILL")
    i.set_defaults(f=cmd_instalar)
    args = p.parse_args()
    try:
        args.harness = descobrir_harness(args.harness)
        return args.f(carregar(args.harness), args)
    except Erro as e:
        print(f"Erro: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
