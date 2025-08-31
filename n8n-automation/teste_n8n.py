#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de teste para n8n
Autor: Daniel Rocha
Data: 2024
"""

import os
import sys
from datetime import datetime

# Configura UTF-8 para saída padrão (resolve problemas no Windows)
try:
    sys.stdout.reconfigure(encoding='utf-8')
except:
    pass  # Se não conseguir reconfigurar, continua normalmente

def criar_nota_teste():
    """Cria um arquivo de bloco de notas com mensagem de teste"""
    
    # Cria o diretório se não existir (usando caminho absoluto)
    script_dir = os.path.dirname(os.path.abspath(__file__))
    output_dir = os.path.join(script_dir, "output")
    
    try:
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
    except PermissionError:
        # Se não conseguir criar, usa o diretório temporário
        output_dir = os.path.join(os.environ.get('TEMP', ''), 'n8n_output')
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
    
    # Nome do arquivo com timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"teste_n8n_{timestamp}.txt"
    filepath = os.path.join(output_dir, filename)
    
    # Conteúdo da mensagem
    conteudo = f"""DANIEL ROCHA, SEU TESTE N8N FUNCIONOU!

Data e Hora: {datetime.now().strftime("%d/%m/%Y %H:%M:%S")}
Timestamp: {timestamp}

🎉 Parabéns! O n8n está executando seus scripts Python com sucesso!

Este arquivo foi criado automaticamente pelo script teste_n8n.py
executado através do n8n.

Próximos passos:
1. Configure o n8n para executar este script
2. Configure agendamento (cron) para execução automática
3. Integre com outros workflows do n8n

Sucesso! 🚀
"""
    
    try:
        # Cria o arquivo
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(conteudo)
        
        print(f"[OK] Arquivo criado com sucesso: {filepath}")
        print(f"[INFO] Conteúdo: {len(conteudo)} caracteres")
        
        return {
            "success": True,
            "filepath": filepath,
            "filename": filename,
            "timestamp": timestamp,
            "message": "DANIEL ROCHA, SEU TESTE N8N FUNCIONOU!"
        }
        
    except Exception as e:
        print(f"[ERRO] Erro ao criar arquivo: {e}")
        return {
            "success": False,
            "error": str(e)
        }

def main():
    """Função principal"""
    print("=== TESTE N8N - DANIEL ROCHA ===")
    print("Criando arquivo de teste...")
    
    resultado = criar_nota_teste()
    
    if resultado["success"]:
        print("\n[SUCESSO] TESTE CONCLUÍDO COM SUCESSO!")
        print(f"[ARQUIVO] Arquivo: {resultado['filepath']}")
        print(f"[TIMESTAMP] Timestamp: {resultado['timestamp']}")
        print(f"[MENSAGEM] Mensagem: {resultado['message']}")
    else:
        print(f"\n[FALHA] TESTE FALHOU: {resultado['error']}")
    
    return resultado

if __name__ == "__main__":
    main()
