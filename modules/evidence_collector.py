"""
Módulo de Coleta de Evidências
Gerencia cópia, organização e processamento de evidências.
"""

import os
import json
import shutil
from datetime import datetime

from modules.hasher import calculate_sha256
from modules.metadata_extractor import extract_metadata


def create_case_folder(base_path, case_number, case_date=None):
    """
    Cria estrutura de pastas para o caso.
    
    Estrutura:
    base_path/
      Caso_[numero]_[data]/
        evidencias/
        relatorios/
        logs/
        metadata/
    """
    if case_date is None:
        case_date = datetime.now().strftime("%Y%m%d_%H%M%S")

    # Sanitizar número do caso
    safe_case = "".join(c if c.isalnum() or c in "-_." else "_" for c in str(case_number))
    folder_name = f"Caso_{safe_case}_{case_date}"
    case_path = os.path.join(base_path, folder_name)

    # Criar estrutura
    os.makedirs(os.path.join(case_path, "evidencias"), exist_ok=True)
    os.makedirs(os.path.join(case_path, "relatorios"), exist_ok=True)
    os.makedirs(os.path.join(case_path, "logs"), exist_ok=True)
    os.makedirs(os.path.join(case_path, "metadata"), exist_ok=True)

    return case_path


def process_evidence(
    source_files,
    case_path,
    case_info,
    progress_callback=None,
    log_callback=None,
):
    """
    Processa lista de arquivos de evidência.
    
    Args:
        source_files: Lista de caminhos de arquivos fonte
        case_path: Caminho da pasta do caso
        case_info: Dicionário com informações do caso
        progress_callback: Função callback(current, total, message)
        log_callback: Função callback(message)
    
    Returns:
        Dicionário com resultados do processamento
    """
    results = {
        "caso": case_info,
        "data_processamento": datetime.now().isoformat(),
        "arquivos": [],
        "resumo": {
            "total_arquivos": len(source_files),
            "processados": 0,
            "erros": 0,
            "tamanho_total": 0,
        },
    }

    total = len(source_files)

    for idx, src_file in enumerate(source_files):
        file_result = {"arquivo_original": src_file, "status": "pendente"}

        try:
            if log_callback:
                log_callback(f"[{idx+1}/{total}] Processando: {os.path.basename(src_file)}")

            if progress_callback:
                progress_callback(idx, total, f"Calculando hash: {os.path.basename(src_file)}")

            # 1. Calcular hash do arquivo original
            hash_sha256 = calculate_sha256(src_file)
            file_result["hash_sha256_original"] = hash_sha256

            if log_callback:
                log_callback(f"  SHA-256: {hash_sha256}")

            # 2. Extrair metadados
            if progress_callback:
                progress_callback(idx, total, f"Extraindo metadados: {os.path.basename(src_file)}")

            metadata = extract_metadata(src_file)
            file_result["metadados"] = metadata

            if log_callback:
                log_callback(f"  Metadados extraídos: tipo={metadata.get('tipo_arquivo', 'desconhecido')}")

            # 3. Copiar para pasta de evidências
            if progress_callback:
                progress_callback(idx, total, f"Copiando: {os.path.basename(src_file)}")

            dest_dir = os.path.join(case_path, "evidencias")
            dest_file = os.path.join(dest_dir, os.path.basename(src_file))

            # Se já existe, adicionar sufixo
            if os.path.exists(dest_file):
                name, ext = os.path.splitext(os.path.basename(src_file))
                counter = 1
                while os.path.exists(dest_file):
                    dest_file = os.path.join(dest_dir, f"{name}_{counter}{ext}")
                    counter += 1

            shutil.copy2(src_file, dest_file)
            file_result["arquivo_destino"] = dest_file

            # 4. Verificar integridade da cópia
            if progress_callback:
                progress_callback(idx, total, f"Verificando integridade: {os.path.basename(src_file)}")

            hash_copia = calculate_sha256(dest_file)
            file_result["hash_sha256_copia"] = hash_copia
            file_result["integridade_verificada"] = hash_sha256 == hash_copia

            if hash_sha256 == hash_copia:
                if log_callback:
                    log_callback(f"  ✅ Integridade verificada - hashes coincidem")
                file_result["status"] = "sucesso"
                results["resumo"]["processados"] += 1
            else:
                if log_callback:
                    log_callback(f"  ❌ ALERTA: Hashes NÃO coincidem!")
                file_result["status"] = "erro_integridade"
                results["resumo"]["erros"] += 1

            results["resumo"]["tamanho_total"] += metadata.get("tamanho_bytes", 0)

        except Exception as e:
            file_result["status"] = "erro"
            file_result["erro"] = str(e)
            results["resumo"]["erros"] += 1
            if log_callback:
                log_callback(f"  ❌ Erro: {str(e)}")

        results["arquivos"].append(file_result)

    # Salvar JSON de metadados
    json_path = os.path.join(case_path, "metadata", "evidencias.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2, default=str)

    if log_callback:
        log_callback(f"\nMetadados salvos em: {json_path}")
        log_callback(
            f"Resumo: {results['resumo']['processados']}/{total} processados, "
            f"{results['resumo']['erros']} erros"
        )

    if progress_callback:
        progress_callback(total, total, "Processamento concluído")

    return results
