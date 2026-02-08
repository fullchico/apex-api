-- ============================================
-- SCRIPT PARA LIMPAR TODAS AS TABELAS
-- Uso: Antes de reimportar dados do CSV
-- ============================================

SET search_path TO os_schema;

-- Limpar na ordem correta (respeitar FKs)
TRUNCATE TABLE garantia_os CASCADE;
TRUNCATE TABLE servico_os CASCADE;
TRUNCATE TABLE item_os CASCADE;
TRUNCATE TABLE financeiro_os CASCADE;
TRUNCATE TABLE ordem_servico CASCADE;
TRUNCATE TABLE veiculo CASCADE;
TRUNCATE TABLE funcionario CASCADE;
TRUNCATE TABLE cliente CASCADE;
TRUNCATE TABLE empresa CASCADE;

-- Verificar se tabelas estão vazias
SELECT 
    'empresa' as tabela, 
    COUNT(*) as total 
FROM empresa
UNION ALL
SELECT 'cliente', COUNT(*) FROM cliente
UNION ALL
SELECT 'veiculo', COUNT(*) FROM veiculo
UNION ALL
SELECT 'funcionario', COUNT(*) FROM funcionario
UNION ALL
SELECT 'ordem_servico', COUNT(*) FROM ordem_servico
UNION ALL
SELECT 'financeiro_os', COUNT(*) FROM financeiro_os
UNION ALL
SELECT 'item_os', COUNT(*) FROM item_os
UNION ALL
SELECT 'servico_os', COUNT(*) FROM servico_os
UNION ALL
SELECT 'garantia_os', COUNT(*) FROM garantia_os;
