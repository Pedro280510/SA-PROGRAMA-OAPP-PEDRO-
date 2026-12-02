-- =====================================================
-- ESTRUTURA DO BANCO DE DADOS - FÁBRICA DE CHOCOLATE
-- Banco: SQLite
-- Este arquivo é executado automaticamente pelo sistema
-- (database.py) ao iniciar o app.py.
-- =====================================================

-- Tabela principal do CRUD
CREATE TABLE IF NOT EXISTS ingredientes (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,          -- PK
    nome     TEXT    NOT NULL UNIQUE COLLATE NOCASE,
    estoque  INTEGER NOT NULL DEFAULT 0 CHECK (estoque >= 0)
);

CREATE TABLE IF NOT EXISTS chocolates (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,         -- PK
    nome      TEXT    NOT NULL UNIQUE COLLATE NOCASE,
    preco     REAL    NOT NULL CHECK (preco > 0),
    prontos   INTEGER NOT NULL DEFAULT 0 CHECK (prontos >= 0),
    vendidos  INTEGER NOT NULL DEFAULT 0 CHECK (vendidos >= 0)
);

-- Receita: quanto de cada ingrediente vai em cada chocolate
CREATE TABLE IF NOT EXISTS receitas (
    chocolate_id   INTEGER NOT NULL,                     -- FK -> chocolates
    ingrediente_id INTEGER NOT NULL,                     -- FK -> ingredientes
    quantidade     INTEGER NOT NULL CHECK (quantidade > 0),
    PRIMARY KEY (chocolate_id, ingrediente_id),          -- PK composta
    FOREIGN KEY (chocolate_id)   REFERENCES chocolates(id)   ON DELETE CASCADE,
    FOREIGN KEY (ingrediente_id) REFERENCES ingredientes(id) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS clientes (
    cpf      TEXT    PRIMARY KEY,                        -- PK
    nome     TEXT    NOT NULL,
    compras  INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS historico_producao (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,        -- PK
    descricao  TEXT NOT NULL
);

-- Linha única com os totais do caixa
CREATE TABLE IF NOT EXISTS caixa (
    id               INTEGER PRIMARY KEY CHECK (id = 1), -- PK (sempre 1)
    receita_vendas   REAL NOT NULL DEFAULT 0,
    despesas_compras REAL NOT NULL DEFAULT 0
);
