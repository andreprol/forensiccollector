# ⚖ Forensic Collector v1.0

**Aplicação desktop para coleta de evidências digitais** conforme ISO 27037:2012 e Lei 13.964/2019 (Pacote Anticrime).

Desenvolvida para profissionais de perícia forense digital da Polícia Federal e demais órgãos de segurança pública do Brasil.

---

## 📋 Funcionalidades

| Módulo | Descrição |
|--------|-----------|
| 🔍 **Triagem Inteligente** | Identifica o tipo de evidência e recomenda a melhor ferramenta (FTK Imager, Cellebrite, Verifact, etc.) |
| 📁 **Coleta de Arquivos** | Selecione arquivos locais (vídeos, imagens, documentos) para processamento forense |
| 📋 **Hash SHA-256** | Calcula e verifica hash de cada arquivo para garantir integridade |
| 📊 **Metadados** | Extrai EXIF de imagens, propriedades de vídeos (codec, resolução, duração) e metadados de documentos |
| 📂 **Organização** | Cria estrutura de pastas organizada no HD externo com informações do caso |
| 🔒 **BitLocker** | Integração com BitLocker para criptografia da cópia de evidências |
| 📄 **Relatório PDF** | Gera relatório profissional com cadeia de custódia, hashes, metadados e campos de assinatura |

---

## 🚀 Instalação e Uso

### Pré-requisitos
- Python 3.8 ou superior
- Windows 10/11 (para BitLocker)
- [MediaInfo](https://mediaarea.net/en/MediaInfo) instalado (para metadados de vídeo)

### Instalação das dependências

```bash
pip install -r requirements.txt
```

### Executar a aplicação

```bash
python main.py
```

### Gerar executável (.exe)

**Windows:**
```bash
build.bat
```

**Linux/macOS (para testes):**
```bash
chmod +x build.sh
./build.sh
```

O executável será gerado em `dist/ForensicCollector.exe`.

---

## 📂 Estrutura do Projeto

```
forensic_collector/
├── main.py                          # Aplicação principal (GUI)
├── modules/
│   ├── __init__.py
│   ├── triage.py                    # Sistema de triagem inteligente
│   ├── hasher.py                    # Cálculo de hash SHA-256
│   ├── metadata_extractor.py        # Extração de metadados
│   ├── evidence_collector.py        # Módulo de coleta e processamento
│   ├── report_generator.py          # Geração de relatório PDF
│   └── bitlocker.py                 # Integração com BitLocker
├── assets/                          # Ícones e recursos visuais
├── tests/                           # Testes unitários
├── requirements.txt                 # Dependências Python
├── build.bat                        # Script de build (Windows)
├── build.sh                         # Script de build (Linux/macOS)
├── .gitignore
└── README.md
```

### Estrutura de pastas gerada para cada caso:

```
Caso_[numero]_[data]/
├── evidencias/    → Cópias verificadas dos arquivos originais
├── metadata/      → JSON com hashes SHA-256 e metadados completos
├── relatorios/    → Relatório PDF com cadeia de custódia
└── logs/          → Log completo do processamento
```

---

## 🔄 Fluxo de Trabalho

1. **Boas-vindas** → Apresentação da ferramenta
2. **Triagem** → Selecione o tipo de evidência
3. **Recomendação** → Receba orientações sobre a melhor ferramenta
4. **Seleção de Arquivos** → Escolha arquivos ou pasta com evidências
5. **Informações do Caso** → Preencha nº do processo, descrição, coletor
6. **Destino** → Selecione HD externo ou pasta de destino
7. **Processamento** → Hash, metadados, cópia verificada, relatório PDF
8. **Criptografia** → Cópia de segurança + instruções BitLocker
9. **Conclusão** → Resumo e acesso à pasta do caso

---

## 🔒 Conformidade Legal

- **ISO 27037:2012** — Diretrizes para identificação, coleta, aquisição e preservação de evidências digitais
- **Lei 13.964/2019** (Pacote Anticrime) — Alterações no CPP sobre cadeia de custódia
- **CPP Art. 158-A a 158-F** — Cadeia de custódia de vestígios

---

## 🛠 Tecnologias

| Tecnologia | Uso |
|------------|-----|
| Python 3.x | Linguagem principal |
| CustomTkinter | Interface gráfica moderna |
| hashlib | Cálculo SHA-256 |
| Pillow | Metadados EXIF de imagens |
| pymediainfo | Metadados de vídeo |
| ReportLab | Geração de PDF |
| PyInstaller | Empacotamento em .exe |

---

## 📝 Ferramentas Externas Recomendadas

A aplicação conhece e recomenda as seguintes ferramentas conforme o tipo de evidência:

| Ferramenta | Tipo de Evidência |
|------------|-------------------|
| **FTK Imager** | Imagens forenses de disco (bit-a-bit) |
| **Cellebrite UFED** | Dispositivos móveis (WhatsApp, Telegram) |
| **Verifact** | Páginas web, redes sociais, e-mails (com ata notarial) |
| **Instafollowers / Inapinsta** | Conteúdo do Instagram |
| **HTTrack** | Clone de websites |

---

## ⚠️ Observações Importantes

- **Sempre use write-blocker** ao acessar mídias de evidência
- **Nunca trabalhe no arquivo original** — sempre faça cópia primeiro
- **Guarde a chave de recuperação do BitLocker** em local seguro e separado
- O relatório PDF gerado possui campos para assinatura manual do perito e testemunha
- Todos os hashes são verificados após cópia para garantir integridade

---

## 📜 Licença

Uso interno para órgãos de segurança pública. Todos os direitos reservados.
