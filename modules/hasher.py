"""
Módulo de Cálculo de Hash SHA-256
Calcula hash de arquivos com suporte a progresso.
"""

import hashlib
import os


def calculate_sha256(filepath, progress_callback=None):
    """
    Calcula o hash SHA-256 de um arquivo.
    
    Args:
        filepath: Caminho do arquivo
        progress_callback: Função callback(bytes_read, total_bytes) para progresso
    
    Returns:
        String com hash SHA-256 em hexadecimal
    """
    sha256 = hashlib.sha256()
    file_size = os.path.getsize(filepath)
    bytes_read = 0
    block_size = 65536  # 64KB

    with open(filepath, "rb") as f:
        while True:
            data = f.read(block_size)
            if not data:
                break
            sha256.update(data)
            bytes_read += len(data)
            if progress_callback and file_size > 0:
                progress_callback(bytes_read, file_size)

    return sha256.hexdigest()


def verify_hash(filepath, expected_hash, progress_callback=None):
    """
    Verifica se o hash de um arquivo corresponde ao esperado.
    
    Returns:
        Tupla (bool, str) - (corresponde, hash_calculado)
    """
    calculated = calculate_sha256(filepath, progress_callback)
    return calculated == expected_hash, calculated
