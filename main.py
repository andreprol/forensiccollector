#!/usr/bin/env python3
"""
Forensic Collector v1.0
Aplicação desktop para coleta de evidências digitais
conforme ISO 27037 e Lei 13.964/2019 (Pacote Anticrime).

Desenvolvido para profissionais de perícia forense digital.
"""

import os
import sys
import json
import threading
from datetime import datetime
import tkinter as tk
from tkinter import filedialog, messagebox

try:
    import customtkinter as ctk
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")
    CTK_AVAILABLE = True
except ImportError:
    CTK_AVAILABLE = False

from modules.triage import get_evidence_types, get_recommendation
from modules.evidence_collector import create_case_folder, process_evidence
from modules.report_generator import generate_report
from modules.bitlocker import create_encrypted_copy


# ═══════════════════════════════════════════════════════════════
# Constantes de estilo
# ═══════════════════════════════════════════════════════════════
FONT_FAMILY = "Segoe UI" if sys.platform == "win32" else "Helvetica"
PRIMARY = "#1a237e"
PRIMARY_LIGHT = "#3949ab"
BG_COLOR = "#f5f5f5"
CARD_BG = "#ffffff"
TEXT_COLOR = "#212121"
GRAY_TEXT = "#757575"
SUCCESS = "#2e7d32"
ERROR = "#c62828"
ACCENT = "#e8eaf6"

APP_VERSION = "1.0.0"


class ForensicCollectorApp:
    """Aplicação principal do Forensic Collector."""

    def __init__(self):
        # Janela principal
        if CTK_AVAILABLE:
            self.root = ctk.CTk()
        else:
            self.root = tk.Tk()

        self.root.title("Forensic Collector v1.0")
        self.root.geometry("900x700")
        self.root.minsize(800, 600)

        if sys.platform == "win32":
            try:
                self.root.iconbitmap("assets/icon.ico")
            except Exception:
                pass

        # Estado
        self.current_step = 0
        self.selected_evidence_type = None
        self.selected_files = []
        self.case_info = {}
        self.dest_path = ""
        self.case_path = ""
        self.results = None

        # Frames para cada etapa
        self.steps = [
            self._build_welcome,        # 0
            self._build_triage,         # 1
            self._build_recommendation, # 2
            self._build_file_select,    # 3
            self._build_case_info,      # 4
            self._build_dest_select,    # 5
            self._build_processing,     # 6
            self._build_encryption,     # 7
            self._build_complete,       # 8
        ]

        # Container principal
        self._build_layout()
        self._show_step(0)

    def _build_layout(self):
        """Constrói layout principal com header, content e footer."""
        # ── Header ──
        self.header_frame = self._frame(self.root)
        self.header_frame.pack(fill="x", padx=0, pady=0)

        header_inner = self._frame(self.header_frame, fg_color=PRIMARY)
        header_inner.pack(fill="x")

        self._label(header_inner, "⚖  Forensic Collector",
                     font=(FONT_FAMILY, 16, "bold"), text_color="white",
                     anchor="w").pack(side="left", padx=20, pady=12)

        self._label(header_inner, f"v{APP_VERSION}",
                     font=(FONT_FAMILY, 10), text_color="#9fa8da",
                     anchor="e").pack(side="right", padx=20, pady=12)

        # ── Progress bar ──
        self.progress_frame = self._frame(self.root, fg_color=ACCENT)
        self.progress_frame.pack(fill="x")

        self.step_label = self._label(self.progress_frame, "",
                                       font=(FONT_FAMILY, 9), text_color=GRAY_TEXT)
        self.step_label.pack(pady=(8, 2))

        if CTK_AVAILABLE:
            self.progress_bar = ctk.CTkProgressBar(self.progress_frame, width=400, height=8,
                                                    progress_color=PRIMARY_LIGHT)
            self.progress_bar.pack(pady=(0, 8))
            self.progress_bar.set(0)
        else:
            import tkinter.ttk as ttk
            self.progress_bar = ttk.Progressbar(self.progress_frame, length=400, mode="determinate")
            self.progress_bar.pack(pady=(0, 8))

        # ── Content ──
        self.content_frame = self._frame(self.root, fg_color=BG_COLOR)
        self.content_frame.pack(fill="both", expand=True, padx=20, pady=10)

        # ── Footer buttons ──
        self.footer_frame = self._frame(self.root, fg_color=BG_COLOR)
        self.footer_frame.pack(fill="x", padx=20, pady=(0, 15))

        self.btn_back = self._button(self.footer_frame, "← Voltar", self._prev_step, width=120)
        self.btn_back.pack(side="left")

        self.btn_next = self._button(self.footer_frame, "Próximo →", self._next_step,
                                      width=120, fg_color=PRIMARY, hover_color=PRIMARY_LIGHT,
                                      text_color="white")
        self.btn_next.pack(side="right")

    # ═══════════════════════════════════════════════════════════════
    # Widget helpers (compatíveis CTk e Tk)
    # ═══════════════════════════════════════════════════════════════
    def _frame(self, parent, fg_color=None, **kw):
        if CTK_AVAILABLE:
            return ctk.CTkFrame(parent, fg_color=fg_color or "transparent", corner_radius=0, **kw)
        else:
            f = tk.Frame(parent, bg=fg_color or BG_COLOR, **kw)
            return f

    def _card(self, parent, **kw):
        if CTK_AVAILABLE:
            return ctk.CTkFrame(parent, fg_color=CARD_BG, corner_radius=10,
                                border_width=1, border_color="#e0e0e0", **kw)
        else:
            return tk.Frame(parent, bg=CARD_BG, relief="groove", bd=1, **kw)

    def _label(self, parent, text, font=None, text_color=None, anchor=None, **kw):
        font = font or (FONT_FAMILY, 11)
        text_color = text_color or TEXT_COLOR
        if CTK_AVAILABLE:
            return ctk.CTkLabel(parent, text=text, font=font, text_color=text_color,
                                anchor=anchor or "center", **kw)
        else:
            return tk.Label(parent, text=text, font=font, fg=text_color,
                           bg=parent.cget("bg") if hasattr(parent, "cget") else BG_COLOR,
                           anchor=anchor or "center", **kw)

    def _button(self, parent, text, command, width=None, fg_color=None,
                hover_color=None, text_color=None, **kw):
        if CTK_AVAILABLE:
            return ctk.CTkButton(
                parent, text=text, command=command,
                width=width or 140, height=36,
                fg_color=fg_color or "#e0e0e0",
                hover_color=hover_color or "#bdbdbd",
                text_color=text_color or TEXT_COLOR,
                font=(FONT_FAMILY, 11),
                corner_radius=6, **kw
            )
        else:
            return tk.Button(parent, text=text, command=command,
                           width=width // 8 if width else 16,
                           font=(FONT_FAMILY, 11), **kw)

    def _entry(self, parent, placeholder="", width=None, **kw):
        if CTK_AVAILABLE:
            e = ctk.CTkEntry(parent, placeholder_text=placeholder,
                             width=width or 400, height=36,
                             font=(FONT_FAMILY, 11), corner_radius=6, **kw)
            return e
        else:
            e = tk.Entry(parent, font=(FONT_FAMILY, 11), width=width // 8 if width else 50, **kw)
            return e

    def _textbox(self, parent, height=200, width=None, **kw):
        if CTK_AVAILABLE:
            tb = ctk.CTkTextbox(parent, height=height, width=width or 600,
                                font=("Consolas" if sys.platform == "win32" else "Courier", 10),
                                corner_radius=6, **kw)
            return tb
        else:
            tb = tk.Text(parent, height=height // 16, width=80,
                        font=("Consolas" if sys.platform == "win32" else "Courier", 10), **kw)
            return tb

    def _radiobutton(self, parent, text, variable, value, command=None):
        if CTK_AVAILABLE:
            return ctk.CTkRadioButton(parent, text=text, variable=variable,
                                       value=value, command=command,
                                       font=(FONT_FAMILY, 11),
                                       radiobutton_width=18, radiobutton_height=18)
        else:
            return tk.Radiobutton(parent, text=text, variable=variable,
                                 value=value, command=command,
                                 font=(FONT_FAMILY, 11),
                                 bg=parent.cget("bg") if hasattr(parent, "cget") else CARD_BG)

    # ═══════════════════════════════════════════════════════════════
    # Navegação
    # ═══════════════════════════════════════════════════════════════
    def _show_step(self, step_num):
        """Mostra a etapa especificada."""
        self.current_step = step_num

        # Limpar content
        for w in self.content_frame.winfo_children():
            w.destroy()

        # Atualizar progresso
        total_steps = len(self.steps) - 1
        progress = step_num / total_steps if total_steps > 0 else 0
        step_names = [
            "Boas-vindas", "Triagem", "Recomendação", "Seleção de Arquivos",
            "Informações do Caso", "Destino", "Processamento", "Criptografia", "Concluído"
        ]

        if CTK_AVAILABLE:
            self.progress_bar.set(progress)
        else:
            self.progress_bar["value"] = progress * 100

        self.step_label.configure(text=f"Etapa {step_num + 1}/{len(self.steps)} — {step_names[step_num]}")

        # Construir etapa
        self.steps[step_num]()

        # Botões
        self.btn_back.configure(state="normal" if step_num > 0 else "disabled")

        if step_num == len(self.steps) - 1:
            self.btn_next.configure(text="Fechar", command=self.root.quit)
        elif step_num == 6:  # Processing
            self.btn_next.configure(state="disabled")
        else:
            self.btn_next.configure(text="Próximo →", command=self._next_step, state="normal")

    def _next_step(self):
        """Avança para próxima etapa com validação."""
        if self.current_step == 1:  # Triagem
            if not self.selected_evidence_type:
                messagebox.showwarning("Atenção", "Selecione um tipo de evidência.")
                return

        if self.current_step == 2:  # Recomendação
            rec = get_recommendation(self.selected_evidence_type)
            if rec["tool"] == "external":
                # Pular para seleção de arquivo mesmo assim (usuário pode ter arquivos já coletados)
                pass

        if self.current_step == 3:  # File select
            if not self.selected_files:
                messagebox.showwarning("Atenção", "Selecione pelo menos um arquivo.")
                return

        if self.current_step == 4:  # Case info
            if not self._validate_case_info():
                return

        if self.current_step == 5:  # Dest select
            if not self.dest_path:
                messagebox.showwarning("Atenção", "Selecione a pasta de destino.")
                return

        next_step = self.current_step + 1
        if next_step < len(self.steps):
            self._show_step(next_step)

    def _prev_step(self):
        """Volta para etapa anterior."""
        if self.current_step > 0:
            self._show_step(self.current_step - 1)

    # ═══════════════════════════════════════════════════════════════
    # Etapa 0: Boas-vindas
    # ═══════════════════════════════════════════════════════════════
    def _build_welcome(self):
        card = self._card(self.content_frame)
        card.pack(fill="both", expand=True, padx=40, pady=30)

        self._label(card, "⚖", font=(FONT_FAMILY, 48)).pack(pady=(30, 5))
        self._label(card, "Forensic Collector",
                     font=(FONT_FAMILY, 24, "bold"), text_color=PRIMARY).pack(pady=(0, 5))
        self._label(card, "Coleta de Evidências Digitais",
                     font=(FONT_FAMILY, 14), text_color=GRAY_TEXT).pack(pady=(0, 20))

        info_text = (
            "Ferramenta profissional para coleta, processamento e\n"
            "preservação de evidências digitais conforme:\n\n"
            "• ISO 27037:2012 — Identificação, coleta e preservação\n"
            "• Lei 13.964/2019 — Pacote Anticrime (Cadeia de Custódia)\n"
            "• Código de Processo Penal — Art. 158-A a 158-F\n\n"
            "Funcionalidades:\n"
            "  🔍  Sistema de triagem inteligente\n"
            "  📋  Cálculo de hash SHA-256\n"
            "  📊  Extração de metadados (EXIF, vídeo, documentos)\n"
            "  📁  Organização em pastas estruturadas\n"
            "  🔒  Criptografia com BitLocker\n"
            "  📄  Relatório PDF com cadeia de custódia"
        )
        self._label(card, info_text, font=(FONT_FAMILY, 11),
                     text_color=TEXT_COLOR, justify="left").pack(pady=(0, 20))

        self._label(card, "Clique em 'Próximo' para iniciar",
                     font=(FONT_FAMILY, 10), text_color=GRAY_TEXT).pack(pady=(0, 20))

    # ═══════════════════════════════════════════════════════════════
    # Etapa 1: Triagem
    # ═══════════════════════════════════════════════════════════════
    def _build_triage(self):
        card = self._card(self.content_frame)
        card.pack(fill="both", expand=True, padx=40, pady=20)

        self._label(card, "Qual tipo de evidência será coletada?",
                     font=(FONT_FAMILY, 16, "bold"), text_color=PRIMARY).pack(pady=(20, 5))
        self._label(card, "Selecione o tipo para receber a recomendação adequada",
                     font=(FONT_FAMILY, 10), text_color=GRAY_TEXT).pack(pady=(0, 15))

        self.triage_var = tk.StringVar(value=self.selected_evidence_type or "")

        evidence_types = get_evidence_types()
        for key, info in evidence_types.items():
            rb = self._radiobutton(
                card, f"  {info['label']}", self.triage_var, key,
                command=lambda: self._on_triage_select()
            )
            rb.pack(anchor="w", padx=40, pady=4)

    def _on_triage_select(self):
        self.selected_evidence_type = self.triage_var.get()

    # ═══════════════════════════════════════════════════════════════
    # Etapa 2: Recomendação
    # ═══════════════════════════════════════════════════════════════
    def _build_recommendation(self):
        card = self._card(self.content_frame)
        card.pack(fill="both", expand=True, padx=40, pady=20)

        rec = get_recommendation(self.selected_evidence_type)

        self._label(card, "Recomendação",
                     font=(FONT_FAMILY, 16, "bold"), text_color=PRIMARY).pack(pady=(20, 5))

        tool_color = SUCCESS if rec["tool"] == "internal" else PRIMARY_LIGHT
        self._label(card, f"Ferramenta recomendada: {rec['tool_name']}",
                     font=(FONT_FAMILY, 13, "bold"), text_color=tool_color).pack(pady=(5, 15))

        # Instruções em textbox
        tb = self._textbox(card, height=300, width=700)
        tb.pack(padx=30, pady=(0, 10), fill="both", expand=True)
        tb.insert("1.0", rec["instructions"])
        if CTK_AVAILABLE:
            tb.configure(state="disabled")
        else:
            tb.configure(state="disabled")

        if rec["tool"] == "internal":
            self._label(card, "✅ Esta aplicação processará seus arquivos. Clique em Próximo.",
                         font=(FONT_FAMILY, 11, "bold"), text_color=SUCCESS).pack(pady=(5, 15))
        else:
            self._label(card, "💡 Você ainda pode prosseguir para processar arquivos já coletados.",
                         font=(FONT_FAMILY, 10), text_color=GRAY_TEXT).pack(pady=(5, 15))

    # ═══════════════════════════════════════════════════════════════
    # Etapa 3: Seleção de Arquivos
    # ═══════════════════════════════════════════════════════════════
    def _build_file_select(self):
        card = self._card(self.content_frame)
        card.pack(fill="both", expand=True, padx=40, pady=20)

        self._label(card, "Selecione os Arquivos de Evidência",
                     font=(FONT_FAMILY, 16, "bold"), text_color=PRIMARY).pack(pady=(20, 10))

        btn_frame = self._frame(card)
        btn_frame.pack(pady=10)

        self._button(btn_frame, "📁 Selecionar Arquivos", self._select_files,
                      fg_color=PRIMARY, hover_color=PRIMARY_LIGHT, text_color="white",
                      width=200).pack(side="left", padx=10)

        self._button(btn_frame, "📂 Selecionar Pasta", self._select_folder,
                      fg_color=PRIMARY_LIGHT, hover_color=PRIMARY, text_color="white",
                      width=200).pack(side="left", padx=10)

        # Lista de arquivos
        self.file_list_label = self._label(card, f"{len(self.selected_files)} arquivo(s) selecionado(s)",
                                            font=(FONT_FAMILY, 11, "bold"), text_color=PRIMARY)
        self.file_list_label.pack(pady=(10, 5))

        self.file_list_box = self._textbox(card, height=250, width=700)
        self.file_list_box.pack(padx=30, pady=(0, 15), fill="both", expand=True)

        if self.selected_files:
            self._update_file_list()

    def _select_files(self):
        files = filedialog.askopenfilenames(
            title="Selecione arquivos de evidência",
            filetypes=[
                ("Todos os arquivos", "*.*"),
                ("Imagens", "*.jpg *.jpeg *.png *.tiff *.bmp *.gif *.heic *.raw"),
                ("Vídeos", "*.mp4 *.avi *.mov *.mkv *.wmv *.flv *.webm"),
                ("Documentos", "*.pdf *.doc *.docx *.xls *.xlsx *.ppt *.pptx *.txt"),
            ]
        )
        if files:
            self.selected_files = list(files)
            self._update_file_list()

    def _select_folder(self):
        folder = filedialog.askdirectory(title="Selecione pasta com evidências")
        if folder:
            files = []
            for root, _, filenames in os.walk(folder):
                for fn in filenames:
                    files.append(os.path.join(root, fn))
            if files:
                self.selected_files = files
                self._update_file_list()
            else:
                messagebox.showinfo("Info", "Nenhum arquivo encontrado na pasta selecionada.")

    def _update_file_list(self):
        self.file_list_label.configure(text=f"{len(self.selected_files)} arquivo(s) selecionado(s)")
        if CTK_AVAILABLE:
            self.file_list_box.configure(state="normal")
        else:
            self.file_list_box.configure(state="normal")
        self.file_list_box.delete("1.0", "end")
        for i, f in enumerate(self.selected_files, 1):
            size = os.path.getsize(f) if os.path.exists(f) else 0
            size_str = self._fmt_size(size)
            self.file_list_box.insert("end", f"{i:3d}. {os.path.basename(f)}  ({size_str})\n")
            self.file_list_box.insert("end", f"     {f}\n\n")

    # ═══════════════════════════════════════════════════════════════
    # Etapa 4: Informações do Caso
    # ═══════════════════════════════════════════════════════════════
    def _build_case_info(self):
        card = self._card(self.content_frame)
        card.pack(fill="both", expand=True, padx=40, pady=20)

        self._label(card, "Informações do Caso",
                     font=(FONT_FAMILY, 16, "bold"), text_color=PRIMARY).pack(pady=(20, 15))

        form = self._frame(card)
        form.pack(padx=50, fill="x")

        fields = [
            ("Número do Processo *:", "numero_processo", "Ex: 0001234-56.2026.8.00.0001"),
            ("Descrição da Evidência *:", "descricao", "Ex: Vídeo de câmera de segurança"),
            ("Nome do Coletor *:", "nome_coletor", "Ex: Perito João da Silva"),
            ("Matrícula/Identificação:", "matricula", "Ex: PF-12345"),
        ]

        self.case_entries = {}

        for label_text, key, placeholder in fields:
            row = self._frame(form)
            row.pack(fill="x", pady=6)

            self._label(row, label_text, font=(FONT_FAMILY, 11),
                         text_color=TEXT_COLOR, anchor="w").pack(anchor="w")
            entry = self._entry(row, placeholder=placeholder, width=500)
            entry.pack(fill="x")

            # Restaurar valores anteriores
            if key in self.case_info and self.case_info[key]:
                if CTK_AVAILABLE:
                    entry.insert(0, self.case_info[key])
                else:
                    entry.insert(0, self.case_info[key])

            self.case_entries[key] = entry

        # Data/hora automática
        row = self._frame(form)
        row.pack(fill="x", pady=6)
        now_str = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        self._label(row, f"Data/Hora da Coleta: {now_str}",
                     font=(FONT_FAMILY, 11, "bold"), text_color=SUCCESS, anchor="w").pack(anchor="w")
        self._label(row, "(preenchimento automático)",
                     font=(FONT_FAMILY, 9), text_color=GRAY_TEXT, anchor="w").pack(anchor="w")

    def _validate_case_info(self):
        """Valida e salva informações do caso."""
        required = ["numero_processo", "descricao", "nome_coletor"]
        self.case_info = {}

        for key, entry in self.case_entries.items():
            val = entry.get().strip()
            self.case_info[key] = val

        self.case_info["data_hora"] = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

        for key in required:
            if not self.case_info.get(key):
                labels = {
                    "numero_processo": "Número do Processo",
                    "descricao": "Descrição da Evidência",
                    "nome_coletor": "Nome do Coletor",
                }
                messagebox.showwarning("Campo obrigatório", f"Preencha o campo: {labels[key]}")
                return False
        return True

    # ═══════════════════════════════════════════════════════════════
    # Etapa 5: Seleção de Destino
    # ═══════════════════════════════════════════════════════════════
    def _build_dest_select(self):
        card = self._card(self.content_frame)
        card.pack(fill="both", expand=True, padx=40, pady=20)

        self._label(card, "Selecione o Destino",
                     font=(FONT_FAMILY, 16, "bold"), text_color=PRIMARY).pack(pady=(20, 5))
        self._label(card, "Escolha o HD externo ou pasta onde as evidências serão armazenadas",
                     font=(FONT_FAMILY, 10), text_color=GRAY_TEXT).pack(pady=(0, 15))

        self._button(card, "📂 Selecionar Pasta de Destino", self._select_dest,
                      fg_color=PRIMARY, hover_color=PRIMARY_LIGHT, text_color="white",
                      width=280).pack(pady=10)

        self.dest_label = self._label(card, self.dest_path or "Nenhum destino selecionado",
                                       font=(FONT_FAMILY, 11), text_color=GRAY_TEXT)
        self.dest_label.pack(pady=10)

        # Info
        info_frame = self._frame(card, fg_color=ACCENT)
        info_frame.pack(fill="x", padx=40, pady=20)

        self._label(info_frame, "ℹ️  Estrutura de pastas que será criada:",
                     font=(FONT_FAMILY, 11, "bold"), text_color=PRIMARY, anchor="w").pack(anchor="w", padx=15, pady=(10, 5))

        structure = (
            f"📂 Caso_{self.case_info.get('numero_processo', 'XXXXX')}_[data]/\n"
            f"   ├── 📁 evidencias/    (arquivos coletados)\n"
            f"   ├── 📁 metadata/      (JSON com metadados e hashes)\n"
            f"   ├── 📁 relatorios/    (relatório PDF)\n"
            f"   └── 📁 logs/          (logs de operação)"
        )
        self._label(info_frame, structure, font=("Consolas" if sys.platform == "win32" else "Courier", 10),
                     text_color=TEXT_COLOR, anchor="w", justify="left").pack(anchor="w", padx=15, pady=(0, 10))

    def _select_dest(self):
        path = filedialog.askdirectory(title="Selecione pasta de destino (HD externo)")
        if path:
            self.dest_path = path
            self.dest_label.configure(text=f"✅ {path}")

    # ═══════════════════════════════════════════════════════════════
    # Etapa 6: Processamento
    # ═══════════════════════════════════════════════════════════════
    def _build_processing(self):
        card = self._card(self.content_frame)
        card.pack(fill="both", expand=True, padx=40, pady=20)

        self._label(card, "Processando Evidências",
                     font=(FONT_FAMILY, 16, "bold"), text_color=PRIMARY).pack(pady=(20, 5))

        self.proc_status = self._label(card, "Iniciando processamento...",
                                        font=(FONT_FAMILY, 11), text_color=GRAY_TEXT)
        self.proc_status.pack(pady=5)

        if CTK_AVAILABLE:
            self.proc_progress = ctk.CTkProgressBar(card, width=500, height=12,
                                                     progress_color=SUCCESS)
            self.proc_progress.pack(pady=10)
            self.proc_progress.set(0)
        else:
            import tkinter.ttk as ttk
            self.proc_progress = ttk.Progressbar(card, length=500, mode="determinate")
            self.proc_progress.pack(pady=10)

        self.proc_log = self._textbox(card, height=300, width=700)
        self.proc_log.pack(padx=20, pady=(5, 15), fill="both", expand=True)

        # Iniciar processamento em thread separada
        thread = threading.Thread(target=self._run_processing, daemon=True)
        thread.start()

    def _run_processing(self):
        """Executa processamento em background."""
        try:
            self._log("=" * 60)
            self._log("FORENSIC COLLECTOR — Processamento de Evidências")
            self._log(f"Início: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
            self._log("=" * 60)
            self._log("")

            # Criar pasta do caso
            self._log("📂 Criando estrutura de pastas...")
            self.case_path = create_case_folder(
                self.dest_path,
                self.case_info.get("numero_processo", "SEM_NUMERO")
            )
            self._log(f"   Pasta criada: {self.case_path}")
            self._log("")

            # Processar evidências
            self._log(f"🔍 Processando {len(self.selected_files)} arquivo(s)...")
            self._log("")

            def progress_cb(current, total, message):
                if total > 0:
                    pct = current / total
                    self.root.after(0, lambda: self._update_proc_progress(pct, message))

            def log_cb(message):
                self._log(message)

            self.results = process_evidence(
                self.selected_files,
                self.case_path,
                self.case_info,
                progress_callback=progress_cb,
                log_callback=log_cb,
            )

            # Gerar relatório PDF
            self._log("")
            self._log("📄 Gerando relatório PDF...")
            report_path = generate_report(self.results, self.case_path, self.case_info)
            self._log(f"   Relatório salvo: {report_path}")

            # Salvar log
            log_path = os.path.join(self.case_path, "logs", "processamento.log")
            if CTK_AVAILABLE:
                log_text = self.proc_log.get("1.0", "end")
            else:
                log_text = self.proc_log.get("1.0", "end")
            with open(log_path, "w", encoding="utf-8") as f:
                f.write(log_text)

            self._log("")
            self._log("=" * 60)
            self._log("✅ PROCESSAMENTO CONCLUÍDO COM SUCESSO")
            self._log(f"Fim: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
            self._log("=" * 60)

            # Habilitar próximo
            self.root.after(0, lambda: self.btn_next.configure(state="normal"))
            self.root.after(0, lambda: self.proc_status.configure(
                text="✅ Processamento concluído! Clique em Próximo.", text_color=SUCCESS))

        except Exception as e:
            self._log(f"\n❌ ERRO FATAL: {str(e)}")
            self.root.after(0, lambda: self.proc_status.configure(
                text=f"❌ Erro: {str(e)}", text_color=ERROR))
            self.root.after(0, lambda: self.btn_next.configure(state="normal"))

    def _update_proc_progress(self, value, message):
        if CTK_AVAILABLE:
            self.proc_progress.set(value)
        else:
            self.proc_progress["value"] = value * 100
        self.proc_status.configure(text=message)

    def _log(self, message):
        """Adiciona mensagem ao log (thread-safe)."""
        def _append():
            if CTK_AVAILABLE:
                self.proc_log.configure(state="normal")
            else:
                self.proc_log.configure(state="normal")
            self.proc_log.insert("end", message + "\n")
            self.proc_log.see("end")
            if CTK_AVAILABLE:
                pass  # keep editable for copy
        self.root.after(0, _append)

    # ═══════════════════════════════════════════════════════════════
    # Etapa 7: Criptografia
    # ═══════════════════════════════════════════════════════════════
    def _build_encryption(self):
        card = self._card(self.content_frame)
        card.pack(fill="both", expand=True, padx=40, pady=20)

        self._label(card, "🔒 Criptografia e Cópia de Segurança",
                     font=(FONT_FAMILY, 16, "bold"), text_color=PRIMARY).pack(pady=(20, 10))

        self.enc_log = self._textbox(card, height=350, width=700)
        self.enc_log.pack(padx=20, pady=10, fill="both", expand=True)

        btn_frame = self._frame(card)
        btn_frame.pack(pady=(5, 15))

        self._button(btn_frame, "🔒 Criar Cópia Criptografada", self._run_encryption,
                      fg_color=PRIMARY, hover_color=PRIMARY_LIGHT, text_color="white",
                      width=260).pack(side="left", padx=10)

        self._button(btn_frame, "⏭ Pular Criptografia", self._next_step,
                      width=180).pack(side="left", padx=10)

    def _run_encryption(self):
        """Executa cópia e preparação para criptografia."""
        def log_cb(msg):
            self.root.after(0, lambda m=msg: self._enc_log_append(m))

        def _do():
            success, dest, message = create_encrypted_copy(
                self.case_path, log_callback=log_cb
            )
            self.root.after(0, lambda: self._enc_log_append(f"\n{message}"))

        thread = threading.Thread(target=_do, daemon=True)
        thread.start()

    def _enc_log_append(self, msg):
        if CTK_AVAILABLE:
            self.enc_log.configure(state="normal")
        self.enc_log.insert("end", msg + "\n")
        self.enc_log.see("end")

    # ═══════════════════════════════════════════════════════════════
    # Etapa 8: Conclusão
    # ═══════════════════════════════════════════════════════════════
    def _build_complete(self):
        card = self._card(self.content_frame)
        card.pack(fill="both", expand=True, padx=40, pady=30)

        self._label(card, "✅", font=(FONT_FAMILY, 48)).pack(pady=(30, 5))
        self._label(card, "Coleta Concluída com Sucesso!",
                     font=(FONT_FAMILY, 20, "bold"), text_color=SUCCESS).pack(pady=(0, 15))

        if self.results:
            resumo = self.results.get("resumo", {})
            summary = (
                f"Arquivos processados: {resumo.get('processados', 0)}/{resumo.get('total_arquivos', 0)}\n"
                f"Erros: {resumo.get('erros', 0)}\n"
                f"Tamanho total: {self._fmt_size(resumo.get('tamanho_total', 0))}\n\n"
                f"Local: {self.case_path}"
            )
            self._label(card, summary, font=(FONT_FAMILY, 12),
                         text_color=TEXT_COLOR, justify="left").pack(pady=10)

        self._label(card, "Arquivos gerados:",
                     font=(FONT_FAMILY, 12, "bold"), text_color=PRIMARY).pack(pady=(15, 5))

        files_info = (
            "📁 evidencias/       → Cópias verificadas dos arquivos originais\n"
            "📋 metadata/          → JSON com hashes e metadados completos\n"
            "📄 relatorios/        → Relatório PDF com cadeia de custódia\n"
            "📝 logs/              → Log completo do processamento"
        )
        self._label(card, files_info, font=("Consolas" if sys.platform == "win32" else "Courier", 10),
                     text_color=TEXT_COLOR, justify="left").pack(pady=10)

        # Botão abrir pasta
        if self.case_path:
            self._button(card, "📂 Abrir Pasta do Caso", self._open_case_folder,
                          fg_color=PRIMARY, hover_color=PRIMARY_LIGHT, text_color="white",
                          width=220).pack(pady=15)

    def _open_case_folder(self):
        """Abre pasta do caso no explorador de arquivos."""
        if sys.platform == "win32":
            os.startfile(self.case_path)
        elif sys.platform == "darwin":
            os.system(f'open "{self.case_path}"')
        else:
            os.system(f'xdg-open "{self.case_path}"')

    # ═══════════════════════════════════════════════════════════════
    # Utilitários
    # ═══════════════════════════════════════════════════════════════
    @staticmethod
    def _fmt_size(size_bytes):
        if size_bytes == 0:
            return "0 B"
        units = ["B", "KB", "MB", "GB", "TB"]
        i = 0
        s = float(size_bytes)
        while s >= 1024 and i < len(units) - 1:
            s /= 1024
            i += 1
        return f"{s:.2f} {units[i]}"

    def run(self):
        """Inicia a aplicação."""
        self.root.mainloop()


def main():
    app = ForensicCollectorApp()
    app.run()


if __name__ == "__main__":
    main()
