# 📋 INSTRUÇÕES DE INSTALAÇÃO — Forensic Collector v1.0

---

## ⚠️ IMPORTANTE — LEIA PRIMEIRO

Os arquivos deste projeto foram criados no **ambiente remoto do Abacus AI Agent**.
Eles **NÃO estão no seu computador ainda**. Você precisa primeiro **baixar o arquivo ZIP**
e extraí-lo no seu computador Windows antes de executar qualquer comando.

---

## 📌 Resumo dos Passos

| Passo | O que fazer |
|-------|------------|
| 1 | Baixar o arquivo ZIP |
| 2 | Extrair no seu computador |
| 3 | Instalar o Python (se não tiver) |
| 4 | Instalar dependências |
| 5 | Gerar o executável (.exe) |
| 6 | Usar a aplicação |

---

## Passo 1 — Baixar o Arquivo ZIP

1. O arquivo **`ForensicCollector_v1.0.zip`** foi disponibilizado pelo agente Abacus AI.
2. Clique no link de download fornecido na conversa ou baixe o arquivo diretamente do painel do Abacus AI Agent.
3. Salve o arquivo em uma pasta de fácil acesso, por exemplo: `C:\Users\SeuUsuario\Downloads\`

---

## Passo 2 — Extrair o ZIP no Seu Computador

1. Localize o arquivo **`ForensicCollector_v1.0.zip`** que você baixou.
2. **Clique com o botão direito** no arquivo ZIP.
3. Selecione **"Extrair tudo..."** (ou "Extract All...").
4. Escolha uma pasta de destino, por exemplo: `C:\ForensicCollector\`
5. Clique em **"Extrair"**.

> ✅ Após extrair, você terá uma pasta com os seguintes arquivos:
> ```
> ForensicCollector/
> ├── main.py              ← Arquivo principal da aplicação
> ├── build.bat            ← Script para gerar o executável
> ├── requirements.txt     ← Lista de dependências Python
> ├── README.md            ← Documentação completa
> ├── INSTRUCOES_INSTALACAO.md  ← Este arquivo
> ├── GUIA_RAPIDO.txt      ← Guia rápido simplificado
> ├── modules/             ← Módulos da aplicação
> │   ├── __init__.py
> │   ├── triage.py
> │   ├── hasher.py
> │   ├── metadata_extractor.py
> │   ├── evidence_collector.py
> │   ├── report_generator.py
> │   └── bitlocker.py
> ├── assets/              ← Pasta de recursos
> └── tests/               ← Testes automatizados
> ```

---

## Passo 3 — Instalar o Python 3.10 ou Superior

> ⚠️ Se você **já tem Python 3.10+** instalado, pule para o Passo 4.
> Para verificar, abra o **Prompt de Comando** (cmd) e digite:
> ```
> python --version
> ```
> Se aparecer algo como `Python 3.10.x` ou superior, você já tem o Python instalado.

### Como instalar o Python:

1. Acesse: **https://www.python.org/downloads/**
2. Clique no botão amarelo **"Download Python 3.x.x"** (versão mais recente).
3. **Execute o instalador** baixado.
4. **🔴 MUITO IMPORTANTE:** Na primeira tela do instalador, **MARQUE A CAIXA**:
   
   ☑️ **"Add Python to PATH"** (ou "Adicionar Python ao PATH")
   
   > Sem isso, os comandos `python` e `pip` não funcionarão no terminal.

5. Clique em **"Install Now"**.
6. Aguarde a instalação concluir e clique em **"Close"**.

### Verificar se instalou corretamente:

1. **Feche** e **reabra** o Prompt de Comando (cmd).
2. Digite:
   ```
   python --version
   ```
3. Deve aparecer algo como: `Python 3.12.x`

---

## Passo 4 — Instalar as Dependências

1. Abra o **Prompt de Comando** (cmd):
   - Pressione `Win + R`, digite `cmd` e pressione Enter.

2. **Navegue até a pasta do projeto** que você extraiu:
   ```
   cd C:\ForensicCollector
   ```
   > ⚠️ Ajuste o caminho se você extraiu em outro lugar!

3. **Instale as dependências** digitando:
   ```
   pip install -r requirements.txt
   ```

4. Aguarde a instalação de todos os pacotes. Você verá várias mensagens de download.
   Quando terminar, deve aparecer algo como:
   ```
   Successfully installed ...
   ```

> 💡 Se o comando `pip` não for reconhecido, tente: `python -m pip install -r requirements.txt`

### Dependência Opcional — MediaInfo

Para extrair metadados de **vídeos**, é necessário instalar o **MediaInfo**:

1. Acesse: **https://mediaarea.net/en/MediaInfo/Download/Windows**
2. Baixe a versão **"DLL"** ou **"GUI"** para Windows.
3. Instale normalmente.

> Sem o MediaInfo, a aplicação funciona normalmente, mas não extrairá metadados detalhados de arquivos de vídeo.

---

## Passo 5 — Gerar o Executável (.exe)

> Este passo cria um arquivo `.exe` que pode ser executado em qualquer computador Windows,
> **sem precisar ter o Python instalado**.

1. No **Prompt de Comando**, certifique-se de estar na pasta do projeto:
   ```
   cd C:\ForensicCollector
   ```

2. Execute o script de build:
   ```
   build.bat
   ```

3. **Aguarde** — o processo pode levar de **2 a 10 minutos** dependendo do computador.
   Você verá muitas mensagens no terminal. Isso é normal.

4. Quando terminar, o executável estará em:
   ```
   C:\ForensicCollector\dist\ForensicCollector.exe
   ```

> ✅ Pronto! O arquivo `ForensicCollector.exe` é **portátil** — você pode copiá-lo
> para um pendrive e executar em qualquer computador Windows.

---

## Passo 6 — Usar a Aplicação

### Opção A — Executar o .exe (recomendado)

Basta dar **duplo clique** no arquivo:
```
dist\ForensicCollector.exe
```

### Opção B — Executar via Python (para desenvolvimento)

No Prompt de Comando, na pasta do projeto:
```
python main.py
```

### Como funciona a aplicação:

A aplicação segue um assistente (wizard) de **9 etapas**:

| Etapa | Descrição |
|-------|-----------|
| 1 | **Boas-vindas** — Apresentação e conformidade legal |
| 2 | **Triagem** — Selecione o tipo de evidência |
| 3 | **Recomendação** — Ferramenta recomendada para o tipo selecionado |
| 4 | **Seleção de Arquivos** — Escolha os arquivos/pastas a processar |
| 5 | **Informações do Caso** — Preencha número do processo, descrição, etc. |
| 6 | **Destino** — Escolha onde salvar os resultados |
| 7 | **Processamento** — Coleta, hash SHA-256 e extração de metadados |
| 8 | **Criptografia** — Opção de criar cópia criptografada (BitLocker) |
| 9 | **Conclusão** — Resumo e acesso à pasta do caso |

---

## 🔧 Solução de Problemas Comuns

### "python não é reconhecido como comando"
→ O Python não foi adicionado ao PATH. Reinstale o Python e **marque a caixa "Add Python to PATH"**.

### "pip não é reconhecido como comando"
→ Tente: `python -m pip install -r requirements.txt`

### "build.bat não funciona"
→ Certifique-se de estar na pasta correta do projeto. Tente:
```
cd C:\ForensicCollector
dir
```
Você deve ver os arquivos `main.py`, `build.bat`, etc.

### O executável é bloqueado pelo antivírus
→ Isso é comum com executáveis gerados pelo PyInstaller. Adicione uma exceção no seu antivírus para a pasta `dist\`.

### Erro ao extrair metadados de vídeo
→ Instale o MediaInfo (veja Passo 4 — Dependência Opcional).

---

## 📞 Suporte

Em caso de dúvidas ou problemas, entre em contato com o desenvolvedor responsável
ou consulte o arquivo `README.md` para documentação técnica completa.

---

**Forensic Collector v1.0** — Ferramenta de Coleta Forense Digital  
Conformidade: ISO 27037:2012 | Lei 13.964/2019 | CPP Art. 158-A a 158-F
