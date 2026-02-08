# Guia de Debug - Upload CSV

## 🔍 Verificar se os dados foram importados

### Método 1: Via API (Recomendado)

```bash
# Contar registros
curl http://127.0.0.1:8000/debug/count

# Ver amostra de dados
curl http://127.0.0.1:8000/debug/amostra
```

### Método 2: Via Script Python

```bash
cd /Users/diogobarbosa/www/apex/apex-api
python scripts/verificar_banco.py
```

### Método 3: Via SQL Direto

```sql
-- Contar registros
SELECT 
    'empresa' as tabela, COUNT(*) as total FROM os_schema.empresa
UNION ALL
SELECT 'cliente', COUNT(*) FROM os_schema.cliente
UNION ALL
SELECT 'veiculo', COUNT(*) FROM os_schema.veiculo
UNION ALL
SELECT 'funcionario', COUNT(*) FROM os_schema.funcionario
UNION ALL
SELECT 'ordem_servico', COUNT(*) FROM os_schema.ordem_servico
UNION ALL
SELECT 'financeiro_os', COUNT(*) FROM os_schema.financeiro_os;
```

---

## 🧹 Limpar banco antes do upload

### Via SQL

```bash
psql -h localhost -U postgres -d apex_os -f scripts/limpar_banco.sql
```

Ou copie e execute o conteúdo de `scripts/limpar_banco.sql`

---

## 📋 Checklist de Debug

### 1. Servidor está rodando?
```bash
curl http://127.0.0.1:8000/health
```

**Resposta esperada:**
```json
{
  "status": "healthy",
  "connections": {
    "orm": true,
    "raw": true,
    "errors": []
  }
}
```

### 2. Limpar banco

Execute o script SQL de limpeza ou:
```sql
TRUNCATE TABLE os_schema.financeiro_os CASCADE;
TRUNCATE TABLE os_schema.ordem_servico CASCADE;
TRUNCATE TABLE os_schema.veiculo CASCADE;
TRUNCATE TABLE os_schema.funcionario CASCADE;
TRUNCATE TABLE os_schema.cliente CASCADE;
TRUNCATE TABLE os_schema.empresa CASCADE;
```

### 3. Fazer upload do CSV

Via Swagger UI:
1. Acesse http://127.0.0.1:8000/docs
2. Vá em `POST /api/v1/upload-csv`
3. Clique em "Try it out"
4. Selecione o arquivo CSV
5. Clique em "Execute"

### 4. Verificar logs do servidor

Procure por estas linhas:
```
INFO: Ordens importadas: XXXX
INFO: Financeiros importados: XXXX
INFO: ✅ COMMIT REALIZADO COM SUCESSO!
INFO: 127.0.0.1:XXXXX - "POST /api/v1/upload-csv HTTP/1.1" 200 OK
```

**❌ Se aparecer erro:**
```
ERROR: ❌ ERRO NA IMPORTAÇÃO: ...
INFO: Executando ROLLBACK...
```

### 5. Verificar dados no banco

```bash
curl http://127.0.0.1:8000/debug/count
```

**Resultado esperado:**
```json
{
  "empresa": 16,
  "cliente": 2875,
  "veiculo": 2634,
  "funcionario": 52,
  "ordem_servico": 4328,
  "financeiro_os": 4328,
  "item_os": 0,
  "servico_os": 0,
  "garantia_os": 0
}
```

---

## ⚠️ Problemas Comuns

### Tabelas vazias após "COMMIT REALIZADO COM SUCESSO!"

**Possíveis causas:**
1. Schema errado - verificar se está usando `os_schema`
2. Banco errado - verificar se está conectado em `apex_os`
3. Conexão diferente - API usando uma conexão e você verificando outra

**Solução:**
```sql
-- Verificar schema atual
SELECT current_schema();

-- Verificar banco atual
SELECT current_database();

-- Listar todos os schemas
SELECT schema_name FROM information_schema.schemata;

-- Verificar se tabelas existem
SELECT tablename FROM pg_tables WHERE schemaname = 'os_schema';
```

### Erro "ON CONFLICT DO UPDATE command cannot affect row a second time"

**Causa:** Duplicatas no CSV

**Status:** ✅ Resolvido - Sistema remove duplicatas automaticamente

### Erro "value too long for type character varying(2)"

**Causa:** Campo UF com mais de 2 caracteres

**Status:** ✅ Resolvido - Sistema trunca para 2 caracteres

---

## 📊 Estatísticas Esperadas

Com o arquivo CSV de exemplo (5851 linhas):

| Tabela | Registros Esperados | Observação |
|--------|---------------------|------------|
| empresa | 16 | Empresas únicas |
| cliente | ~2875 | Clientes únicos |
| veiculo | ~2634 | Veículos únicos |
| funcionario | ~52 | Consultores únicos |
| ordem_servico | ~4328 | 807 duplicatas removidas |
| financeiro_os | ~4328 | 1:1 com ordens |
| item_os | 0 | CSV não tem dados |
| servico_os | 0 | CSV não tem dados |
| garantia_os | 0 | CSV não tem dados |

---

## 🚀 Performance

**Importação de 5851 linhas:**
- Transformação: ~0.08s
- Importação: ~1.22s
- **Total: ~1.30s**
- **Velocidade: ~3.326 linhas/segundo**
