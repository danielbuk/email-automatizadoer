#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para upload do DICON.PDF para Google Drive
Autor: Sistema de Automação DICON
Data: 2024
"""

import os
import sys
import imaplib
import email
import tempfile
import base64
from datetime import datetime
from email.header import decode_header
import logging
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
import pickle

# Configura UTF-8 para saída padrão (resolve problemas no Windows)
try:
    sys.stdout.reconfigure(encoding='utf-8')
except:
    pass  # Se não conseguir reconfigurar, continua normalmente

# Configuração de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('upload_dicon.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Configurações do Email
EMAIL_CONFIG = {
    'email': 'dados@diconatacadao.com.br',
    'password': 'Da@#dicon21',  # Senha do email
    'imap_server': 'mail.diconatacadao.com.br',
    'imap_port': 993,
    'use_ssl': True
}

# Configurações do Google Drive
GOOGLE_DRIVE_CONFIG = {
    'credentials_file': 'oauth_credentials.json',
    'token_file': 'token.pickle',
    'folder_name': 'DICON_PDFs',  # Nome da pasta no Google Drive
    'file_name': 'DICON.pdf'  # Nome do arquivo no Google Drive
}

# Scopes necessários para Google Drive
SCOPES = ['https://www.googleapis.com/auth/drive.file']

class DiconUploader:
    def __init__(self):
        self.drive_service = None
        self.folder_id = None
        
    def setup_google_drive(self):
        """Configura conexão com Google Drive usando OAuth2"""
        try:
            creds = None
            
            # Verifica se existe token salvo
            if os.path.exists(GOOGLE_DRIVE_CONFIG['token_file']):
                with open(GOOGLE_DRIVE_CONFIG['token_file'], 'rb') as token:
                    creds = pickle.load(token)
            
            # Se não há credenciais válidas, faz autenticação
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                else:
                    # Verifica se existe arquivo de credenciais
                    if not os.path.exists(GOOGLE_DRIVE_CONFIG['credentials_file']):
                        logger.error(f"Arquivo de credenciais não encontrado: {GOOGLE_DRIVE_CONFIG['credentials_file']}")
                        logger.error("Copie o arquivo oauth_credentials.json para esta pasta")
                        return False
                    
                    flow = InstalledAppFlow.from_client_secrets_file(
                        GOOGLE_DRIVE_CONFIG['credentials_file'], SCOPES)
                    creds = flow.run_local_server(port=0)
                
                # Salva credenciais para próxima execução
                with open(GOOGLE_DRIVE_CONFIG['token_file'], 'wb') as token:
                    pickle.dump(creds, token)
            
            # Cria serviço do Google Drive
            self.drive_service = build('drive', 'v3', credentials=creds)
            
            # Cria ou encontra a pasta DICON_PDFs
            self.folder_id = self._get_or_create_folder()
            
            if not self.folder_id:
                logger.error("Falha ao criar/encontrar pasta no Google Drive")
                return False
            
            logger.info("Conexão com Google Drive configurada com sucesso!")
            return True
            
        except Exception as e:
            logger.error(f"Erro ao configurar Google Drive: {e}")
            return False
    
    def _get_or_create_folder(self):
        """Cria ou encontra a pasta DICON_PDFs no Google Drive"""
        try:
            # Busca pasta existente
            query = f"name='{GOOGLE_DRIVE_CONFIG['folder_name']}' and mimeType='application/vnd.google-apps.folder' and trashed=false"
            results = self.drive_service.files().list(q=query).execute()
            files = results.get('files', [])
            
            if files:
                folder_id = files[0]['id']
                logger.info(f"Pasta '{GOOGLE_DRIVE_CONFIG['folder_name']}' encontrada (ID: {folder_id})")
                return folder_id
            
            # Cria nova pasta
            folder_metadata = {
                'name': GOOGLE_DRIVE_CONFIG['folder_name'],
                'mimeType': 'application/vnd.google-apps.folder'
            }
            
            folder = self.drive_service.files().create(
                body=folder_metadata,
                fields='id'
            ).execute()
            
            folder_id = folder.get('id')
            logger.info(f"Pasta '{GOOGLE_DRIVE_CONFIG['folder_name']}' criada (ID: {folder_id})")
            return folder_id
            
        except Exception as e:
            logger.error(f"Erro ao criar/encontrar pasta: {e}")
            return None
    
    def connect_email(self):
        """Conecta ao servidor de email"""
        try:
            logger.info("Conectando ao servidor de email...")
            
            if EMAIL_CONFIG['use_ssl']:
                mail = imaplib.IMAP4_SSL(EMAIL_CONFIG['imap_server'], EMAIL_CONFIG['imap_port'])
            else:
                mail = imaplib.IMAP4(EMAIL_CONFIG['imap_server'], EMAIL_CONFIG['imap_port'])
            
            mail.login(EMAIL_CONFIG['email'], EMAIL_CONFIG['password'])
            logger.info("Conexão com email estabelecida com sucesso!")
            return mail
            
        except Exception as e:
            logger.error(f"Erro ao conectar ao email: {e}")
            return None
    
    def search_last_dicon_email(self, mail):
        """Busca o último email com DICON.PDF"""
        try:
            mail.select('INBOX')
            
            # Busca todos os emails (últimos 100 para otimizar)
            status, messages = mail.search(None, 'ALL')
            
            if status != 'OK':
                logger.error("Erro ao buscar emails")
                return []
            
            email_ids = messages[0].split()
            logger.info(f"Encontrados {len(email_ids)} emails na caixa de entrada")
            
            # Pega os últimos 100 emails (mais recentes primeiro)
            recent_email_ids = email_ids[-100:] if len(email_ids) > 100 else email_ids
            recent_email_ids.reverse()
            
            logger.info(f"Verificando os últimos {len(recent_email_ids)} emails...")
            
            for email_id in recent_email_ids:
                status, msg_data = mail.fetch(email_id, '(RFC822)')
                
                if status != 'OK':
                    continue
                
                email_body = msg_data[0][1]
                email_message = email.message_from_bytes(email_body)
                
                # Verifica se tem anexo DICON.PDF
                if self._has_dicon_attachment(email_message):
                    subject = email_message.get('Subject', 'Sem assunto')
                    date = email_message.get('Date', 'Sem data')
                    from_addr = email_message.get('From', 'Sem remetente')
                    
                    logger.info(f"[ENCONTRADO] Email com DICON.PDF encontrado!")
                    logger.info(f"   Assunto: {subject}")
                    logger.info(f"   Data: {date}")
                    logger.info(f"   De: {from_addr}")
                    
                    return [(email_id, email_message)]
            
            logger.warning("Nenhum email com DICON.PDF encontrado")
            return []
            
        except Exception as e:
            logger.error(f"Erro ao buscar emails: {e}")
            return []
    
    def _has_dicon_attachment(self, email_message):
        """Verifica se o email tem anexo DICON.PDF"""
        for part in email_message.walk():
            if part.get_content_maintype() == 'multipart':
                continue
            
            if part.get('Content-Disposition') is None:
                continue
            
            filename = part.get_filename()
            if filename:
                if decode_header(filename)[0][1] is not None:
                    filename = decode_header(filename)[0][0].decode(decode_header(filename)[0][1])
                
                if filename.upper() == 'DICON.PDF':
                    return True
        
        return False
    
    def download_dicon_pdf(self, email_message):
        """Download do arquivo DICON.PDF do email"""
        try:
            for part in email_message.walk():
                if part.get_content_maintype() == 'multipart':
                    continue
                
                if part.get('Content-Disposition') is None:
                    continue
                
                filename = part.get_filename()
                if filename:
                    if decode_header(filename)[0][1] is not None:
                        filename = decode_header(filename)[0][0].decode(decode_header(filename)[0][1])
                    
                    if filename.upper() == 'DICON.PDF':
                        # Cria arquivo temporário
                        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.pdf')
                        temp_file.write(part.get_payload(decode=True))
                        temp_file.close()
                        
                        file_size = os.path.getsize(temp_file.name)
                        logger.info(f"DICON.PDF baixado: {temp_file.name}")
                        logger.info(f"Tamanho do arquivo: {file_size:,} bytes ({file_size/1024:.1f} KB)")
                        
                        return temp_file.name
            
            return None
            
        except Exception as e:
            logger.error(f"Erro ao baixar DICON.PDF: {e}")
            return None
    
    def upload_to_google_drive(self, file_path):
        """Faz upload do arquivo para Google Drive"""
        try:
            # Verifica se o arquivo já existe
            query = f"name='{GOOGLE_DRIVE_CONFIG['file_name']}' and '{self.folder_id}' in parents and trashed=false"
            results = self.drive_service.files().list(q=query).execute()
            files = results.get('files', [])
            
            file_id = None
            if files:
                file_id = files[0]['id']
                logger.info("Arquivo existente encontrado, será atualizado")
            
            # Prepara metadados do arquivo
            file_metadata = {
                'name': GOOGLE_DRIVE_CONFIG['file_name'],
                'parents': [self.folder_id]
            }
            
            # Cria mídia para upload
            media = MediaFileUpload(file_path, mimetype='application/pdf', resumable=True)
            
            if file_id:
                # Atualiza arquivo existente
                logger.info("Atualizando arquivo existente...")
                file = self.drive_service.files().update(
                    fileId=file_id,
                    media_body=media
                ).execute()
            else:
                # Cria novo arquivo
                logger.info("Criando novo arquivo...")
                file = self.drive_service.files().create(
                    body=file_metadata,
                    media_body=media,
                    fields='id,webViewLink,webContentLink'
                ).execute()
            
            file_id = file.get('id')
            web_view_link = file.get('webViewLink')
            web_content_link = file.get('webContentLink')
            
            logger.info(f"[SUCESSO] DICON.PDF enviado para Google Drive com sucesso!")
            logger.info(f"ID do arquivo: {file_id}")
            logger.info(f"Link de visualização: {web_view_link}")
            logger.info(f"Link de download: {web_content_link}")
            
            # Cria link de compartilhamento público
            self._make_file_public(file_id)
            
            return {
                'file_id': file_id,
                'web_view_link': web_view_link,
                'web_content_link': web_content_link,
                'direct_link': f"https://drive.google.com/uc?export=download&id={file_id}"
            }
                
        except Exception as e:
            logger.error(f"Erro ao fazer upload para Google Drive: {e}")
            return None
    
    def _make_file_public(self, file_id):
        """Torna o arquivo público para download"""
        try:
            # Cria permissão pública
            permission = {
                'type': 'anyone',
                'role': 'reader'
            }
            
            self.drive_service.permissions().create(
                fileId=file_id,
                body=permission
            ).execute()
            
            logger.info("Arquivo configurado para acesso público")
            
        except Exception as e:
            logger.error(f"Erro ao configurar permissões públicas: {e}")
    
    def cleanup_temp_file(self, file_path):
        """Remove arquivo temporário"""
        try:
            if file_path and os.path.exists(file_path):
                os.unlink(file_path)
                logger.info("Arquivo temporário removido")
        except Exception as e:
            logger.error(f"Erro ao remover arquivo temporário: {e}")
    
    def run(self):
        """Executa o upload completo"""
        logger.info("=== INICIANDO UPLOAD DICON.PDF ===")
        
        # Configura Google Drive
        if not self.setup_google_drive():
            logger.error("Falha ao configurar Google Drive. Abortando...")
            return False
        
        # Conecta ao email
        mail = self.connect_email()
        if not mail:
            logger.error("Falha ao conectar ao email. Abortando...")
            return False
        
        try:
            # Busca o último email com DICON.PDF
            dicon_emails = self.search_last_dicon_email(mail)
            
            if not dicon_emails:
                logger.error("Nenhum email com DICON.PDF encontrado")
                return False
            
            # Processa o email encontrado
            email_id, email_message = dicon_emails[0]
            
            # Download do PDF
            temp_file_path = self.download_dicon_pdf(email_message)
            if not temp_file_path:
                logger.error("Falha ao baixar DICON.PDF")
                return False
            
            try:
                # Upload para Google Drive
                result = self.upload_to_google_drive(temp_file_path)
                if result:
                    logger.info("=== UPLOAD CONCLUÍDO COM SUCESSO ===")
                    return result
                else:
                    logger.error("Falha no upload para Google Drive")
                    return False
                    
            finally:
                # Limpa arquivo temporário
                self.cleanup_temp_file(temp_file_path)
                
        finally:
            # Fecha conexão com email
            try:
                mail.logout()
                logger.info("Conexão com email fechada")
            except:
                pass
        
        return False

def main():
    """Função principal"""
    print("=== UPLOAD DICON.PDF PARA GOOGLE DRIVE ===")
    print("Este script busca o último DICON.PDF e faz upload para Google Drive")
    print("📁 O arquivo será salvo na pasta 'DICON_PDFs' no Google Drive")
    print("🔗 O link será sempre o mesmo e público para download!")
    print()
    
    # Executa upload
    uploader = DiconUploader()
    result = uploader.run()
    
    if result:
        print("\n🎉 UPLOAD CONCLUÍDO COM SUCESSO!")
        print(f"📁 Arquivo salvo na pasta: {GOOGLE_DRIVE_CONFIG['folder_name']}")
        print(f"🔗 Link de visualização: {result['web_view_link']}")
        print(f"📥 Link de download direto: {result['direct_link']}")
        print("💡 O arquivo está configurado para acesso público!")
        print("🌐 Para usar no site da empresa, use este link direto:")
        print(f"   {result['direct_link']}")
    else:
        print("\n❌ UPLOAD FALHOU. Verifique os logs para mais detalhes.")
    
    input("\nPressione Enter para sair...")

if __name__ == "__main__":
    main()
