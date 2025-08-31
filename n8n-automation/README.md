# 🚀 Automação N8N - Daniel Rocha

Este projeto contém scripts Python para integração com o n8n (ferramenta de automação de workflows).

## 📁 Estrutura do Projeto

```
n8n-automation/
├── teste_n8n.py          # Script de teste principal
├── executar_teste.bat    # Executor Windows
├── output/               # Pasta com arquivos gerados
└── README.md            # Esta documentação
```

## 🎯 Scripts Disponíveis

### 1. `teste_n8n.py`
- **Função**: Cria um arquivo de texto com mensagem de teste
- **Saída**: Arquivo na pasta `output/` com timestamp
- **Mensagem**: "DANIEL ROCHA, SEU TESTE N8N FUNCIONOU!"

## 🔧 Como Usar

### Execução Manual
```bash
# Via Python
python teste_n8n.py

# Via Batch (Windows)
executar_teste.bat
```

### Integração com N8N

1. **Configure o n8n** para executar o script Python
2. **Use o comando**: `python C:\Users\danie\AUTOMATIZAÇÃO\AUTOMATIZAR-EMAIL\n8n-automation\teste_n8n.py`
3. **Configure agendamento** (cron) para execução automática

## 📊 Saída do Script

O script retorna um JSON com:
```json
{
  "success": true,
  "filepath": "output/teste_n8n_20240831_125030.txt",
  "filename": "teste_n8n_20240831_125030.txt",
  "timestamp": "20240831_125030",
  "message": "DANIEL ROCHA, SEU TESTE N8N FUNCIONOU!"
}
```

## 🎉 Próximos Passos

1. ✅ Criar script de teste
2. 🔄 Configurar n8n
3. ⏰ Configurar agendamento
4. 🔗 Integrar com outros workflows

## 📞 Suporte

Para dúvidas sobre n8n ou automação, consulte a documentação oficial do n8n.

---

**Autor**: Daniel Rocha  
**Data**: 2024  
**Versão**: 1.0
