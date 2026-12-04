# Lista de Ajustes e Correções do Sistema

Este documento reúne os bugs encontrados e as melhorias de usabilidade identificadas durante os testes do sistema.

## Bugs / Erros

### 1. Busca no estoque sensível a acentuação

* **Problema:** Ao pesquisar um item na tela de estoque digitando a palavra sem acento (ex: `"leite em po"`), o sistema não encontra o produto, mesmo que `"leite em pó"` esteja cadastrado.
* **Comportamento esperado:** Como a busca já trata corretamente letras maiúsculas e minúsculas, basta implementar a normalização de acentos e cedilhas para que o sistema retorne o produto correspondente mesmo que o usuário digite sem acentuação.

### 2. Validação ausente na tela de venda de chocolate

* **Problema:** O sistema está permitindo finalizar e registrar uma venda mesmo com os campos de identificação do cliente vazios.
* **Comportamento esperado:** Tornar o preenchimento obrigatório antes de concluir a venda. O sistema deve bloquear a finalização e exibir um alerta caso o **Nome do Cliente** ou o **CPF/Telefone** não estejam preenchidos.

## Melhorias e Ajustes de Usabilidade

### 3. Exibir receita/composição dos tipos de chocolate

* **Contexto:** Atualmente não fica claro para o usuário quais insumos são consumidos na produção de cada tipo de chocolate.
* **Ajuste sugerido:** Adicionar uma seção informativa, *tooltip* ou legenda explicando a quantidade exata de cada ingrediente necessária por unidade/tipo de chocolate (ex: *"Barra ao Leite: consome X massas de chocolate, Y de açúcar..."*).