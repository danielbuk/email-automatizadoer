# Upload DICON.PDF para Google Drive

Este script automatiza o processo de busca e upload do arquivo DICON.PDF para o Google Drive.

## Funcionalidades

- 🔍 Busca automaticamente o último email com anexo DICON.PDF
- 📥 Download do arquivo PDF do email
- ☁️ Upload para Google Drive na pasta "DICON_PDFs"
- 🔗 Gera links públicos para visualização e download
- 🔄 Atualiza arquivo existente se já houver um DICON.pdf

## Configuração

### 1. Credenciais OAuth2 do Google Drive

**IMPORTANTE**: Para usar este script, você precisa criar credenciais OAuth2:

1. Acesse [Google Cloud Console](https://console.cloud.google.com/)
2. Selecione o projeto "tensile-proxy-468412-t2"
3. Vá em "APIs & Services" > "Credentials"
4. Clique em "Create Credentials" > "OAuth 2.0 Client IDs"
5. Escolha "Desktop application"
6. Baixe o arquivo JSON e renomeie para `oauth_credentials.json`
7. Coloque o arquivo na pasta do script

**OU** use o arquivo `oauth_credentials.json` que já está configurado (pode precisar do client_secret correto).

### 2. Configuração do Email

O script está configurado para conectar ao email `dados@diconatacadao.com.br`. A senha será solicitada durante a execução.

### 3. Dependências

Todas as dependências necessárias estão listadas em `requirements.txt`:

```
requests
google-auth
google-auth-oauthlib
google-auth-httplib2
google-api-python-client
```

## Como Usar

### Primeira Execução

1. Execute o script:
   ```bash
   python upload_dicon.py
   ```

2. Confirme a execução digitando `s` quando solicitado

3. Digite a senha do email `dados@diconatacadao.com.br`

4. **Na primeira vez**: Uma janela do navegador abrirá para autorizar o acesso ao Google Drive
   - Faça login no Google
   - Clique em "Permitir"
   - O script salvará um token para futuras execuções

5. O script irá:
   - Buscar o último email com DICON.PDF
   - Fazer download do arquivo
   - Fazer upload para Google Drive
   - Gerar links de acesso

### Execuções Seguintes

- O script usará o token salvo automaticamente
- **Não abrirá navegador**
- **Não precisará autorizar novamente**

### Execução Automatizada

Use o arquivo `executar.bat` para execução automatizada:

```bash
executar.bat
```

## Estrutura no Google Drive

O script cria automaticamente:

- **Pasta**: `DICON_PDFs`
- **Arquivo**: `DICON.pdf` (sempre o mesmo nome)

## Links Gerados

Após o upload, o script fornece:

1. **Link de Visualização**: Para visualizar o PDF no navegador
2. **Link de Download Direto**: Para download automático
3. **Link Público**: Configurado para acesso público

## Logs

O script gera logs detalhados em:
- `upload_dicon.log` - Arquivo de log
- Console - Saída em tempo real

## Autenticação

Na primeira execução, o script abrirá uma janela do navegador para autenticação do Google Drive. Após a autenticação, um arquivo `token.pickle` será criado para futuras execuções.

## Tratamento de Erros

O script inclui tratamento robusto de erros:
- Verificação de conexão com email
- Validação de credenciais do Google Drive
- Tratamento de arquivos temporários
- Logs detalhados para debugging

## Vantagens do Google Drive

- ✅ Links públicos estáveis
- ✅ Sem limite de tamanho de arquivo
- ✅ Interface web para gerenciamento
- ✅ Compartilhamento fácil
- ✅ Backup automático do Google
- ✅ Acesso via API robusta

## Troubleshooting

### Erro de Autenticação
- Verifique se o arquivo `oauth_credentials.json` existe
- Delete o arquivo `token.pickle` para reautenticar
- Confirme se as credenciais OAuth2 estão corretas

### Erro de Email
- Verifique a senha do email
- Confirme se o servidor IMAP está acessível

### Erro de Upload
- Verifique a conexão com internet
- Confirme as permissões da API do Google Drive
- Verifique se o Google Drive tem espaço disponível
