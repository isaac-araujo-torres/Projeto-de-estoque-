# ============================================================
#  SISTEMA DE GESTÃO DE ESTOQUE — versão interativa
#  ADS — Algoritmos e Programação
# ============================================================

import json
import os

# ── Arquivo de persistência ──────────────────────────────────
ARQUIVO = "estoque_dados.json"


# ── Carrega dados salvos (ou inicia vazio) ───────────────────
def carregar_dados():
    if os.path.exists(ARQUIVO):
        with open(ARQUIVO, "r", encoding="utf-8") as f:
            dados = json.load(f)
            # json salva chaves como string; converte de volta para int
            dados["produtos"] = {int(k): v for k, v in dados["produtos"].items()}
            return dados
    return {"produtos": {}, "historico": [], "proximo_id": 1}


def salvar_dados():
    with open(ARQUIVO, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)


dados = carregar_dados()


# ── Helpers de input ─────────────────────────────────────────
def input_texto(mensagem):
    while True:
        valor = input(mensagem).strip()
        if valor:
            return valor
        print("  ✗ Campo obrigatório. Tente novamente.")


def input_float(mensagem):
    while True:
        try:
            valor = float(input(mensagem).replace(",", "."))
            if valor < 0:
                print("  ✗ Não pode ser negativo.")
                continue
            return valor
        except ValueError:
            print("  ✗ Digite um número válido.")


def input_int(mensagem, minimo=0):
    while True:
        try:
            valor = int(input(mensagem))
            if valor < minimo:
                print(f"  ✗ O valor mínimo é {minimo}.")
                continue
            return valor
        except ValueError:
            print("  ✗ Digite um número inteiro válido.")


def pausar():
    input("\n  Pressione Enter para continuar...")


def limpar():
    os.system("cls" if os.name == "nt" else "clear")


def cabecalho(titulo):
    limpar()
    print("=" * 45)
    print(f"  {titulo}")
    print("=" * 45)


# ── 1. Cadastrar produto ─────────────────────────────────────
def cadastrar_produto(nome, categoria, preco, quantidade):
    """Registra novo produto no sistema"""
    produto = {
        "nome": nome,
        "categoria": categoria,
        "preco": preco,
        "quantidade": quantidade
    }
    pid = dados["proximo_id"]
    dados["produtos"][pid] = produto
    dados["proximo_id"] += 1
    salvar_dados()
    return pid


def tela_cadastrar():
    cabecalho("CADASTRAR PRODUTO")
    nome = input_texto("  Nome do produto : ")
    categoria = input_texto("  Categoria       : ")
    preco = input_float("  Preço (R$)      : ")
    quantidade = input_int("  Quantidade inicial: ", minimo=0)

    pid = cadastrar_produto(nome, categoria, preco, quantidade)
    print(f"\n  ✓ '{nome}' cadastrado com ID {pid}.")
    pausar()


# ── 2. Registrar entrada ─────────────────────────────────────
def registrar_entrada(produto_id, quantidade):
    """Adiciona itens ao estoque"""
    if produto_id not in dados["produtos"]:
        return False, "Produto não encontrado."
    if quantidade <= 0:
        return False, "Quantidade deve ser maior que zero."

    dados["produtos"][produto_id]["quantidade"] += quantidade
    dados["historico"].append({"tipo": "entrada", "produto_id": produto_id, "quantidade": quantidade})
    salvar_dados()
    return True, dados["produtos"][produto_id]["quantidade"]


def tela_entrada():
    cabecalho("REGISTRAR ENTRADA")
    if not dados["produtos"]:
        print("  Nenhum produto cadastrado ainda.")
        pausar();
        return

    listar_resumo()
    pid = input_int("\n  ID do produto: ", minimo=1)
    if pid not in dados["produtos"]:
        print("  ✗ ID não encontrado.")
        pausar();
        return

    qtd = input_int("  Quantidade que entrou: ", minimo=1)
    ok, resultado = registrar_entrada(pid, qtd)
    if ok:
        nome = dados["produtos"][pid]["nome"]
        print(f"\n  ✓ Entrada registrada. Saldo de '{nome}': {resultado} un.")
    else:
        print(f"\n  ✗ {resultado}")
    pausar()


# ── 3. Registrar saída ───────────────────────────────────────
def registrar_saida(produto_id, quantidade):
    """Remove itens do estoque"""
    if produto_id not in dados["produtos"]:
        return False, "Produto não encontrado."
    if quantidade <= 0:
        return False, "Quantidade deve ser maior que zero."

    saldo = dados["produtos"][produto_id]["quantidade"]
    if quantidade > saldo:
        return False, f"Estoque insuficiente. Saldo atual: {saldo}."

    dados["produtos"][produto_id]["quantidade"] -= quantidade
    dados["historico"].append({"tipo": "saida", "produto_id": produto_id, "quantidade": quantidade})
    salvar_dados()
    return True, dados["produtos"][produto_id]["quantidade"]


def tela_saida():
    cabecalho("REGISTRAR SAÍDA")
    if not dados["produtos"]:
        print("  Nenhum produto cadastrado ainda.")
        pausar();
        return

    listar_resumo()
    pid = input_int("\n  ID do produto: ", minimo=1)
    if pid not in dados["produtos"]:
        print("  ✗ ID não encontrado.")
        pausar();
        return

    qtd = input_int("  Quantidade que saiu: ", minimo=1)
    ok, resultado = registrar_saida(pid, qtd)
    if ok:
        nome = dados["produtos"][pid]["nome"]
        print(f"\n  ✓ Saída registrada. Saldo de '{nome}': {resultado} un.")
    else:
        print(f"\n  ✗ {resultado}")
    pausar()


# ── 4. Consultar estoque ─────────────────────────────────────
def consultar_estoque(produto_id):
    """Verifica saldo atual do produto"""
    if produto_id not in dados["produtos"]:
        return None
    return dados["produtos"][produto_id]


def tela_consultar():
    cabecalho("CONSULTAR PRODUTO")
    if not dados["produtos"]:
        print("  Nenhum produto cadastrado ainda.")
        pausar();
        return

    listar_resumo()
    pid = input_int("\n  ID do produto: ", minimo=1)
    p = consultar_estoque(pid)
    if not p:
        print("  ✗ ID não encontrado.")
        pausar();
        return

    # busca movimentações do produto
    entradas = sum(h["quantidade"] for h in dados["historico"] if h["produto_id"] == pid and h["tipo"] == "entrada")
    saidas = sum(h["quantidade"] for h in dados["historico"] if h["produto_id"] == pid and h["tipo"] == "saida")

    print(f"\n  {'─' * 38}")
    print(f"  ID         : {pid}")
    print(f"  Nome       : {p['nome']}")
    print(f"  Categoria  : {p['categoria']}")
    print(f"  Preço      : R$ {p['preco']:.2f}")
    print(f"  Quantidade : {p['quantidade']} unidade(s)")
    print(f"  {'─' * 38}")
    print(f"  Total entradas : {entradas} un.")
    print(f"  Total saídas   : {saidas} un.")
    print(f"  {'─' * 38}\n")
    pausar()


# ── 5. Alertar estoque baixo ─────────────────────────────────
def alertar_estoque_baixo(limite):
    """Identifica produtos com estoque crítico"""
    return [(pid, p) for pid, p in dados["produtos"].items() if p["quantidade"] <= limite]


def tela_alertas():
    cabecalho("ALERTA DE ESTOQUE BAIXO")
    limite = input_int("  Alertar produtos com quantidade ≤ : ", minimo=0)
    criticos = alertar_estoque_baixo(limite)

    if not criticos:
        print(f"\n  ✓ Nenhum produto com estoque ≤ {limite}.")
    else:
        print(f"\n  ⚠  {len(criticos)} produto(s) em estado crítico:\n")
        print(f"  {'ID':<5} {'Nome':<22} {'Qtd':>5}  {'Preço':>10}")
        print(f"  {'─' * 47}")
        for pid, p in criticos:
            status = " ← ZERADO" if p['quantidade'] == 0 else ""
            print(f"  {pid:<5} {p['nome']:<22} {p['quantidade']:>5}  R$ {p['preco']:>7.2f}{status}")
        print(f"  {'─' * 47}")
    pausar()


# ── 6. Listar todos os produtos ──────────────────────────────
def listar_resumo():
    print(f"\n  {'ID':<5} {'Nome':<22} {'Categoria':<15} {'Qtd':>5}  {'Preço':>10}")
    print(f"  {'─' * 62}")
    for pid, p in dados["produtos"].items():
        print(f"  {pid:<5} {p['nome']:<22} {p['categoria']:<15} {p['quantidade']:>5}  R$ {p['preco']:>7.2f}")


def tela_listar():
    cabecalho("TODOS OS PRODUTOS")
    if not dados["produtos"]:
        print("  Nenhum produto cadastrado ainda.")
    else:
        listar_resumo()
        total_itens = sum(p["quantidade"] for p in dados["produtos"].values())
        print(f"\n  Total de produtos cadastrados : {len(dados['produtos'])}")
        print(f"  Total de itens em estoque     : {total_itens}")
    pausar()


# ── 7. Histórico de movimentações ────────────────────────────
def tela_historico():
    cabecalho("HISTÓRICO DE MOVIMENTAÇÕES")
    if not dados["historico"]:
        print("  Nenhuma movimentação registrada ainda.")
        pausar();
        return

    print(f"\n  {'#':<5} {'Tipo':<10} {'ID Prod':<8} {'Nome':<22} {'Qtd':>5}")
    print(f"  {'─' * 55}")
    for i, h in enumerate(dados["historico"], 1):
        pid = h["produto_id"]
        nome = dados["produtos"][pid]["nome"] if pid in dados["produtos"] else "removido"
        tipo = "ENTRADA" if h["tipo"] == "entrada" else "SAÍDA  "
        print(f"  {i:<5} {tipo:<10} {pid:<8} {nome:<22} {h['quantidade']:>5}")
    pausar()


# ── Menu principal ───────────────────────────────────────────
def menu():
    opcoes = {
        "1": ("Cadastrar produto", tela_cadastrar),
        "2": ("Registrar entrada", tela_entrada),
        "3": ("Registrar saída", tela_saida),
        "4": ("Consultar produto", tela_consultar),
        "5": ("Listar todos os produtos", tela_listar),
        "6": ("Alerta de estoque baixo", tela_alertas),
        "7": ("Histórico de movimentações", tela_historico),
        "0": ("Sair", None),
    }

    while True:
        limpar()
        print("=" * 45)
        print("   SISTEMA DE GESTÃO DE ESTOQUE")
        total = len(dados["produtos"])
        print(f"   {total} produto(s) cadastrado(s)")
        print("=" * 45)
        for chave, (descricao, _) in opcoes.items():
            print(f"  [{chave}] {descricao}")
        print("=" * 45)

        escolha = input("  Escolha uma opção: ").strip()

        if escolha == "0":
            limpar()
            print("  Até logo!")
            break
        elif escolha in opcoes:
            opcoes[escolha][1]()
        else:
            print("  ✗ Opção inválida.")   #mensagem de opçao invalida
            pausar()


# ── Ponto de entrada ─────────────────────────────────────────
if __name__ == "__main__":
    menu()
    