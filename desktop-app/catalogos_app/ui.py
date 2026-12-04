from __future__ import annotations

import os
import queue
import subprocess
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk


from . import __version__
from .config import load_settings, save_settings, settings_path, user_data_dir
from .images import resolve_images_folder
from .pdf_generator import generate_pdf
from .platform_utils import enable_windows_dpi_awareness
from .service import generate_catalogs, load_and_validate, recent_generations, validate_profile


BRAND = {
    "forest": "#1E4A2E",
    "forest_deep": "#123723",
    "leaf": "#6F8D55",
    "honey": "#FBB945",
    "terracotta": "#DF5F14",
    "paper": "#F8F4E8",
    "surface": "#FFFEFA",
    "ink": "#29352D",
    "muted": "#68746A",
    "border": "#E5DECF",
    "soft_green": "#E7EEE3",
}


def _brand_asset_path(filename: str) -> Path:
    """Resolve assets from the source tree or the PyInstaller application bundle."""
    bundle_root = getattr(sys, "_MEIPASS", None)
    if bundle_root:
        return Path(bundle_root) / "assets" / "brand" / filename
    return Path(__file__).resolve().parents[1] / "assets" / "brand" / filename


class CatalogApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title(f"De La Buena · Catálogos {__version__}")
        self.geometry("980x790")
        self.minsize(820, 700)
        self.settings = load_settings()
        self.source_path: Path | None = None
        configured_images = self.settings.get("paths", {}).get("images", "")
        default_images_path = user_data_dir() / "Fotos"
        self.images_path_auto = (
            not configured_images
            or configured_images == "assets/Fotos"
            or Path(configured_images).expanduser().resolve() == default_images_path.resolve()
        )
        self.images_path = Path(configured_images).expanduser() if configured_images and configured_images != "assets/Fotos" else default_images_path
        self.images_path.mkdir(parents=True, exist_ok=True)
        configured_output = self.settings.get("paths", {}).get("output", "")
        self.output_path = Path(configured_output).expanduser() if configured_output else Path.home() / "Documents" / "De La Buena" / "Catálogos"
        if not settings_path().exists():
            self.settings.setdefault("paths", {})["images"] = str(self.images_path)
            self.settings["paths"]["output"] = str(self.output_path)
            save_settings(self.settings)
        self.result = None
        self.busy = False
        self.events: queue.Queue = queue.Queue()
        self._build_ui()
        self.after(150, self._drain_events)

    def _build_ui(self) -> None:
        from PIL import Image, ImageTk

        self.configure(bg=BRAND["paper"])
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure("App.TFrame", background=BRAND["paper"])
        style.configure("App.TLabel", background=BRAND["paper"], foreground=BRAND["ink"])
        style.configure("Card.TFrame", background=BRAND["surface"])
        style.configure(
            "Card.TLabelframe",
            background=BRAND["surface"],
            bordercolor=BRAND["border"],
            borderwidth=1,
            relief="solid",
            padding=14,
        )
        style.configure(
            "Card.TLabelframe.Label",
            background=BRAND["surface"],
            foreground=BRAND["forest"],
            font=("Helvetica", 10, "bold"),
        )
        style.configure(
            "Card.TLabel",
            background=BRAND["surface"],
            foreground=BRAND["ink"],
            font=("Helvetica", 10),
        )
        style.configure(
            "Muted.TLabel",
            background=BRAND["surface"],
            foreground=BRAND["muted"],
            font=("Helvetica", 9),
        )
        style.configure(
            "Eyebrow.TLabel",
            background=BRAND["surface"],
            foreground=BRAND["leaf"],
            font=("Helvetica", 8, "bold"),
        )
        style.configure(
            "Primary.TButton",
            font=("Helvetica", 10, "bold"),
            padding=(16, 10),
            foreground="#FFFFFF",
            background=BRAND["forest"],
            bordercolor=BRAND["forest"],
            focuscolor=BRAND["honey"],
        )
        style.map(
            "Primary.TButton",
            background=[("disabled", "#B8C5B5"), ("active", "#2C6440")],
            foreground=[("disabled", "#F6F5F0"), ("active", "#FFFFFF")],
        )
        style.configure(
            "Gold.TButton",
            font=("Helvetica", 10, "bold"),
            padding=(16, 10),
            foreground=BRAND["forest_deep"],
            background=BRAND["honey"],
            bordercolor=BRAND["honey"],
            focuscolor=BRAND["terracotta"],
        )
        style.map(
            "Gold.TButton",
            background=[("disabled", "#E6D7AE"), ("active", "#FFD16B")],
            foreground=[("disabled", "#77766C"), ("active", BRAND["forest_deep"])],
        )
        style.configure(
            "Secondary.TButton",
            font=("Helvetica", 9, "bold"),
            padding=(12, 8),
            foreground=BRAND["forest"],
            background="#F1F4EC",
            bordercolor="#D8E1D2",
        )
        style.map(
            "Secondary.TButton",
            background=[("disabled", "#F1F1ED"), ("active", "#E3EBDD")],
            foreground=[("disabled", "#929A90"), ("active", BRAND["forest"])],
        )
        style.configure(
            "TCombobox",
            padding=7,
            fieldbackground="#FFFFFF",
            background="#FFFFFF",
            foreground=BRAND["ink"],
            arrowcolor=BRAND["forest"],
        )
        style.configure(
            "TCheckbutton",
            background=BRAND["surface"],
            foreground=BRAND["ink"],
            font=("Helvetica", 9),
        )
        style.map("TCheckbutton", background=[("active", BRAND["surface"])])
        style.configure(
            "Horizontal.TProgressbar",
            troughcolor="#E8E2D6",
            background=BRAND["honey"],
            bordercolor="#E8E2D6",
            lightcolor=BRAND["honey"],
            darkcolor=BRAND["honey"],
        )

        outer = ttk.Frame(self, style="App.TFrame")
        outer.pack(fill="both", expand=True)

        # Cabecera de marca: el sello original de De La Buena también identifica
        # la ventana y el Dock/barra de tareas cuando Tk lo permite.
        header = tk.Frame(outer, bg=BRAND["forest"], height=118)
        header.pack(fill="x")
        header.pack_propagate(False)
        header_inner = tk.Frame(header, bg=BRAND["forest"])
        header_inner.pack(fill="both", expand=True, padx=26, pady=17)

        self.brand_logo_photo = None
        logo_path = _brand_asset_path("delabuena-logo.jpg")
        if logo_path.is_file():
            try:
                with Image.open(logo_path) as source:
                    logo = source.convert("RGB").resize((78, 78), Image.Resampling.LANCZOS)
                self.brand_logo_photo = ImageTk.PhotoImage(logo)
                logo_label = tk.Label(
                    header_inner,
                    image=self.brand_logo_photo,
                    bg=BRAND["forest"],
                    borderwidth=0,
                    highlightthickness=0,
                )
                logo_label.pack(side="left", padx=(0, 17))
                try:
                    self.iconphoto(True, self.brand_logo_photo)
                except tk.TclError:
                    pass
            except (OSError, tk.TclError):
                self.brand_logo_photo = None

        brand_text = tk.Frame(header_inner, bg=BRAND["forest"])
        brand_text.pack(side="left", fill="y", expand=True)
        tk.Label(
            brand_text,
            text="DE LA BUENA",
            bg=BRAND["forest"],
            fg="#FFFEF5",
            font=("Helvetica", 20, "bold"),
        ).pack(anchor="w", pady=(7, 0))
        tk.Label(
            brand_text,
            text="Sabores que hacen bien.",
            bg=BRAND["forest"],
            fg=BRAND["honey"],
            font=("Helvetica", 11, "italic"),
        ).pack(anchor="w", pady=(3, 0))
        tk.Frame(brand_text, bg=BRAND["terracotta"], height=3, width=64).pack(
            anchor="w", pady=(9, 0)
        )

        header_meta = tk.Frame(header_inner, bg=BRAND["forest"])
        header_meta.pack(side="right", anchor="ne", pady=(8, 0))
        tk.Label(
            header_meta,
            text="TALLER DE CATÁLOGOS",
            bg="#28583A",
            fg="#F8E5B8",
            font=("Helvetica", 8, "bold"),
            padx=12,
            pady=7,
        ).pack(anchor="e")
        tk.Label(
            header_meta,
            text=f"Versión {__version__}",
            bg=BRAND["forest"],
            fg="#D9E4D6",
            font=("Helvetica", 9),
        ).pack(anchor="e", pady=(7, 0))

        content = ttk.Frame(outer, style="App.TFrame", padding=(24, 18, 24, 14))
        content.pack(fill="both", expand=True)
        content.columnconfigure(0, weight=1, uniform="cards")
        content.columnconfigure(1, weight=1, uniform="cards")
        content.rowconfigure(3, weight=1)

        intro = ttk.Frame(content, style="App.TFrame")
        intro.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 13))
        ttk.Label(
            intro,
            text="De tus productos a un catálogo listo para compartir.",
            style="App.TLabel",
            font=("Helvetica", 13, "bold"),
            foreground=BRAND["forest"],
        ).pack(anchor="w")
        ttk.Label(
            intro,
            text="Prepará la planilla, vinculá las fotos y elegí cómo presentar tu selección.",
            style="App.TLabel",
            foreground=BRAND["muted"],
            font=("Helvetica", 9),
        ).pack(anchor="w", pady=(3, 0))

        source_box = ttk.LabelFrame(
            content, text="01  ·  PLANILLA DE PRODUCTOS", style="Card.TLabelframe", padding=14
        )
        source_box.grid(row=1, column=0, sticky="nsew", padx=(0, 8), pady=(0, 12))
        self.source_label = ttk.Label(
            source_box,
            text="Todavía no seleccionaste una planilla.",
            wraplength=360,
            style="Card.TLabel",
        )
        self.source_label.pack(anchor="w", fill="x", pady=(0, 10))
        self.source_btn = ttk.Button(
            source_box,
            text="Elegir Excel o CSV",
            command=self._choose_source,
            style="Secondary.TButton",
        )
        self.source_btn.pack(anchor="w")

        images_box = ttk.LabelFrame(
            content, text="02  ·  FOTOGRAFÍAS", style="Card.TLabelframe", padding=14
        )
        images_box.grid(row=1, column=1, sticky="nsew", padx=(8, 0), pady=(0, 12))
        self.images_label = ttk.Label(
            images_box,
            text=str(self.images_path),
            wraplength=360,
            style="Muted.TLabel",
        )
        self.images_label.pack(anchor="w", fill="x", pady=(0, 10))
        self.images_btn = ttk.Button(
            images_box,
            text="Elegir carpeta de fotos",
            command=self._choose_images,
            style="Secondary.TButton",
        )
        self.images_btn.pack(anchor="w")

        options = ttk.LabelFrame(
            content, text="03  ·  CONFIGURACIÓN DEL CATÁLOGO",
            style="Card.TLabelframe", padding=14
        )
        options.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(0, 12))
        option_row = ttk.Frame(options, style="Card.TFrame")
        option_row.pack(fill="x")
        profile_group = ttk.Frame(option_row, style="Card.TFrame")
        profile_group.pack(side="left", anchor="w")
        ttk.Label(profile_group, text="PERFIL COMERCIAL", style="Eyebrow.TLabel").pack(anchor="w")
        default_profile = self.settings["catalog"].get("default_profile", "interno")
        profile_labels = {
            "interno": "Interno De La Buena",
            "publico": "Público",
            "comercios": "Comercios",
        }
        self.profile = tk.StringVar(
            value=profile_labels.get(default_profile, "Interno De La Buena")
        )
        self.profile_combo = ttk.Combobox(
            profile_group,
            textvariable=self.profile,
            values=("Interno De La Buena", "Público", "Comercios"),
            state="readonly",
            width=23,
        )
        self.profile_combo.pack(anchor="w", pady=(5, 0))
        self.profile_combo.bind("<<ComboboxSelected>>", self._profile_changed)

        format_group = ttk.Frame(option_row, style="Card.TFrame")
        format_group.pack(side="left", padx=(34, 0), anchor="w")
        ttk.Label(format_group, text="FORMATOS PDF", style="Eyebrow.TLabel").pack(anchor="w")
        format_checks = ttk.Frame(format_group, style="Card.TFrame")
        format_checks.pack(anchor="w", pady=(7, 0))
        self.include_portrait = tk.BooleanVar(
            value=self.settings["catalog"].get("portrait", True)
        )
        self.include_landscape = tk.BooleanVar(
            value=self.settings["catalog"].get("landscape", True)
        )
        self.portrait_check = ttk.Checkbutton(
            format_checks, text="Vertical", variable=self.include_portrait
        )
        self.portrait_check.pack(side="left", padx=(0, 12))
        self.landscape_check = ttk.Checkbutton(
            format_checks, text="Horizontal", variable=self.include_landscape
        )
        self.landscape_check.pack(side="left")

        output_row = ttk.Frame(options, style="Card.TFrame")
        output_row.pack(fill="x", pady=(14, 0))
        output_copy = ttk.Frame(output_row, style="Card.TFrame")
        output_copy.pack(side="left", fill="x", expand=True)
        ttk.Label(output_copy, text="CARPETA DE SALIDA", style="Eyebrow.TLabel").pack(anchor="w")
        self.output_label = ttk.Label(
            output_copy,
            text=f"Destino: {self.output_path}",
            wraplength=620,
            style="Muted.TLabel",
        )
        self.output_label.pack(anchor="w", pady=(4, 0))
        self.output_btn = ttk.Button(
            output_row,
            text="Cambiar carpeta",
            command=self._choose_output,
            style="Secondary.TButton",
        )
        self.output_btn.pack(side="right", padx=(12, 0), anchor="center")

        actions = ttk.Frame(content, style="App.TFrame")
        actions.grid(row=3, column=0, columnspan=2, sticky="new", pady=(1, 12))
        self.validate_btn = ttk.Button(
            actions,
            text="Validar planilla",
            command=self._validate,
            style="Primary.TButton",
        )
        self.validate_btn.pack(side="left")
        self.preview_btn = ttk.Button(
            actions,
            text="Previsualizar PDF",
            command=self._preview,
            state="disabled",
            style="Secondary.TButton",
        )
        self.preview_btn.pack(side="left", padx=(9, 0))
        self.generate_btn = ttk.Button(
            actions,
            text="Generar catálogo",
            command=self._generate,
            style="Gold.TButton",
            state="disabled",
        )
        self.generate_btn.pack(side="left", padx=(9, 0))
        self.history_btn = ttk.Button(
            actions,
            text="Historial",
            command=self._show_history,
            style="Secondary.TButton",
        )
        self.history_btn.pack(side="right", padx=(8, 0))
        self.progress = ttk.Progressbar(
            actions, mode="indeterminate", length=130, style="Horizontal.TProgressbar"
        )
        self.progress.pack(side="right", padx=(8, 4), pady=9)

        report_box = ttk.LabelFrame(
            content, text="ESTADO DEL PROCESO", style="Card.TLabelframe", padding=10
        )
        report_box.grid(row=4, column=0, columnspan=2, sticky="nsew")
        content.rowconfigure(4, weight=1)
        report_body = tk.Frame(
            report_box,
            bg="#FBFAF5",
            highlightbackground=BRAND["border"],
            highlightthickness=1,
        )
        report_body.pack(fill="both", expand=True)
        self.report = tk.Text(
            report_body,
            height=8,
            wrap="word",
            font=("Helvetica", 9),
            relief="flat",
            borderwidth=0,
            padx=13,
            pady=11,
            bg="#FBFAF5",
            fg=BRAND["ink"],
            insertbackground=BRAND["forest"],
            selectbackground="#DCE6D8",
            selectforeground=BRAND["forest_deep"],
        )
        report_scroll = ttk.Scrollbar(
            report_body, orient="vertical", command=self.report.yview
        )
        self.report.configure(yscrollcommand=report_scroll.set)
        self.report.pack(side="left", fill="both", expand=True)
        report_scroll.pack(side="right", fill="y")
        self.report.insert(
            "1.0",
            "Tu espacio de trabajo está listo.\n\n"
            "1. Elegí la planilla de productos y la carpeta de fotografías.\n"
            "2. Seleccioná el perfil comercial y los formatos PDF.\n"
            "3. Validá la información antes de previsualizar o generar.\n\n"
            "El perfil Interno conserva Compra, Venta sugerida y Margen declarado. "
            "Los perfiles Público y Comercios separan la información que se puede compartir.",
        )
        self.report.configure(state="disabled")

        footer = tk.Frame(content, bg=BRAND["paper"])
        footer.grid(row=5, column=0, columnspan=2, sticky="ew", pady=(10, 0))
        tk.Label(
            footer,
            text="●",
            bg=BRAND["paper"],
            fg=BRAND["leaf"],
            font=("Helvetica", 9, "bold"),
        ).pack(side="left")
        tk.Label(
            footer,
            text="  Procesamiento local · Tus planillas, fotos y catálogos permanecen en esta computadora.",
            bg=BRAND["paper"],
            fg=BRAND["muted"],
            font=("Helvetica", 8),
        ).pack(side="left")
        tk.Label(
            footer,
            text="DE LA BUENA",
            bg=BRAND["paper"],
            fg=BRAND["forest"],
            font=("Helvetica", 8, "bold"),
        ).pack(side="right")

    def _show_history(self) -> None:
        try:
            rows = recent_generations()
        except Exception as exc:
            messagebox.showerror("No se pudo abrir el historial", str(exc), parent=self)
            return
        window = tk.Toplevel(self)
        window.title("Historial de catálogos")
        window.geometry("760x360")
        window.transient(self)
        frame = ttk.Frame(window, padding=12)
        frame.pack(fill="both", expand=True)
        columns = ("created", "source", "products", "profile")
        tree = ttk.Treeview(frame, columns=columns, show="headings", height=10)
        tree.heading("created", text="Fecha")
        tree.heading("source", text="Planilla")
        tree.heading("products", text="Productos")
        tree.heading("profile", text="Perfil")
        tree.column("created", width=155, anchor="w")
        tree.column("source", width=290, anchor="w")
        tree.column("products", width=80, anchor="center")
        tree.column("profile", width=90, anchor="center")
        tree.pack(fill="both", expand=True)
        output_by_item = {}
        for index, (created, source, products, profile, output) in enumerate(rows):
            profile_label = {"interno": "Interno", "publico": "Público", "comercios": "Comercios"}.get(profile, profile)
            item = tree.insert("", "end", iid=str(index), values=(created.replace("T", " "), source, products, profile_label))
            output_by_item[item] = Path(output)
        if not rows:
            ttk.Label(frame, text="Todavía no hay catálogos generados en este equipo.").pack(anchor="w", pady=8)

        def open_selected(_event=None):
            selection = tree.selection()
            if not selection:
                return
            folder = output_by_item.get(selection[0])
            if not folder or not folder.exists():
                messagebox.showwarning("Carpeta no encontrada", "La carpeta de esta generación ya no existe.", parent=window)
                return
            self._open_path(folder)

        tree.bind("<Double-1>", open_selected)
        ttk.Button(frame, text="Abrir carpeta seleccionada", command=open_selected).pack(anchor="e", pady=(10, 0))

    def _set_busy(self, busy: bool) -> None:
        """Evita que cambien los archivos o las opciones mientras un trabajo usa una copia de ellos."""
        self.busy = busy
        state = "disabled" if busy else "normal"
        for widget in (
            self.source_btn, self.images_btn, self.output_btn, self.history_btn,
            self.portrait_check, self.landscape_check, self.validate_btn,
        ):
            widget.configure(state=state)
        self.profile_combo.configure(state="disabled" if busy else "readonly")

    def _open_path(self, path: Path) -> None:
        """Abre una carpeta o archivo con la aplicación predeterminada del sistema."""
        try:
            if sys.platform == "darwin":
                subprocess.Popen(["open", str(path)])
            elif os.name == "nt":
                os.startfile(str(path))  # type: ignore[attr-defined]
            else:
                subprocess.Popen(["xdg-open", str(path)])
        except OSError as exc:
            messagebox.showwarning(
                "No se pudo abrir automáticamente",
                f"El archivo se generó correctamente, pero el sistema no pudo abrirlo.\n\n{path}\n\nDetalle: {exc}",
                parent=self,
            )

    def _profile_code(self) -> str:
        return {
            "Interno De La Buena": "interno",
            "Público": "publico",
            "Comercios": "comercios",
        }.get(self.profile.get(), "interno")

    def _profile_changed(self, _event=None) -> None:
        # Cambiar el perfil exige volver a validar las reglas de precios.
        self.result = None
        self.settings.setdefault("catalog", {})["default_profile"] = self._profile_code()
        save_settings(self.settings)
        self.generate_btn.configure(state="disabled")
        self.preview_btn.configure(state="disabled")
        self._set_report("Cambió el perfil comercial. Volvé a validar la planilla para comprobar sus precios.")

    def _choose_source(self) -> None:
        path = filedialog.askopenfilename(title="Seleccionar lista de productos", filetypes=[("Excel y CSV", "*.xlsx *.xlsm *.csv"), ("Todos los archivos", "*.*")])
        if path:
            self.source_path = Path(path)
            # El generador original esperaba una carpeta Fotos junto a sus archivos.
            # La aplicación conserva ese flujo por defecto, pero respeta cualquier
            # carpeta que la persona haya elegido manualmente.
            if self.images_path_auto:
                self.images_path = resolve_images_folder(
                    self.source_path, user_data_dir() / "Fotos"
                )
                self.images_label.configure(text=str(self.images_path))
            self.result = None
            self.source_label.configure(text=str(self.source_path))
            self.generate_btn.configure(state="disabled")
            self.preview_btn.configure(state="disabled")
            self._set_report("Archivo seleccionado. Validá la planilla antes de generar.")

    def _choose_images(self) -> None:
        path = filedialog.askdirectory(title="Seleccionar carpeta de imágenes", initialdir=str(self.images_path.parent if self.images_path.parent.exists() else Path.home()))
        if path:
            self.images_path = Path(path)
            self.images_path_auto = False
            self.result = None
            self.generate_btn.configure(state="disabled")
            self.preview_btn.configure(state="disabled")
            self.settings.setdefault("paths", {})["images"] = str(self.images_path)
            save_settings(self.settings)
            self.images_label.configure(text=str(self.images_path))
            self._set_report("Cambió la carpeta de imágenes. Volvé a validar la planilla antes de generar el catálogo.")

    def _choose_output(self) -> None:
        path = filedialog.askdirectory(title="Seleccionar carpeta de salida", initialdir=str(self.output_path if self.output_path.exists() else Path.home()))
        if path:
            self.output_path = Path(path)
            self.settings.setdefault("paths", {})["output"] = str(self.output_path)
            save_settings(self.settings)
            self.output_label.configure(text=f"Destino: {self.output_path}")

    def _set_report(self, text: str) -> None:
        self.report.configure(state="normal")
        self.report.delete("1.0", "end")
        self.report.insert("1.0", text)
        self.report.configure(state="disabled")

    def _validate(self) -> None:
        if not self.source_path:
            messagebox.showinfo("Seleccionar archivo", "Primero seleccioná una lista de productos.")
            return
        self.result = None
        self.progress.start(10)
        self._set_busy(True)
        self.generate_btn.configure(state="disabled")
        self.preview_btn.configure(state="disabled")
        self.events.put(("validate_start", None))

        source_path = self.source_path
        images_path = self.images_path
        active_profile = self._profile_code()
        def worker():
            try:
                result = load_and_validate(source_path, images_path)
                result.issues.extend(validate_profile(result, active_profile))
                self.events.put(("validate_done", result))
            except Exception as exc:
                self.events.put(("error", str(exc)))
        threading.Thread(target=worker, daemon=True).start()

    def _preview(self) -> None:
        if not self.result or not self.result.can_generate:
            messagebox.showinfo("Validación requerida", "Primero validá la planilla y corregí los errores.")
            return
        if not (self.include_portrait.get() or self.include_landscape.get()):
            messagebox.showwarning("Formato requerido", "Seleccioná al menos un formato PDF.")
            return
        orientation = "vertical" if self.include_portrait.get() else "horizontal"
        profile = self._profile_code()
        settings = self.settings.copy()
        result = self.result
        images_path = self.images_path
        preview_root = user_data_dir() / "Previews"
        preview_root.mkdir(parents=True, exist_ok=True)
        preview_stamp = __import__("datetime").datetime.now().astimezone().strftime("%Y%m%d_%H%M%S_%f")
        output = preview_root / f"previsualizacion_{orientation}_{preview_stamp}.pdf"
        self._set_busy(True)
        self.preview_btn.configure(state="disabled")
        self.generate_btn.configure(state="disabled")
        self.progress.start(10)
        self.events.put(("status", "Preparando previsualización PDF…"))

        def worker():
            try:
                generate_pdf(result, settings, output, orientation=orientation, profile=profile, image_dir=images_path)
                self.events.put(("preview_done", output))
            except Exception as exc:
                self.events.put(("error", str(exc)))
        threading.Thread(target=worker, daemon=True).start()

    def _generate(self) -> None:
        if not self.source_path:
            return
        if not self.result or not self.result.can_generate:
            messagebox.showinfo("Validación requerida", "Primero validá la planilla y corregí los errores.")
            return
        if not (self.include_portrait.get() or self.include_landscape.get()):
            messagebox.showwarning("Formato requerido", "Seleccioná al menos un formato PDF.")
            return
        excluded_rows: dict[int, list[str]] = {}
        for issue in self.result.excluded:
            excluded_rows.setdefault(issue.row_number, []).append(f"{issue.field}: {issue.message}")
        if excluded_rows:
            details = [
                f"Fila {row}: " + " / ".join(messages)
                for row, messages in sorted(excluded_rows.items())
            ]
            visible_details = details[:8]
            if len(details) > 8:
                visible_details.append(f"… y {len(details) - 8} fila(s) más.")
            confirmed = messagebox.askyesno(
                "Confirmar filas excluidas",
                f"Se excluirán {len(excluded_rows)} fila(s) de la planilla. "
                "Los demás productos válidos sí se incluirán.\n\n"
                + "\n".join(visible_details)
                + "\n\n¿Confirmás la generación con estas exclusiones?",
                icon="warning",
            )
            if not confirmed:
                self._set_report("Generación cancelada. No se creó ningún catálogo.")
                return

        self.settings["catalog"]["portrait"] = self.include_portrait.get()
        self.settings["catalog"]["landscape"] = self.include_landscape.get()
        save_settings(self.settings)
        source_path = self.source_path
        images_path = self.images_path
        output_path = self.output_path
        settings = self.settings.copy()
        profile = self._profile_code()
        self._set_busy(True)
        self.preview_btn.configure(state="disabled")
        self.generate_btn.configure(state="disabled")
        self.progress.start(10)
        self.events.put(("status", "Preparando la generación…"))

        def worker():
            try:
                output = generate_catalogs(source_path, images_path, output_path,
                                           settings, profile,
                                           on_progress=lambda message: self.events.put(("status", message)),
                                           confirm_exclusions=True)
                self.events.put(("generate_done", output))
            except Exception as exc:
                self.events.put(("error", str(exc)))
        threading.Thread(target=worker, daemon=True).start()

    def _drain_events(self) -> None:
        try:
            while True:
                event, payload = self.events.get_nowait()
                if event == "validate_start":
                    self._set_report("Leyendo y validando la planilla…")
                elif event == "validate_done":
                    self.result = payload
                    self.progress.stop()
                    self._set_busy(False)
                    excluded_rows = len({issue.row_number for issue in payload.excluded if issue.row_number > 0})
                    lines = [
                        f"Productos listos: {len(payload.products)}",
                        f"Filas excluidas: {excluded_rows}",
                        f"Errores: {len(payload.errors)}",
                        f"Advertencias: {len(payload.warnings)}",
                        "",
                    ]
                    for issue in payload.errors + payload.warnings + payload.excluded:
                        label = "EXCLUIDA" if issue.severity == "excluded" else issue.severity.upper()
                        lines.append(f"[{label}] Fila {issue.row_number} · {issue.field}: {issue.message}")
                    if not payload.issues:
                        lines.append("La planilla pasó las validaciones.")
                    self._set_report("\n".join(lines))
                    self.generate_btn.configure(state="normal" if payload.can_generate else "disabled")
                    self.preview_btn.configure(state="normal" if payload.can_generate else "disabled")
                elif event == "status":
                    self._set_report(str(payload))
                elif event == "preview_done":
                    self.progress.stop()
                    self._set_busy(False)
                    can_generate = bool(self.result and self.result.can_generate)
                    self.preview_btn.configure(state="normal" if can_generate else "disabled")
                    self.generate_btn.configure(state="normal" if can_generate else "disabled")
                    self._set_report(f"Previsualización lista:\n{payload}\n\nRevisá el PDF. La generación definitiva todavía no se realizó.")
                    self._open_path(Path(payload))
                elif event == "generate_done":
                    self.progress.stop()
                    self._set_busy(False)
                    can_generate = bool(self.result and self.result.can_generate)
                    self.generate_btn.configure(state="normal" if can_generate else "disabled")
                    self.preview_btn.configure(state="normal" if can_generate else "disabled")
                    self._set_report(f"Catálogo generado correctamente.\n\nCarpeta de salida:\n{payload}")
                    if messagebox.askyesno("Catálogo generado", f"Se generaron los archivos en:\n{payload}\n\n¿Querés abrir la carpeta?"):
                        self._open_path(Path(payload))
                elif event == "error":
                    self.progress.stop()
                    self._set_busy(False)
                    self.generate_btn.configure(state="normal" if self.result and self.result.can_generate else "disabled")
                    self.preview_btn.configure(state="normal" if self.result and self.result.can_generate else "disabled")
                    messagebox.showerror("No se pudo completar", str(payload))
                    self._set_report(str(payload))
        except queue.Empty:
            pass
        self.after(150, self._drain_events)


def main() -> None:
    # Debe aplicarse antes de crear la primera ventana para respetar el
    # escalado de Windows en monitores con diferentes factores DPI.
    enable_windows_dpi_awareness()
    app = CatalogApp()
    app.mainloop()
