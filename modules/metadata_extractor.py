"""
Módulo de Extração de Metadados
Extrai metadados de imagens, vídeos e documentos.
"""

import os
import json
from datetime import datetime

# Extensões suportadas
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".tiff", ".tif", ".bmp", ".gif", ".webp", ".heic", ".heif", ".raw", ".cr2", ".nef"}
VIDEO_EXTENSIONS = {".mp4", ".avi", ".mov", ".mkv", ".wmv", ".flv", ".webm", ".m4v", ".3gp", ".mpeg", ".mpg"}
DOCUMENT_EXTENSIONS = {".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".odt", ".ods", ".odp", ".txt", ".rtf", ".csv"}


def get_file_type(filepath):
    """Determina o tipo de arquivo pela extensão."""
    ext = os.path.splitext(filepath)[1].lower()
    if ext in IMAGE_EXTENSIONS:
        return "image"
    elif ext in VIDEO_EXTENSIONS:
        return "video"
    elif ext in DOCUMENT_EXTENSIONS:
        return "document"
    else:
        return "unknown"


def get_basic_metadata(filepath):
    """Extrai metadados básicos do sistema de arquivos."""
    stat = os.stat(filepath)
    return {
        "nome_arquivo": os.path.basename(filepath),
        "caminho_original": os.path.abspath(filepath),
        "tamanho_bytes": stat.st_size,
        "tamanho_legivel": _format_size(stat.st_size),
        "data_criacao": datetime.fromtimestamp(stat.st_ctime).isoformat(),
        "data_modificacao": datetime.fromtimestamp(stat.st_mtime).isoformat(),
        "data_acesso": datetime.fromtimestamp(stat.st_atime).isoformat(),
        "extensao": os.path.splitext(filepath)[1].lower(),
        "tipo_arquivo": get_file_type(filepath),
    }


def extract_image_metadata(filepath):
    """Extrai metadados EXIF de imagens."""
    metadata = get_basic_metadata(filepath)
    metadata["metadados_especificos"] = {}

    try:
        from PIL import Image
        from PIL.ExifTags import TAGS, GPSTAGS

        img = Image.open(filepath)
        metadata["metadados_especificos"]["formato"] = img.format
        metadata["metadados_especificos"]["modo_cor"] = img.mode
        metadata["metadados_especificos"]["dimensoes"] = f"{img.width}x{img.height}"
        metadata["metadados_especificos"]["largura"] = img.width
        metadata["metadados_especificos"]["altura"] = img.height

        # Extrair EXIF
        exif_data = img.getexif()
        if exif_data:
            exif_readable = {}
            for tag_id, value in exif_data.items():
                tag_name = TAGS.get(tag_id, str(tag_id))
                try:
                    if isinstance(value, bytes):
                        value = value.decode("utf-8", errors="replace")
                    json.dumps(value)  # Testa serialização
                    exif_readable[tag_name] = value
                except (TypeError, ValueError):
                    exif_readable[tag_name] = str(value)

            metadata["metadados_especificos"]["exif"] = exif_readable

            # GPS
            gps_info = exif_data.get(34853)
            if gps_info:
                gps_readable = {}
                for key, val in gps_info.items():
                    tag_name = GPSTAGS.get(key, str(key))
                    try:
                        json.dumps(val)
                        gps_readable[tag_name] = val
                    except (TypeError, ValueError):
                        gps_readable[tag_name] = str(val)
                metadata["metadados_especificos"]["gps"] = gps_readable

        img.close()

    except ImportError:
        metadata["metadados_especificos"]["erro"] = "Pillow não instalado"
    except Exception as e:
        metadata["metadados_especificos"]["erro"] = f"Erro ao extrair EXIF: {str(e)}"

    return metadata


def extract_video_metadata(filepath):
    """Extrai metadados de vídeos usando pymediainfo."""
    metadata = get_basic_metadata(filepath)
    metadata["metadados_especificos"] = {}

    try:
        from pymediainfo import MediaInfo

        media_info = MediaInfo.parse(filepath)
        for track in media_info.tracks:
            track_type = track.track_type.lower()
            track_data = {}
            for attr in [
                "format", "codec_id", "duration", "bit_rate",
                "width", "height", "frame_rate", "frame_count",
                "sampling_rate", "channel_s", "encoded_date",
                "tagged_date", "file_size", "overall_bit_rate",
                "format_profile", "color_space", "bit_depth",
                "compression_mode",
            ]:
                val = getattr(track, attr, None)
                if val is not None:
                    track_data[attr] = val

            if track_data:
                metadata["metadados_especificos"][track_type] = track_data

        # Formatar duração se disponível
        for t in ["general", "video"]:
            if t in metadata["metadados_especificos"]:
                dur = metadata["metadados_especificos"][t].get("duration")
                if dur:
                    try:
                        dur_ms = float(dur)
                        secs = dur_ms / 1000
                        mins, secs = divmod(secs, 60)
                        hrs, mins = divmod(mins, 60)
                        metadata["metadados_especificos"][t]["duracao_formatada"] = (
                            f"{int(hrs):02d}:{int(mins):02d}:{secs:05.2f}"
                        )
                    except (ValueError, TypeError):
                        pass

    except ImportError:
        metadata["metadados_especificos"]["aviso"] = "pymediainfo não instalado"
    except Exception as e:
        metadata["metadados_especificos"]["erro"] = f"Erro ao extrair metadados: {str(e)}"

    return metadata


def extract_document_metadata(filepath):
    """Extrai metadados básicos de documentos."""
    metadata = get_basic_metadata(filepath)
    metadata["metadados_especificos"] = {}

    ext = os.path.splitext(filepath)[1].lower()

    if ext == ".pdf":
        try:
            from PyPDF2 import PdfReader

            reader = PdfReader(filepath)
            info = reader.metadata
            if info:
                for key in ["/Title", "/Author", "/Subject", "/Creator",
                            "/Producer", "/CreationDate", "/ModDate"]:
                    val = info.get(key)
                    if val:
                        clean_key = key.lstrip("/")
                        metadata["metadados_especificos"][clean_key] = str(val)
            metadata["metadados_especificos"]["num_paginas"] = len(reader.pages)
        except ImportError:
            metadata["metadados_especificos"]["aviso"] = "PyPDF2 não instalado"
        except Exception as e:
            metadata["metadados_especificos"]["erro"] = str(e)

    elif ext in {".docx", ".xlsx", ".pptx"}:
        try:
            import zipfile
            from xml.etree import ElementTree

            with zipfile.ZipFile(filepath, "r") as z:
                if "docProps/core.xml" in z.namelist():
                    with z.open("docProps/core.xml") as f:
                        tree = ElementTree.parse(f)
                        root = tree.getroot()
                        ns = {
                            "dc": "http://purl.org/dc/elements/1.1/",
                            "cp": "http://schemas.openxmlformats.org/package/2006/metadata/core-properties",
                            "dcterms": "http://purl.org/dc/terms/",
                        }
                        for tag, prefix in [
                            ("title", "dc"), ("creator", "dc"),
                            ("subject", "dc"), ("description", "dc"),
                            ("lastModifiedBy", "cp"), ("revision", "cp"),
                            ("created", "dcterms"), ("modified", "dcterms"),
                        ]:
                            elem = root.find(f"{prefix}:{tag}", ns)
                            if elem is not None and elem.text:
                                metadata["metadados_especificos"][tag] = elem.text
        except Exception as e:
            metadata["metadados_especificos"]["erro"] = str(e)

    return metadata


def extract_metadata(filepath):
    """
    Extrai metadados de qualquer tipo de arquivo suportado.
    Roteador principal.
    """
    file_type = get_file_type(filepath)

    if file_type == "image":
        return extract_image_metadata(filepath)
    elif file_type == "video":
        return extract_video_metadata(filepath)
    elif file_type == "document":
        return extract_document_metadata(filepath)
    else:
        return get_basic_metadata(filepath)


def _format_size(size_bytes):
    """Formata tamanho em bytes para formato legível."""
    if size_bytes == 0:
        return "0 B"
    units = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    size = float(size_bytes)
    while size >= 1024 and i < len(units) - 1:
        size /= 1024
        i += 1
    return f"{size:.2f} {units[i]}"
