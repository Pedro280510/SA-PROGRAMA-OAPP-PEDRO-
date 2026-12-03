# 🍫 Fábrica de Chocolate — Sistema ERP Web

Sistema web de gestão (ERP) desenvolvido em **Python (Flask)** e **SQLite** para o controle completo de uma fábrica de chocolates. A aplicação gerencia desde o cadastro de matérias-primas e receitas até a produção de lotes, vendas com carrinho, programa de fidelidade e fluxo de caixa.

---

## 📋 Funcionalidades Principais

### 🥜 Ingredientes
* **CRUD completo:** cadastro, listagem com filtro de busca por nome, edição de estoque e exclusão.
* **Exclusão protegida:** não é possível excluir um ingrediente vinculado a alguma receita.

### 🛒 Reposição de Estoque & Compras
* Registro de compra de matérias-primas com **atualização automática do estoque**.
* Lançamento automático da compra nas **despesas do caixa**.

### 📖 Catálogo e Receitas de Chocolates
* Cadastro de novos produtos com **preço de venda**.
* Definição da **quantidade exata de cada ingrediente** necessária por lote.

### 🏭 Controle de Produção
* Fabricação de lotes com **baixa automática** nos ingredientes utilizados.
* Incremento do estoque de produtos prontos.
* Registro no histórico com **data e hora**.

### 💰 Ponto de Venda (PDV) & Carrinho
* Adição e remoção de itens via sessão (`Flask session`) com **validação de estoque em tempo real**.
* **Desconto de atacado:** 10% automático para compras de **5 ou mais caixas**.
* **Programa de fidelidade:**
  * Identificação do cliente por **CPF** (com normalização de pontuação).
  * A cada **5 compras**, o cliente ganha **1 caixa extra de brinde**, caso haja estoque excedente.

### 📊 Relatório Gerencial
* Receita bruta.
* Despesas com compras.
* Lucro líquido.
* Histórico de produção.
* Produto campeão de vendas.

---

## 🛠️ Tecnologias Utilizadas

| Camada         | Tecnologia                                                        |
| -------------- | ----------------------------------------------------------------- |
| **Back-end**   | Python 3, Flask                                                   |
| **Banco**      | SQLite 3 (chaves estrangeiras e transações seguras)               |
| **Front-end**  | HTML5 / Jinja2 (`templates/index.html`)                           |

---

## 📂 Estrutura do Projeto

Para que o sistema funcione corretamente, mantenha os arquivos organizados da seguinte forma:

```text
fabrica-chocolate-erp/
│
├── app.py               # Rotas Flask, regras de negócio e controle de sessão
├── database.py          # Conexão SQLite, gerenciador de transações e leitura dos arquivos .sql
├── schema.sql           # DDL com a criação das tabelas (ingredientes, chocolates, receitas, etc.)
├── crud.sql             # Consultas SQL nomeadas (-- name: ...) para o CRUD de ingredientes
└── templates/
    └── index.html       # Interface web principal do sistema
```

---

## 🚀 Como Executar

### Pré-requisitos
* Python 3.9 ou superior
* `pip`

### Passo a passo

```bash
# 1. Clone o repositório
git clone <url-do-repositorio>
cd fabrica-chocolate-erp

# 2. (Opcional) Crie e ative um ambiente virtual
python -m venv venv
source venv/bin/activate        # Linux/macOS
venv\Scripts\activate           # Windows

# 3. Instale as dependências
pip install flask

# 4. Inicie a aplicação
python app.py
```

Acesse no navegador: **http://127.0.0.1:5000**

> O banco SQLite é criado automaticamente a partir do `schema.sql` na primeira execução.

---

## 📐 Regras de Negócio

| Regra                    | Descrição                                                                                         |
| ------------------------ | ------------------------------------------------------------------------------------------------- |
| **Exclusão de ingrediente** | Bloqueada se o ingrediente fizer parte de qualquer receita.                                    |
| **Compra de insumos**    | Soma a quantidade ao estoque e registra o valor como despesa.                                     |
| **Produção**             | Só ocorre se houver estoque suficiente de todos os ingredientes da receita.                       |
| **Venda**                | Itens são validados contra o estoque de produtos prontos ao entrar no carrinho.                   |
| **Desconto de atacado**  | 10% sobre o total quando a quantidade de caixas for **≥ 5**.                                      |
| **Fidelidade**           | A cada 5 compras do mesmo CPF, 1 caixa de brinde (somente se houver estoque excedente).           |
| **CPF**                  | Pontos e traços são removidos antes da consulta e do registro.                                    |

---

## 🧭 Fluxo de Uso Sugerido

1. **Cadastre os ingredientes** e dê entrada no estoque via compras.
2. **Crie os chocolates** informando preço e a receita (ingredientes por lote).
3. **Produza lotes** para abastecer o estoque de produtos prontos.
4. **Venda pelo PDV**, adicionando itens ao carrinho e informando o CPF do cliente (opcional).
5. **Acompanhe os resultados** no relatório gerencial.

---

## 📄 Licença

Projeto de uso educacional. Defina aqui a licença de sua preferência (ex.: MIT).
