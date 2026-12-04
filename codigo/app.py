from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
import unicodedata
from contextlib import closing
from datetime import datetime

from database import conectar, transacao, inicializar_banco, CONSULTAS

app = Flask(__name__)
app.secret_key = "fabrica_chocolate_erp_v1"


# =========================================
# UTILITÁRIOS
# =========================================

def normalizar(texto):
    """Minúsculas e sem acentos/cedilha: 'Leite em Pó' -> 'leite em po'."""
    decomposto = unicodedata.normalize("NFD", texto or "")
    sem_acento = "".join(c for c in decomposto if not unicodedata.combining(c))
    return sem_acento.casefold().strip()


# =========================================
# CRUD DE INGREDIENTE (entidade principal)
# =========================================

def listar_ingredientes(busca=""):
    """READ: lista todos (ou filtra pelo nome, ignorando acentos e maiúsculas)."""
    with closing(conectar()) as conn:
        linhas = conn.execute(
            CONSULTAS["listar_ingredientes"],          # vem do crud.sql
            {"busca": "%"},                            # traz tudo; o filtro é feito abaixo
        ).fetchall()

    termo = normalizar(busca)
    return {
        l["id"]: dict(l)
        for l in linhas
        if termo in normalizar(l["nome"])
    }


def criar_ingrediente(nome, estoque):
    """CREATE"""
    nome = nome.strip()

    if not nome:
        raise ValueError("Nome inválido!")

    if estoque <= 0:
        raise ValueError("Quantidade inválida!")

    try:
        with transacao() as conn:
            conn.execute(
                CONSULTAS["criar_ingrediente"],        # vem do crud.sql
                {"nome": nome, "estoque": estoque},
            )
    except sqlite3.IntegrityError:
        raise ValueError("Ingrediente já cadastrado!")


def atualizar_ingrediente(id_ing, nome, estoque):
    """UPDATE"""
    nome = nome.strip()

    if not nome:
        raise ValueError("Nome inválido!")

    if estoque < 0:
        raise ValueError("Estoque não pode ser negativo!")

    try:
        with transacao() as conn:
            cur = conn.execute(
                CONSULTAS["atualizar_ingrediente"],    # vem do crud.sql
                {"nome": nome, "estoque": estoque, "id": id_ing},
            )
            if cur.rowcount == 0:
                raise ValueError("Ingrediente não encontrado!")
    except sqlite3.IntegrityError:
        raise ValueError("Já existe outro ingrediente com esse nome!")


def excluir_ingrediente(id_ing):
    """DELETE (bloqueia se o ingrediente é usado em alguma receita)"""
    with transacao() as conn:
        usados = conn.execute(
            CONSULTAS["chocolates_que_usam_ingrediente"],   # vem do crud.sql
            {"id": id_ing},
        ).fetchall()

        if usados:
            nomes = ", ".join(u["nome"] for u in usados)
            raise ValueError(
                f"Não é possível excluir: ingrediente usado na receita de {nomes}."
            )

        cur = conn.execute(CONSULTAS["excluir_ingrediente"], {"id": id_ing})   # crud.sql

        if cur.rowcount == 0:
            raise ValueError("Ingrediente não encontrado!")


# =========================================
# DEMAIS REGRAS DO ERP (agora no banco)
# =========================================

def listar_chocolates():
    """Lista os chocolates, já com a receita (ingredientes por caixa) de cada um."""
    with closing(conectar()) as conn:
        linhas = conn.execute(
            "SELECT id, nome, preco, prontos, vendidos FROM chocolates ORDER BY id"
        ).fetchall()

        itens = conn.execute(
            "SELECT r.chocolate_id, i.nome, r.quantidade "
            "FROM receitas r JOIN ingredientes i ON i.id = r.ingrediente_id "
            "ORDER BY i.nome"
        ).fetchall()

    chocolates = {l["id"]: {**dict(l), "receita": []} for l in linhas}

    for it in itens:
        chocolates[it["chocolate_id"]]["receita"].append(
            {"nome": it["nome"], "quantidade": it["quantidade"]}
        )

    return chocolates


def comprar_ingredientes(escolha, quantidade, custo):

    if quantidade <= 0:
        raise ValueError("Quantidade inválida!")

    if custo < 0:
        raise ValueError("Valor inválido!")

    with transacao() as conn:
        cur = conn.execute(
            "UPDATE ingredientes SET estoque = estoque + ? WHERE id = ?",
            (quantidade, escolha),
        )

        if cur.rowcount == 0:
            raise ValueError("Ingrediente não encontrado!")

        conn.execute(
            "UPDATE caixa SET despesas_compras = despesas_compras + ? WHERE id = 1",
            (custo,),
        )


def produzir_chocolate(escolha, lotes):

    if lotes <= 0:
        raise ValueError("Quantidade inválida!")

    with transacao() as conn:
        choc = conn.execute(
            "SELECT id, nome FROM chocolates WHERE id = ?", (escolha,)
        ).fetchone()

        if choc is None:
            raise ValueError("Chocolate inválido!")

        receita = conn.execute(
            "SELECT r.ingrediente_id, r.quantidade, i.nome, i.estoque "
            "FROM receitas r JOIN ingredientes i ON i.id = r.ingrediente_id "
            "WHERE r.chocolate_id = ?",
            (escolha,),
        ).fetchall()

        for item in receita:
            if item["estoque"] < item["quantidade"] * lotes:
                raise ValueError(f"Falta {item['nome']} no estoque!")

        for item in receita:
            conn.execute(
                "UPDATE ingredientes SET estoque = estoque - ? WHERE id = ?",
                (item["quantidade"] * lotes, item["ingrediente_id"]),
            )

        conn.execute(
            "UPDATE chocolates SET prontos = prontos + ? WHERE id = ?",
            (lotes, escolha),
        )

        agora = datetime.now().strftime("%d/%m/%Y %H:%M")

        conn.execute(
            "INSERT INTO historico_producao (descricao) VALUES (?)",
            (f"[{agora}] {lotes}x {choc['nome']}",),
        )


def cadastrar_chocolate(nome, preco, receita):

    nome = nome.strip()

    if not nome:
        raise ValueError("Nome inválido!")

    if preco <= 0:
        raise ValueError("Preço inválido!")

    if not receita:
        raise ValueError("O chocolate precisa de ingredientes!")

    try:
        with transacao() as conn:
            cur = conn.execute(
                "INSERT INTO chocolates (nome, preco) VALUES (?, ?)",
                (nome, preco),
            )
            novo_id = cur.lastrowid

            for id_ing, qtd in receita.items():
                existe = conn.execute(
                    "SELECT 1 FROM ingredientes WHERE id = ?", (id_ing,)
                ).fetchone()

                if not existe:
                    raise ValueError("Ingrediente da receita não encontrado!")

                conn.execute(
                    "INSERT INTO receitas (chocolate_id, ingrediente_id, quantidade) "
                    "VALUES (?, ?, ?)",
                    (novo_id, id_ing, qtd),
                )
    except sqlite3.IntegrityError:
        raise ValueError("Chocolate já cadastrado!")


def vender_chocolates(carrinho, cpf="", nome_cliente=""):

    if not carrinho:
        raise ValueError("Carrinho vazio!")

    # Nome e CPF/telefone são obrigatórios.
    # Mantém só os dígitos do CPF, para "123.456.789-00" e "12345678900"
    # serem o mesmo cliente no programa de fidelidade
    nome_cliente = (nome_cliente or "").strip()
    cpf = "".join(c for c in (cpf or "") if c.isdigit())

    if not nome_cliente:
        raise ValueError("Informe o nome do cliente!")

    if not cpf:
        raise ValueError("Informe o CPF ou telefone do cliente!")

    total = 0.0
    total_caixas = sum(carrinho.values())
    ganhou_brinde = False
    nome_final = nome_cliente

    with transacao() as conn:

        # Confere o estoque antes de vender
        chocolates = {}

        for id_item, quantidade in carrinho.items():
            choc = conn.execute(
                "SELECT id, nome, preco, prontos FROM chocolates WHERE id = ?",
                (id_item,),
            ).fetchone()

            if choc is None:
                raise ValueError("Chocolate inválido!")

            if quantidade <= 0:
                raise ValueError("Quantidade inválida!")

            if choc["prontos"] < quantidade:
                raise ValueError(f"Estoque insuficiente para {choc['nome']}!")

            chocolates[id_item] = choc

        # Cliente + fidelidade (a cada 5 compras)
        cliente = conn.execute(
            "SELECT nome, compras FROM clientes WHERE cpf = ?", (cpf,)
        ).fetchone()

        if cliente is None:
            conn.execute(
                "INSERT INTO clientes (cpf, nome, compras) VALUES (?, ?, 0)",
                (cpf, nome_cliente),
            )
            nome_final = nome_cliente
            compras = 0
        else:
            nome_final = cliente["nome"]
            compras = cliente["compras"]

        compras += 1

        conn.execute(
            "UPDATE clientes SET compras = ? WHERE cpf = ?", (compras, cpf)
        )

        if compras % 5 == 0:
            for id_item, quantidade in carrinho.items():
                if chocolates[id_item]["prontos"] > quantidade:
                    conn.execute(
                        "UPDATE chocolates SET prontos = prontos - 1 WHERE id = ?",
                        (id_item,),
                    )
                    ganhou_brinde = True
                    break

        # Registra a venda
        for id_item, quantidade in carrinho.items():
            choc = chocolates[id_item]

            conn.execute(
                "UPDATE chocolates "
                "SET prontos = prontos - ?, vendidos = vendidos + ? WHERE id = ?",
                (quantidade, quantidade, id_item),
            )

            total += choc["preco"] * quantidade

        # Desconto de atacado
        desconto = 0.0

        if total_caixas >= 5:
            desconto = round(total * 0.10, 2)
            total -= desconto

        total = round(total, 2)

        conn.execute(
            "UPDATE caixa SET receita_vendas = receita_vendas + ? WHERE id = 1",
            (total,),
        )

    return {
        "cliente": nome_final,
        "total": total,
        "desconto": desconto,
        "caixas": total_caixas,
        "brinde": ganhou_brinde,
    }


def ver_relatorio():
    with closing(conectar()) as conn:
        caixa = conn.execute(
            "SELECT receita_vendas, despesas_compras FROM caixa WHERE id = 1"
        ).fetchone()

        historico = [
            l["descricao"]
            for l in conn.execute(
                "SELECT descricao FROM historico_producao ORDER BY id"
            ).fetchall()
        ]

        campeao = conn.execute(
            "SELECT nome, vendidos FROM chocolates "
            "ORDER BY vendidos DESC, id ASC LIMIT 1"
        ).fetchone()

    return {
        "receita": caixa["receita_vendas"],
        "despesas": caixa["despesas_compras"],
        "lucro": caixa["receita_vendas"] - caixa["despesas_compras"],
        "historico": historico,
        "campeao": dict(campeao) if campeao else None,
    }


# =========================================
# CRIA O BANCO AO INICIAR
# =========================================

inicializar_banco()


# =========================================
# MENSAGENS DE ERRO AMIGÁVEIS
# =========================================

def texto_erro(erro):

    if isinstance(erro, KeyError):
        return "Dados inválidos ou incompletos!"

    mensagem = str(erro)

    if "invalid literal" in mensagem or "could not convert" in mensagem:
        return "Valor numérico inválido!"

    return mensagem


# =========================================
# ROTA PRINCIPAL (CONSULTA)
# =========================================

@app.route("/")
def inicio():

    busca = request.args.get("busca", "").strip()

    return render_template(
        "index.html",

        ingredientes=listar_ingredientes(),                # todos (selects)
        ingredientes_tabela=listar_ingredientes(busca),    # tabela (com busca)
        busca=busca,

        chocolates=listar_chocolates(),
        relatorio=ver_relatorio(),
        carrinho=session.get("carrinho", {})
    )


# =========================================
# ROTAS DO CRUD DE INGREDIENTE
# =========================================

@app.route("/cadastrar_ingrediente", methods=["POST"])
def cadastrar_ingrediente():

    try:
        nome = request.form["nome"].strip()
        estoque = int(request.form["estoque"])

        criar_ingrediente(nome, estoque)

        flash("Ingrediente cadastrado com sucesso!", "sucesso")

    except (ValueError, KeyError) as erro:
        flash(texto_erro(erro), "erro")

    return redirect(url_for("inicio"))


@app.route("/editar_ingrediente/<int:id_ing>", methods=["POST"])
def editar_ingrediente(id_ing):

    try:
        nome = request.form["nome"].strip()
        estoque = int(request.form["estoque"])

        atualizar_ingrediente(id_ing, nome, estoque)

        flash("Ingrediente atualizado com sucesso!", "sucesso")

    except (ValueError, KeyError) as erro:
        flash(texto_erro(erro), "erro")

    return redirect(url_for("inicio"))


@app.route("/excluir_ingrediente/<int:id_ing>", methods=["POST"])
def excluir_ingrediente_rota(id_ing):

    try:
        excluir_ingrediente(id_ing)

        flash("Ingrediente excluído com sucesso!", "sucesso")

    except ValueError as erro:
        flash(texto_erro(erro), "erro")

    return redirect(url_for("inicio"))


# =========================================
# ROTA PARA REPOR INGREDIENTES
# =========================================

@app.route("/repor", methods=["POST"])
def repor():

    try:
        escolha = int(request.form["ingrediente"])
        quantidade = int(request.form["quantidade"])
        custo = float(request.form["custo"].replace(",", "."))

        comprar_ingredientes(escolha, quantidade, custo)

        flash("Estoque atualizado com sucesso!", "sucesso")

    except (ValueError, KeyError) as erro:
        flash(texto_erro(erro), "erro")

    return redirect(url_for("inicio"))


# =========================================
# ROTA PARA PRODUZIR CHOCOLATES
# =========================================

@app.route("/produzir", methods=["POST"])
def produzir():

    try:
        escolha = int(request.form["chocolate"])
        lotes = int(request.form["lotes"])

        produzir_chocolate(escolha, lotes)

        flash("Produção concluída com sucesso!", "sucesso")

    except (ValueError, KeyError) as erro:
        flash(texto_erro(erro), "erro")

    return redirect(url_for("inicio"))


# =========================================
# ROTAS DO CARRINHO
# =========================================

@app.route("/adicionar", methods=["POST"])
def adicionar():

    try:
        escolha = int(request.form["produto"])
        quantidade = int(request.form["quantidade"])

        chocolates = listar_chocolates()

        if escolha not in chocolates:
            raise ValueError("Chocolate inválido!")

        if quantidade <= 0:
            raise ValueError("Quantidade inválida!")

        carrinho = session.get("carrinho", {})

        nova_quantidade = carrinho.get(str(escolha), 0) + quantidade

        if nova_quantidade > chocolates[escolha]["prontos"]:
            raise ValueError("Estoque insuficiente!")

        carrinho[str(escolha)] = nova_quantidade

        session["carrinho"] = carrinho

        flash("Produto adicionado ao carrinho!", "sucesso")

    except (ValueError, KeyError) as erro:
        flash(texto_erro(erro), "erro")

    return redirect(url_for("inicio"))


@app.route("/remover/<int:id_item>", methods=["POST"])
def remover(id_item):

    carrinho = session.get("carrinho", {})

    carrinho.pop(str(id_item), None)

    session["carrinho"] = carrinho

    return redirect(url_for("inicio"))


# =========================================
# ROTA PARA FINALIZAR VENDA
# =========================================

@app.route("/finalizar_venda", methods=["POST"])
def finalizar_venda():

    try:
        carrinho = {
            int(k): int(v)
            for k, v in session.get("carrinho", {}).items()
        }

        cpf = request.form.get("cpf", "").strip()
        nome = request.form.get("nome", "").strip()

        resultado = vender_chocolates(carrinho, cpf, nome)

        session["carrinho"] = {}

        flash(
            f"Venda concluída! Total: R$ {resultado['total']:.2f}",
            "sucesso"
        )

        if resultado["desconto"] > 0:
            flash(
                f"Desconto aplicado: R$ {resultado['desconto']:.2f}",
                "sucesso"
            )

        if resultado["brinde"]:
            flash("Parabéns! O cliente ganhou uma caixa grátis!", "sucesso")

    except (ValueError, KeyError) as erro:
        flash(texto_erro(erro), "erro")

    return redirect(url_for("inicio"))


# =========================================
# ROTA PARA CADASTRAR CHOCOLATE
# =========================================

@app.route("/cadastrar_chocolate", methods=["POST"])
def cadastrar_chocolate_rota():

    try:
        nome = request.form["nome"].strip()
        preco = float(request.form["preco"].replace(",", "."))

        receita = {}

        for id_ing in listar_ingredientes():

            quantidade = int(request.form.get(f"ingrediente_{id_ing}", 0))

            if quantidade < 0:
                raise ValueError("Quantidade inválida!")

            if quantidade > 0:
                receita[id_ing] = quantidade

        cadastrar_chocolate(nome, preco, receita)

        flash("Chocolate cadastrado com sucesso!", "sucesso")

    except (ValueError, KeyError) as erro:
        flash(texto_erro(erro), "erro")

    return redirect(url_for("inicio"))


# =========================================
# INICIAR SERVIDOR
# =========================================

if __name__ == "__main__":

    app.run(debug=True)
