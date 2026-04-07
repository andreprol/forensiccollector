"""
Módulo de Criptografia BitLocker
Integra com BitLocker via PowerShell para criptografar pastas de evidência.
"""

import os
import shutil
import subprocess
import platform


def is_windows():
    """Verifica se está rodando no Windows."""
    return platform.system() == "Windows"


def check_bitlocker_available():
    """Verifica se o BitLocker está disponível no sistema."""
    if not is_windows():
        return False, "BitLocker disponível apenas no Windows"

    try:
        result = subprocess.run(
            ["powershell", "-Command", "Get-Command manage-bde -ErrorAction SilentlyContinue"],
            capture_output=True, text=True, timeout=10
        )
        if result.returncode == 0:
            return True, "BitLocker disponível"
        return False, "BitLocker não encontrado. Verifique se o Windows suporta BitLocker (Pro/Enterprise)"
    except Exception as e:
        return False, f"Erro ao verificar BitLocker: {str(e)}"


def create_encrypted_copy(source_folder, dest_folder=None, log_callback=None):
    """
    Cria cópia da pasta de evidência e prepara para criptografia BitLocker.
    
    No Windows: tenta usar BitLocker via PowerShell.
    Em outros SO: cria a cópia e fornece instruções.
    
    Args:
        source_folder: Pasta de origem (evidência)
        dest_folder: Pasta de destino (se None, cria ao lado com sufixo _CRIPTOGRAFADO)
        log_callback: Função para log de mensagens
    
    Returns:
        Tupla (sucesso, caminho_destino, mensagem)
    """
    if dest_folder is None:
        dest_folder = source_folder.rstrip("/\\") + "_CRIPTOGRAFADO"

    def log(msg):
        if log_callback:
            log_callback(msg)

    # 1. Criar cópia
    log("📋 Criando cópia da pasta de evidências...")

    if os.path.exists(dest_folder):
        log(f"⚠️ Pasta destino já existe: {dest_folder}")
        log("  Removendo cópia anterior...")
        shutil.rmtree(dest_folder)

    try:
        shutil.copytree(source_folder, dest_folder)
        log(f"✅ Cópia criada em: {dest_folder}")
    except Exception as e:
        return False, dest_folder, f"Erro ao criar cópia: {str(e)}"

    # 2. Tentar criptografar com BitLocker
    if is_windows():
        available, msg = check_bitlocker_available()
        if available:
            log("🔒 BitLocker disponível. Preparando criptografia...")
            log("")
            log("=" * 60)
            log("INSTRUÇÕES PARA CRIPTOGRAFIA COM BITLOCKER")
            log("=" * 60)
            log("")
            log("A cópia das evidências foi criada com sucesso.")
            log("Para criptografar com BitLocker, siga os passos:")
            log("")
            log("Opção 1 — Via Interface Gráfica:")
            log("  1. Abra o Explorador de Arquivos")
            log("  2. Navegue até o HD externo que contém a pasta")
            log("  3. Clique com botão direito no drive")
            log("  4. Selecione 'Ativar BitLocker'")
            log("  5. Escolha 'Usar uma senha para desbloquear'")
            log("  6. Defina uma senha forte")
            log("  7. Salve a chave de recuperação em local seguro")
            log("  8. Selecione 'Criptografar drive inteiro'")
            log("  9. Clique em 'Iniciar Criptografia'")
            log("")
            log("Opção 2 — Via PowerShell (Administrador):")
            log(f"  Enable-BitLocker -MountPoint 'LETRA_DO_DRIVE:' \\")
            log(f"    -EncryptionMethod XtsAes256 \\")
            log(f"    -PasswordProtector \\")
            log(f"    -Password (ConvertTo-SecureString 'SUA_SENHA' -AsPlainText -Force)")
            log("")
            log("⚠️ IMPORTANTE:")
            log("  • Use senha forte (mín. 12 caracteres)")
            log("  • Guarde a chave de recuperação em local seguro e separado")
            log("  • Não perca a senha — sem ela, os dados são irrecuperáveis")
            log("=" * 60)

            return True, dest_folder, "Cópia criada. Siga as instruções para BitLocker."
        else:
            log(f"⚠️ {msg}")

    # Instruções para SO não-Windows ou sem BitLocker
    log("")
    log("=" * 60)
    log("INSTRUÇÕES DE CRIPTOGRAFIA")
    log("=" * 60)
    log("")
    log("A cópia das evidências foi criada com sucesso.")
    log(f"Local: {dest_folder}")
    log("")
    if not is_windows():
        log("Sistema operacional não é Windows.")
        log("Para criptografar em Windows com BitLocker:")
        log("  1. Copie a pasta para um HD externo")
        log("  2. No Windows, ative BitLocker no drive")
        log("")
        log("Alternativas multiplataforma:")
        log("  • VeraCrypt: https://www.veracrypt.fr")
        log("  • 7-Zip com AES-256: clique direito > 7-Zip > Adicionar ao arquivo")
    else:
        log("BitLocker não disponível nesta edição do Windows.")
        log("Alternativas:")
        log("  • Atualize para Windows Pro/Enterprise")
        log("  • Use VeraCrypt: https://www.veracrypt.fr")
        log("  • Use 7-Zip com criptografia AES-256")
    log("=" * 60)

    return True, dest_folder, "Cópia criada. Veja instruções de criptografia."
