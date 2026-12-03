# Devolutiva formativa — B4 da SA

**Estudante:** Pedro  
**Turma:** Rio Negrinho — Tarde  
**Unidade Curricular:** Programação de Aplicativos  
**Projeto:** Fábrica de Chocolate — ERP  
**Atividade:** Banco de dados e operações CRUD  
**Referência da revisão:** 02/12/2026  
**Arquivo analisado:** `codigo/app.py` e integração com o módulo `database`

## O que você já conseguiu desenvolver

Pedro, a substituição dos arquivos JSON pelo SQLite representa uma evolução importante para o ERP da fábrica de chocolate.

Seu projeto possui processos que dependem diretamente da consistência entre diferentes informações, principalmente nas operações de produção, estoque e vendas.

O banco de dados passou a participar dessas regras de negócio.

Pontos positivos identificados:

- Separação das funções de acesso ao banco.
- Importação das funções `conectar`, `transacao` e `inicializar_banco`.
- Cadastro, edição e exclusão de ingredientes.
- Relacionamento entre chocolates, receitas e ingredientes.
- Consulta dos ingredientes necessários à produção.
- Atualização do estoque de ingredientes.
- Atualização da quantidade de chocolates disponíveis.
- Registro de clientes e vendas.
- Atualização das informações financeiras do caixa.
- Utilização de consultas parametrizadas.
- Tratamento de exceções de integridade.

## Comparação com a devolutiva anterior

### 1. Substituição do JSON — ATENDIDO

O sistema passou a utilizar SQLite como mecanismo de persistência.

### 2. Implementação do CRUD — ATENDIDO

As operações de cadastro, consulta, atualização e exclusão estão presentes no gerenciamento dos ingredientes.

### 3. Organização da persistência — EVOLUÇÃO IDENTIFICADA

As funções de acesso ao banco foram separadas do arquivo principal.

### 4. Tratamento de estoque insuficiente — A DEMONSTRAR

É necessário demonstrar que uma tentativa inválida de produção não gera alterações parciais no banco.

## O que precisa ser corrigido e aprimorado

### 5. Garantir a consistência da produção

Uma operação de produção envolve diferentes alterações:

- Redução do estoque de ingredientes.
- Aumento da quantidade de chocolates produzidos.
- Registro da produção no histórico.

Essas ações precisam ocorrer dentro da mesma transação.

Caso uma delas falhe, todas as alterações relacionadas devem ser desfeitas.

### 6. Impedir exclusões que comprometam receitas

Um ingrediente pode estar associado a diferentes receitas.

A exclusão indiscriminada desse ingrediente pode comprometer o cálculo dos materiais necessários à produção.

**Como melhorar:** definir restrições de exclusão ou permitir a inativação de ingredientes que já possuem vínculos.

### 7. Conferir a atualização do caixa

Uma venda precisa alterar corretamente o estoque dos produtos e a receita financeira.

Exemplo:

- Venda de dois chocolates.
- Redução de duas unidades do estoque.
- Aumento do caixa correspondente ao valor da venda.

Nenhuma dessas alterações deve ocorrer isoladamente.

### 8. Revisar os valores monetários

Utilize uma estratégia consistente para representar preços, custos e receitas.

Considere armazenar valores em centavos ou utilizar mecanismos apropriados de arredondamento.

## Testes recomendados

| Teste | Resultado esperado |
|---|---|
| Cadastrar ingrediente e associá-lo a uma receita | O relacionamento é registrado |
| Produzir com estoque suficiente | Ingredientes diminuem e chocolates prontos aumentam |
| Produzir com estoque insuficiente | Nenhuma alteração indevida é gravada |
| Registrar uma venda | Estoque e caixa são atualizados |
| Excluir ingrediente utilizado em receita | O sistema protege o relacionamento |
| Simular falha durante uma venda | A transação desfaz as alterações incompletas |

## Prioridades para a próxima versão

- [ ] Demonstrar as transações de produção.
- [ ] Demonstrar a integração entre vendas e caixa.
- [ ] Testar o estoque insuficiente.
- [ ] Proteger os relacionamentos das receitas.
- [ ] Documentar as dependências e a inicialização do banco.

## Mensagem final

Pedro, a utilização do banco de dados faz sentido principalmente nas regras de produção e gerenciamento financeiro do seu ERP.

Na apresentação final, procure explicar por que uma venda não pode atualizar o caixa sem atualizar também o estoque.

Essa relação demonstra que o banco não é apenas um local para guardar informações, mas uma ferramenta para garantir a consistência dos processos da empresa.
