-- ============================================
-- SCRIPT PARA VERIFICAR DADOS NO BANCO
-- ============================================

SET search_path TO os_schema;

-- Contagem de registros
SELECT '=====================================' as separador;
SELECT 'CONTAGEM DE REGISTROS' as titulo;
SELECT '=====================================' as separador;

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
SELECT 'garantia_os', COUNT(*) FROM garantia_os
ORDER BY tabela;

-- Amostra de dados
SELECT '=====================================' as separador;
SELECT 'AMOSTRA DE ORDENS DE SERVIÇO' as titulo;
SELECT '=====================================' as separador;

SELECT 
    os.numero_os,
    os.data_entrada,
    c.nome as cliente,
    v.placa,
    f.valor_total_liquido
FROM ordem_servico os
LEFT JOIN cliente c ON os.id_cliente = c.id_cliente
LEFT JOIN veiculo v ON os.id_veiculo = v.id_veiculo
LEFT JOIN financeiro_os f ON os.id_os = f.id_os
ORDER BY os.data_entrada DESC
LIMIT 10;
