"""
Módulo de Triagem Inteligente
Recomenda ferramentas apropriadas com base no tipo de evidência.
"""

EVIDENCE_TYPES = {
    "local_files": {
        "label": "📁 Arquivos Locais (vídeos, imagens, documentos)",
        "description": "Arquivos armazenados no computador ou mídias externas",
        "tool": "internal",
        "tool_name": "Forensic Collector (esta aplicação)",
        "instructions": (
            "Esta aplicação processará seus arquivos locais.\n\n"
            "Funcionalidades disponíveis:\n"
            "• Cálculo de hash SHA-256\n"
            "• Extração de metadados (EXIF, propriedades de vídeo/documento)\n"
            "• Organização em pastas estruturadas\n"
            "• Cópia segura para HD externo\n"
            "• Criptografia com BitLocker\n"
            "• Geração de relatório PDF com cadeia de custódia"
        ),
    },
    "whatsapp": {
        "label": "💬 Conversas de WhatsApp",
        "description": "Mensagens, mídias e backups do WhatsApp",
        "tool": "external",
        "tool_name": "Cellebrite UFED ou Verifact",
        "instructions": (
            "Para coleta de evidências do WhatsApp, recomendamos:\n\n"
            "🔹 Cellebrite UFED:\n"
            "  • Ferramenta líder em extração de dados móveis\n"
            "  • Conecte o dispositivo via cabo USB\n"
            "  • Selecione 'Extração Lógica' ou 'Extração Física'\n"
            "  • Filtre por aplicativo WhatsApp\n"
            "  • Exporte relatório em formato forense\n\n"
            "🔹 Verifact:\n"
            "  • Plataforma brasileira de preservação de evidências digitais\n"
            "  • Acesse: https://www.verifact.com.br\n"
            "  • Capture as conversas diretamente pela plataforma\n"
            "  • Gera ata notarial com validade jurídica\n"
            "  • Recomendado para evidências que precisam de fé pública"
        ),
    },
    "telegram": {
        "label": "✈️ Conversas de Telegram",
        "description": "Mensagens e mídias do Telegram",
        "tool": "external",
        "tool_name": "Cellebrite UFED ou Verifact",
        "instructions": (
            "Para coleta de evidências do Telegram, recomendamos:\n\n"
            "🔹 Cellebrite UFED:\n"
            "  • Realize extração lógica do dispositivo\n"
            "  • Filtre por aplicativo Telegram\n"
            "  • Inclua mensagens, mídias e metadados\n\n"
            "🔹 Verifact:\n"
            "  • Capture sessões do Telegram Web\n"
            "  • Acesse: https://www.verifact.com.br\n"
            "  • Documente com ata notarial digital\n\n"
            "🔹 Exportação nativa do Telegram Desktop:\n"
            "  • Telegram Desktop > Configurações > Avançado > Exportar dados\n"
            "  • Selecione conversas e tipos de mídia desejados\n"
            "  • Após exportação, use esta aplicação para processar os arquivos"
        ),
    },
    "social_media": {
        "label": "📱 Redes Sociais (Instagram, Facebook, etc.)",
        "description": "Posts, mensagens e perfis de redes sociais",
        "tool": "external",
        "tool_name": "Verifact, Instafollowers ou Inapinsta",
        "instructions": (
            "Para coleta de evidências de redes sociais, recomendamos:\n\n"
            "🔹 Instagram:\n"
            "  • Instafollowers: captura de perfis e posts\n"
            "  • Inapinsta: download de conteúdo do Instagram\n"
            "  • Verifact: preservação com validade jurídica\n\n"
            "🔹 Facebook:\n"
            "  • Verifact: captura de páginas e posts\n"
            "  • Solicite dados via MLAT/requisição judicial ao Facebook\n"
            "  • Download de dados pessoais: Configurações > Suas informações\n\n"
            "🔹 Outras redes:\n"
            "  • Verifact para captura com validade jurídica\n"
            "  • Hunchly para documentação de navegação web\n\n"
            "Após obter os arquivos, use esta aplicação para processar,\n"
            "calcular hashes e gerar relatórios forenses."
        ),
    },
    "web_pages": {
        "label": "🌐 Páginas Web",
        "description": "Sites, blogs, fóruns e conteúdo online",
        "tool": "external",
        "tool_name": "Verifact ou HTTrack",
        "instructions": (
            "Para coleta de evidências de páginas web, recomendamos:\n\n"
            "🔹 Verifact:\n"
            "  • Captura com validade jurídica\n"
            "  • Acesse: https://www.verifact.com.br\n"
            "  • Insira a URL da página a ser preservada\n"
            "  • Gera hash e timestamp certificado\n\n"
            "🔹 HTTrack:\n"
            "  • Clone completo de sites para análise offline\n"
            "  • Download: https://www.httrack.com\n\n"
            "🔹 Wayback Machine:\n"
            "  • Verifique versões arquivadas: https://web.archive.org\n\n"
            "🔹 Print de tela + esta aplicação:\n"
            "  • Capture screenshots da página\n"
            "  • Use esta aplicação para hash e relatório"
        ),
    },
    "emails": {
        "label": "📧 E-mails",
        "description": "Mensagens de e-mail e anexos",
        "tool": "external",
        "tool_name": "Verifact ou exportação nativa",
        "instructions": (
            "Para coleta de evidências de e-mail, recomendamos:\n\n"
            "🔹 Verifact:\n"
            "  • Capture e-mails via webmail com validade jurídica\n"
            "  • Acesse: https://www.verifact.com.br\n\n"
            "🔹 Exportação de arquivos .EML / .MSG:\n"
            "  • Outlook: Arquivo > Salvar Como > formato .msg\n"
            "  • Thunderbird: Arrastar e-mail para pasta (salva como .eml)\n"
            "  • Gmail: Menu (3 pontos) > Fazer download da mensagem\n\n"
            "🔹 Exportação de cabeçalhos completos:\n"
            "  • Gmail: Abrir e-mail > 3 pontos > Mostrar original\n"
            "  • Outlook: Propriedades da mensagem > Cabeçalhos\n\n"
            "Após exportar os arquivos .eml/.msg, use esta aplicação\n"
            "para processar, calcular hashes e gerar relatórios."
        ),
    },
    "disk_image": {
        "label": "💾 Imagem Forense de Disco",
        "description": "Criação de imagem bit-a-bit de disco/partição",
        "tool": "external",
        "tool_name": "FTK Imager",
        "instructions": (
            "Para criação de imagens forenses de disco, recomendamos:\n\n"
            "🔹 FTK Imager (AccessData/Exterro):\n"
            "  • Download gratuito: https://www.exterro.com/ftk-imager\n"
            "  • Passos:\n"
            "    1. Conecte o HD/mídia com write-blocker\n"
            "    2. File > Create Disk Image\n"
            "    3. Selecione 'Physical Drive' ou 'Logical Drive'\n"
            "    4. Escolha formato E01 (Expert Witness)\n"
            "    5. Preencha informações do caso\n"
            "    6. Selecione destino no HD externo\n"
            "    7. Marque 'Verify images after they are created'\n"
            "    8. Clique em 'Start'\n\n"
            "🔹 Importante:\n"
            "  • SEMPRE use write-blocker para preservar evidência\n"
            "  • O FTK Imager calcula hash MD5 e SHA-1 automaticamente\n"
            "  • Após criação, use esta aplicação para relatório adicional"
        ),
    },
    "other": {
        "label": "🔍 Outro tipo de evidência",
        "description": "Outros tipos não listados acima",
        "tool": "external",
        "tool_name": "Consulte procedimento específico",
        "instructions": (
            "Para outros tipos de evidência, considere:\n\n"
            "🔹 Evidências de rede/tráfego:\n"
            "  • Wireshark para captura de pacotes\n"
            "  • NetworkMiner para análise\n\n"
            "🔹 Memória RAM:\n"
            "  • FTK Imager > Capture Memory\n"
            "  • Volatility Framework para análise\n\n"
            "🔹 Registros de sistema:\n"
            "  • Windows Event Viewer\n"
            "  • Exporte logs como .evtx\n\n"
            "🔹 Dispositivos IoT:\n"
            "  • Consulte procedimento específico do fabricante\n\n"
            "Se você possui arquivos já coletados de qualquer fonte,\n"
            "use esta aplicação para processar (hash + metadados + relatório)."
        ),
    },
}


def get_evidence_types():
    """Retorna lista de tipos de evidência disponíveis."""
    return EVIDENCE_TYPES


def get_recommendation(evidence_type_key):
    """Retorna a recomendação para o tipo de evidência selecionado."""
    return EVIDENCE_TYPES.get(evidence_type_key, EVIDENCE_TYPES["other"])
