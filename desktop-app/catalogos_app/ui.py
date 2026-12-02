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


class CatalogApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title(f"De La Buena · Generador de Catálogos {__version__}")
        self.geometry("820x650")
        self.minsize(720, 560)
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
        self.configure(bg="#f4f6f3")
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Title.TLabel", font=("Helvetica", 21, "bold"), foreground="#1e4a2e")
        style.configure("Section.TLabelframe.Label", font=("Helvetica", 11, "bold"), foreground="#1e4a2e")
        style.configure("Primary.TButton", font=("Helvetica", 10, "bold"), padding=8)

        outer = ttk.Frame(self, padding=22)
        outer.pack(fill="both", expand=True)
        ttk.Label(outer, text="Generador de catálogos", style="Title.TLabel").pack(anchor="w")
        business = self.settings["business"]
        ttk.Label(outer, text=f"{business['name']}  ·  {business.get('tagline', '')}").pack(anchor="w", pady=(2, 18))

        source_box = ttk.LabelFrame(outer, text="1. Lista de productos", padding=14, style="Section.TLabelframe")
        source_box.pack(fill="x", pady=(0, 12))
        self.source_label = ttk.Label(source_box, text="Todavía no seleccionaste una planilla.", wraplength=660)
        self.source_label.pack(anchor="w", pady=(0, 8))
        self.source_btn = ttk.Button(source_box, text="Seleccionar Excel o CSV…", command=self._choose_source)
        self.source_btn.pack(anchor="w")

        images_box = ttk.LabelFrame(outer, text="2. Imágenes", padding=14, style="Section.TLabelframe")
        images_box.pack(fill="x", pady=(0, 12))
        self.images_label = ttk.Label(images_box, text=str(self.images_path), wraplength=660)
        self.images_label.pack(anchor="w", pady=(0, 8))
        self.images_btn = ttk.Button(images_box, text="Seleccionar carpeta de imágenes…", command=self._choose_images)
        self.images_btn.pack(anchor="w")

        options = ttk.LabelFrame(outer, text="3. Opciones del catálogo", padding=14, style="Section.TLabelframe")
        options.pack(fill="x", pady=(0, 12))
        row = ttk.Frame(options)
        row.pack(fill="x")
        ttk.Label(row, text="Perfil:").pack(side="left")
        default_profile = self.settings["catalog"].get("default_profile", "interno")
        profile_labels = {
            "interno": "Interno De La Buena",
            "publico": "Público",
            "comercios": "Comercios",
        }
        self.profile = tk.StringVar(value=profile_labels.get(default_profile, "Interno De La Buena"))
        self.profile_combo = ttk.Combobox(
            row, textvariable=self.profile,
            values=("Interno De La Buena", "Público", "Comercios"),
            state="readonly", width=22,
        )
        self.profile_combo.pack(side="left", padx=(8, 20))
        self.profile_combo.bind("<<ComboboxSelected>>", self._profile_changed)
        self.include_portrait = tk.BooleanVar(value=self.settings["catalog"].get("portrait", True))
        self.include_landscape = tk.BooleanVar(value=self.settings["catalog"].get("landscape", True))
        self.portrait_check = ttk.Checkbutton(row, text="PDF vertical", variable=self.include_portrait)
        self.portrait_check.pack(side="left", padx=6)
        self.landscape_check = ttk.Checkbutton(row, text="PDF horizontal", variable=self.include_landscape)
        self.landscape_check.pack(side="left", padx=6)
        self.output_label = ttk.Label(options, text=f"Destino: {self.output_path}", wraplength=660)
        self.output_label.pack(anchor="w", pady=(10, 7))
        self.output_btn = ttk.Button(options, text="Cambiar carpeta de salida…", command=self._choose_output)
        self.output_btn.pack(anchor="w")

        actions = ttk.Frame(outer)
        actions.pack(fill="x", pady=(4, 12))
        self.validate_btn = ttk.Button(actions, text="Validar planilla", command=self._validate, style="Primary.TButton")
        self.validate_btn.pack(side="left")
        self.preview_btn = ttk.Button(actions, text="Previsualizar PDF", command=self._preview, state="disabled")
        self.preview_btn.pack(side="left", padx=10)
        self.generate_btn = ttk.Button(actions, text="Generar catálogo", command=self._generate, style="Primary.TButton", state="disabled")
        self.generate_btn.pack(side="left")
        self.history_btn = ttk.Button(actions, text="Historial", command=self._show_history)
        self.history_btn.pack(side="right", padx=(8, 0))
        self.progress = ttk.Progressbar(actions, mode="indeterminate", length=150)
        self.progress.pack(side="right", padx=4)

        report_box = ttk.LabelFrame(outer, text="Resultado de validación", padding=10, style="Section.TLabelframe")
        report_box.pack(fill="both", expand=True)
        report_body = ttk.Frame(report_box)
        report_body.pack(fill="both", expand=True)
        self.report = tk.Text(report_body, height=9, wrap="word", font=("TkFixedFont", 9), relief="flat", bg="#fbfcfa")
        report_scroll = ttk.Scrollbar(report_body, orient="vertical", command=self.report.yview)
        self.report.configure(yscrollcommand=report_scroll.set)
        self.report.pack(side="left", fill="both", expand=True)
        report_scroll.pack(side="right", fill="y")
        self.report.insert(
            "1.0",
            "Seleccioná la lista de productos y presioná ‘Validar planilla’.\n\n"
            "El perfil Interno De La Buena conserva Compra, Venta sugerida y Margen declarado. "
            "Los perfiles Público y Comercios separan la información que se puede compartir.\n\n"
            "Los sellos mantienen por defecto las reglas históricas del catálogo original. "
            "Se puede configurar el modo explícito en settings.json para no inferir atributos."
        )
        self.report.configure(state="disabled")
        ttk.Label(outer, text="Aplicación local · Los archivos y catálogos permanecen en esta computadora.", foreground="#667066").pack(anchor="w", pady=(10, 0))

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
