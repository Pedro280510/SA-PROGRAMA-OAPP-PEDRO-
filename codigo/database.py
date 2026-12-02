import json
import os
import sqlite3
from contextlib import contextmanager

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "fabrica.db")

# Pasta dos arquivos .sql (fica ao lado da pasta "codigo")
SQL_DIR = os.path.join(BASE_DIR, "..", "banco_de_dados")
ARQUIVO_ESTRUTURA = os.path.join(SQL_DIR, "estrutura.sql")
ARQUIVO_CRUD = os.path.join(SQL_DIR, "crud.sql")

# O JSON antigo pode estar em "codigo" ou na raiz do projeto
JSON_ANTIGO = next(
    (p for p in (
        os.path.join(BASE_DIR, "dados_fabrica.json"),
        os.path.join(BASE_DIR, "..", "dados_fabrica.json"),
    ) if os.path.exists(p)),
    None,
)


# =========================================
# LEITURA DOS ARQUIVOS .SQL
# =========================================

def ler_arquivo(caminho):
    with open(caminho, "r", encoding="utf-8") as f:
        return f.read()


def carregar_consultas():
    """Lê o crud.sql e devolve {nome_da_consulta: texto_sql}."""
    consultas = {}
    nome = None
    linhas = []

    for linha in ler_arquivo(ARQUIVO_CRUD).splitlines():
        if linha.startswith("-- name:"):
            if nome:
                consultas[nome] = "\n".join(linhas).strip()
            nome = linha.replace("-- name:", "").strip()
            linhas = []
        elif nome:
            linhas.append(linha)

    if nome:
        consultas[nome] = "\n".join(linhas).strip()

    return consultas


CONSULTAS = carregar_consultas()


# =========================================
# CONEXÃO
# =========================================

def conectar():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")  # liga as chaves estrangeiras
    return conn


@contextmanager
def transacao():
    """Abre conexão; faz commit se tudo der certo e rollback se der erro."""
    conn = conectar()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


# =========================================
# CRIAÇÃO + DADOS INICIAIS
# =========================================

def inicializar_banco():
    with transacao() as conn:
        conn.executescript(ler_arquivo(ARQUIVO_ESTRUTURA))  # cria as tabelas
        conn.execute("INSERT OR IGNORE INTO caixa (id) VALUES (1)")

        vazio = conn.execute(
            "SELECT (SELECT COUNT(*) FROM ingredientes) + "
            "(SELECT COUNT(*) FROM chocolates)"
        ).fetchone()[0] == 0

        if vazio:
            if JSON_ANTIGO:
                _importar_json(conn)
            else:
                _dados_padrao(conn)


def _dados_padrao(conn):
    ingredientes = [
        (1, "Massa de Cacau (Kg)", 50),
        (2, "Leite em Pó (Kg)", 50),
        (3, "Açúcar (Kg)", 50),
        (4, "Avelã (Kg)", 50),
    ]
    conn.executemany(
        "INSERT INTO ingredientes (id, nome, estoque) VALUES (?, ?, ?)",
        ingredientes,
    )

    chocolates = [
        (1, "Barra ao Leite", 45.00, 5, {1: 2, 2: 2, 3: 2}),
        (2, "Barra Amargo 70%", 55.00, 3, {1: 4, 3: 1}),
        (3, "BomBom de Avelã", 70.00, 2, {1: 2, 2: 1, 3: 2, 4: 2}),
        (4, "Barra de Chocolate Branco", 50.00, 0, {2: 3, 3: 2}),
        (5, "Barra Crocante com Avelã", 60.00, 4, {1: 3, 2: 1, 3: 1, 4: 1}),
    ]
    for id_choc, nome, preco, prontos, receita in chocolates:
        conn.execute(
            "INSERT INTO chocolates (id, nome, preco, prontos) VALUES (?, ?, ?, ?)",
            (id_choc, nome, preco, prontos),
        )
        for id_ing, qtd in receita.items():
            conn.execute(
                "INSERT INTO receitas (chocolate_id, ingrediente_id, quantidade) "
                "VALUES (?, ?, ?)",
                (id_choc, id_ing, qtd),
            )


def _importar_json(conn):
    """Migra o dados_fabrica.json antigo para o banco (acontece uma única vez)."""
    with open(JSON_ANTIGO, "r", encoding="utf-8") as f:
        d = json.load(f)

    for k, v in d.get("ingredientes", {}).items():
        conn.execute(
            "INSERT INTO ingredientes (id, nome, estoque) VALUES (?, ?, ?)",
            (int(k), v["Item"], v["Estoque"][0]),
        )

    for k, v in d.get("chocolates", {}).items():
        conn.execute(
            "INSERT INTO chocolates (id, nome, preco, prontos, vendidos) "
            "VALUES (?, ?, ?, ?, ?)",
            (int(k), v["Nome"], v["Preco"][0], v["Prontos"][0], v["Vendidos"][0]),
        )
        for id_ing, qtd in v.get("Receita", {}).items():
            conn.execute(
                "INSERT INTO receitas (chocolate_id, ingrediente_id, quantidade) "
                "VALUES (?, ?, ?)",
                (int(k), int(id_ing), qtd),
            )

    for cpf, v in d.get("clientes", {}).items():
        conn.execute(
            "INSERT INTO clientes (cpf, nome, compras) VALUES (?, ?, ?)",
            (cpf, v["Nome"], v["Compras"]),
        )

    for texto in d.get("historico_producao", []):
        conn.execute("INSERT INTO historico_producao (descricao) VALUES (?)", (texto,))

    conn.execute(
        "UPDATE caixa SET receita_vendas = ?, despesas_compras = ? WHERE id = 1",
        (d.get("caixa_vendas", 0.0), d.get("despesas_compras", 0.0)),
    )
