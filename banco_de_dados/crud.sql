-- =====================================================
-- CRUD DA ENTIDADE INGREDIENTE
-- Cada bloco começa com "-- name: ..." e é lido pelo
-- sistema (database.py). O app.py executa estas consultas.
-- Os valores :nome, :estoque, :id e :busca vêm do sistema.
-- =====================================================

-- name: criar_ingrediente
-- CREATE (cadastro)
INSERT INTO ingredientes (nome, estoque)
VALUES (:nome, :estoque);

-- name: listar_ingredientes
-- READ (consulta; com busca por nome. Busca vazia = todos)
SELECT id, nome, estoque
FROM ingredientes
WHERE nome LIKE :busca
ORDER BY id;

-- name: atualizar_ingrediente
-- UPDATE (edição)
UPDATE ingredientes
SET nome = :nome, estoque = :estoque
WHERE id = :id;

-- name: excluir_ingrediente
-- DELETE (exclusão)
DELETE FROM ingredientes
WHERE id = :id;

-- name: chocolates_que_usam_ingrediente
-- Auxiliar: impede excluir ingrediente usado em receita
SELECT c.nome
FROM receitas r
JOIN chocolates c ON c.id = r.chocolate_id
WHERE r.ingrediente_id = :id;
