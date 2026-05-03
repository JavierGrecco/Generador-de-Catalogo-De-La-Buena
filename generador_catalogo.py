#!/usr/bin/env python3
"""
Módulo generador de catálogos de producto en formato PDF.
Procesa archivos Excel o CSV con listas de productos y genera un catálogo
profesional con dos versiones: orientación vertical (móvil) y horizontal (tablet).

Dependencias:
    - pandas
    - reportlab
    - Pillow (PIL)
    - openpyxl (implícita para lectura de .xlsx)

Uso:
    python generador_catalogo.py [archivo_datos.xlsx]

Si no se especifica archivo, se detecta automáticamente el primer .xlsx o .csv
disponible en el directorio de trabajo.
"""

import glob
import os
import re
import sys
import unicodedata
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Flowable,
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

# ---------------------------------------------------------------------------
# Configuración global
# ---------------------------------------------------------------------------

# Directorio donde se almacenan las imágenes de productos, logos y sellos
DIRECTORIO_IMAGENES: str = "Fotos"

# Nombre del archivo opcional con descripciones textuales por categoría
ARCHIVO_DESCRIPCIONES: str = "descripciones_categorias.txt"

# Archivos de salida
PDF_VERTICAL: str = "catalogo_vertical.pdf"
PDF_HORIZONTAL: str = "catalogo_horizontal.pdf"
CSV_COMPLETO: str = "catalogo_completo.csv"

# Eslogan comercial que aparece en la portada del catálogo
ESLOGAN: str = "Sabores que hacen bien."

# Categorías consideradas automáticamente veganas (sin necesidad de mención explícita)
CATEGORIAS_VEGANAS_POR_DEFECTO: Tuple[str, ...] = (
    "JUGO CLASICOS",
    "JUGO BLEND",
    "JUGO KID",
    "JUGO ORGANICO",
    "YERBA MATE",
    "TE EN HEBRAS",
    "VINOS ORGANICOS",
)

# Identidad corporativa
NOMBRE_NEGOCIO: str = "De La Buena"

# ---------------------------------------------------------------------------
# Paleta de colores corporativa
# ---------------------------------------------------------------------------

VERDE_CORPORATIVO: colors.HexColor = colors.HexColor("#1e4a2e")
DORADO: colors.HexColor = colors.HexColor("#d4a373")
FONDO_FICHA: colors.HexColor = colors.HexColor("#fafbf9")
BLANCO: colors.HexColor = colors.white
GRIS_SUBTEXTO: colors.HexColor = colors.HexColor("#555555")
GRIS_BLOQUE_PRECIOS: colors.HexColor = colors.HexColor("#e6e9e6")

# Paleta de colores para las portadas de categoría (14 tonos rotativos)
PALETA_CATEGORIAS: Tuple[Tuple[str, str], ...] = (
    ("Verde hoja", "#2d6a4f"),
    ("Naranja", "#d97706"),
    ("Lima", "#65a30d"),
    ("Chocolate", "#78350f"),
    ("Mostaza", "#a16207"),
    ("Yerba", "#14532d"),
    ("Té", "#7c3aed"),
    ("Rojo frutal", "#b91c1c"),
    ("Burdeos", "#9b2226"),
    ("Azul profundo", "#1e3a8a"),
    ("Turquesa", "#0e7490"),
    ("Rosa", "#be185d"),
    ("Gris pizarra", "#475569"),
    ("Ámbar", "#b45309"),
)

# ---------------------------------------------------------------------------
# Tipografía personalizada (opcional)
# ---------------------------------------------------------------------------

def _registrar_fuente_personalizada() -> str:
    """
    Intenta cargar una fuente TrueType desde el directorio 'fonts'.
    Si no existe, utiliza Helvetica como tipografía de respaldo.
    """
    ruta_fuente: str = os.path.join(
        os.path.dirname(__file__), "fonts", "Montserrat-Regular.ttf"
    )
    if os.path.exists(ruta_fuente):
        pdfmetrics.registerFont(TTFont("FuentePersonalizada", ruta_fuente))
        return "FuentePersonalizada"
    return "Helvetica"


FUENTE: str = _registrar_fuente_personalizada()

# ---------------------------------------------------------------------------
# Utilidades de texto e imágenes
# ---------------------------------------------------------------------------

def convertir_title_case(texto: str) -> str:
    """
    Convierte una cadena a formato 'Title Case':
    primera letra de cada palabra en mayúscula, resto en minúscula.
    """
    if not texto or not isinstance(texto, str):
        return texto
    palabras: List[str] = texto.strip().split()
    resultado: List[str] = [
        palabra[0].upper() + palabra[1:].lower() if palabra else ""
        for palabra in palabras
    ]
    return " ".join(resultado)


def eliminar_tildes(texto: str) -> str:
    """Normaliza una cadena reemplazando caracteres acentuados por su equivalente ASCII."""
    return (
        unicodedata.normalize("NFKD", texto)
        .encode("ascii", "ignore")
        .decode("utf-8")
    )


def buscar_archivo_imagen(nombre_base: str, directorio: str) -> Optional[str]:
    """
    Busca un archivo de imagen cuyo nombre coincida con 'nombre_base',
    sin importar la extensión (.jpg, .png, .webp, etc.).
    Retorna la ruta completa del primer archivo encontrado o None.
    """
    if pd.isna(nombre_base) or str(nombre_base).strip() == "":
        return None
    base: str = str(nombre_base).strip()
    patron: str = os.path.join(directorio, f"{base}.*")
    coincidencias: List[str] = glob.glob(patron)
    return coincidencias[0] if coincidencias else None


def normalizar_nombre_categoria(nombre: str) -> str:
    """Convierte el nombre de una categoría en una versión apta para nombres de archivo."""
    texto_ascii: str = (
        unicodedata.normalize("NFKD", nombre)
        .encode("ascii", "ignore")
        .decode("ascii")
    )
    return re.sub(r"[^a-zA-Z0-9]+", "_", texto_ascii).strip("_").upper()


def redimensionar_imagen(
    ruta: str, ancho_max: float, alto_max: float
) -> Tuple[float, float]:
    """
    Calcula el tamaño proporcional de una imagen para que
    encaje dentro de los límites indicados sin deformarse.
    """
    try:
        with PILImage.open(ruta) as img:
            ancho_orig, alto_orig = img.size
        if ancho_orig == 0 or alto_orig == 0:
            return ancho_max, alto_max
        factor: float = min(ancho_max / ancho_orig, alto_max / alto_orig, 1.0)
        return ancho_orig * factor, alto_orig * factor
    except Exception:
        return ancho_max, alto_max

# ---------------------------------------------------------------------------
# Detección de sellos (orgánico, sin gluten, vegano...)
# ---------------------------------------------------------------------------

def obtener_sellos_aplicables(
    nombre_producto: str, descripcion: str = "", categoria: str = ""
) -> List[str]:
    """
    Determina qué sellos (iconos) corresponden a un producto
    según su nombre, descripción y categoría.

    Estrategia:
        - Se eliminan tildes y se convierte todo a mayúsculas.
        - Para 'orgánico' y 'vegano' se utilizan expresiones regulares
          que soportan variantes de género y número.
        - Las frases exactas ('SIN GLUTEN', 'SIN TACC', etc.) se buscan literalmente.
        - Si la categoría pertenece a la lista de veganas automáticas,
          se añade el sello vegano aunque no aparezca en la descripción.
        - Se evitan duplicados mediante un conjunto de rutas ya agregadas.
    """
    sellos_encontrados: List[str] = []
    rutas_agregadas: set = set()

    texto_completo: str = f"{nombre_producto} {descripcion}"
    texto_normalizado: str = eliminar_tildes(texto_completo).upper()

    # --- Orgánico/a/os/as ---
    if re.search(r"\bORGANIC[OA]S?\b", texto_normalizado) or re.search(
        r"\bORG\.", texto_normalizado
    ):
        ruta: Optional[str] = buscar_archivo_imagen(
            "sello_organico", DIRECTORIO_IMAGENES
        )
        if ruta and ruta not in rutas_agregadas:
            sellos_encontrados.append(ruta)
            rutas_agregadas.add(ruta)

    # --- Vegano/a/os/as ---
    if re.search(r"\bVEGAN[OA]S?\b", texto_normalizado):
        ruta = buscar_archivo_imagen("sello_vegano", DIRECTORIO_IMAGENES)
        if ruta and ruta not in rutas_agregadas:
            sellos_encontrados.append(ruta)
            rutas_agregadas.add(ruta)

    # --- Frases exactas ---
    frases_exactas: Dict[str, str] = {
        "SIN GLUTEN": "sello_singluten",
        "SIN TACC": "sello_singluten",
        "APTO CELIACOS": "sello_singluten",
    }
    for frase, nombre_archivo in frases_exactas.items():
        if eliminar_tildes(frase).upper() in texto_normalizado:
            ruta = buscar_archivo_imagen(nombre_archivo, DIRECTORIO_IMAGENES)
            if ruta and ruta not in rutas_agregadas:
                sellos_encontrados.append(ruta)
                rutas_agregadas.add(ruta)

    # --- Vegano automático por categoría ---
    if categoria.upper() in (c.upper() for c in CATEGORIAS_VEGANAS_POR_DEFECTO):
        ruta_vegano: Optional[str] = buscar_archivo_imagen(
            "sello_vegano", DIRECTORIO_IMAGENES
        )
        if ruta_vegano and ruta_vegano not in rutas_agregadas:
            sellos_encontrados.append(ruta_vegano)
            rutas_agregadas.add(ruta_vegano)

    return sellos_encontrados

# ---------------------------------------------------------------------------
# Procesamiento de datos del Excel / CSV
# ---------------------------------------------------------------------------

def _evaluar_expresion_aritmetica(texto: str) -> Optional[float]:
    """
    Intenta evaluar una expresión matemática simple contenida en una celda,
    por ejemplo '=(2896*1.0911)+0.17'. Retorna el resultado numérico o None.
    """
    if not texto:
        return None
    texto = texto.strip()
    if texto.startswith("="):
        texto = texto[1:]
    texto = texto.replace(",", ".")
    if not re.match(r"^[\d\.\+\-\*\/\(\)\s]+$", texto):
        return None
    try:
        return float(eval(texto, {"__builtins__": {}}, {}))
    except Exception:
        return None


def formatear_precio(valor: Optional[float]) -> str:
    """Formatea un valor numérico como moneda, conservando decimales solo si son significativos."""
    if valor is None:
        return ""
    v: float = float(valor)
    if v == int(v):
        return f"${int(v):,}"
    return f"${v:,.2f}".rstrip("0").rstrip(".")


def _detectar_archivo_datos() -> str:
    """Localiza el archivo Excel o CSV que contiene los datos de productos."""
    if len(sys.argv) > 1 and os.path.exists(sys.argv[1]):
        print(f"✔ Usando archivo indicado: {sys.argv[1]}")
        return sys.argv[1]

    directorio: str = os.path.dirname(os.path.abspath(__file__))
    archivos: List[str] = glob.glob(os.path.join(directorio, "*.xlsx"))
    archivos += glob.glob(os.path.join(directorio, "*.csv"))
    excluir: set = {os.path.join(directorio, CSV_COMPLETO)}
    candidatos: List[str] = [a for a in archivos if a not in excluir]

    if not candidatos:
        print("✘ No se encontró ningún archivo de datos (.xlsx o .csv).")
        sys.exit(1)

    prioritarios: List[str] = [
        a
        for a in candidatos
        if re.search(r"lista|precios", os.path.basename(a).lower())
    ]
    elegido: str = prioritarios[0] if prioritarios else candidatos[0]

    if len(candidatos) > 1:
        print(f"ℹ Varios archivos encontrados, usando: {os.path.basename(elegido)}")
    else:
        print(f"✔ Archivo detectado: {os.path.basename(elegido)}")
    return elegido


def cargar_datos(ruta_archivo: str) -> pd.DataFrame:
    """Carga los datos de productos desde un archivo Excel o CSV en un DataFrame."""
    print(f"✔ Cargando datos desde: {ruta_archivo}")
    if ruta_archivo.endswith(".csv"):
        df: pd.DataFrame = pd.read_csv(ruta_archivo, dtype=str)
    else:
        df = pd.read_excel(ruta_archivo, dtype=str)
    df.columns = [c.strip().upper() for c in df.columns]
    return df


def procesar_datos(df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, colors.HexColor]]:
    """
    Limpia, valida y ordena el DataFrame de productos.
    Retorna el DataFrame procesado y un mapa de color por categoría.
    """
    columnas_obligatorias: List[str] = ["PRODUCTOS", "MARCAS", "PRECIO VTA SUGERIDO"]
    faltantes: List[str] = [
        c for c in columnas_obligatorias if c not in df.columns
    ]
    if faltantes:
        print(f"✘ Faltan columnas obligatorias: {', '.join(faltantes)}")
        sys.exit(1)

    # Conversión de columnas numéricas
    for col_dest, col_orig in [
        ("_PRECIO_COSTO", "PRECIO NEGOCIO"),
        ("_PRECIO_VENTA", "PRECIO VTA SUGERIDO"),
    ]:
        valores: List[Optional[float]] = []
        for i, fila in df.iterrows():
            val: Any = fila.get(col_orig, "")
            if pd.isna(val) or str(val).strip() == "":
                valores.append(None)
                continue
            texto: str = str(val).strip()
            try:
                valores.append(float(texto))
            except ValueError:
                res: Optional[float] = _evaluar_expresion_aritmetica(texto)
                if res is not None:
                    valores.append(res)
                else:
                    print(
                        f"⚠ Fila {i+2}: No se pudo interpretar '{col_orig}' = '{texto}'"
                    )
                    print(
                        "   → Convertí las fórmulas a valores (Copiar → Pegado especial → Valores)"
                    )
                    valores.append(None)
        df[col_dest] = valores

    # Columna de ganancia
    ganancias: List[Optional[float]] = []
    for val in df.get("GANANCIA", pd.Series()):
        if pd.isna(val) or str(val).strip() == "":
            ganancias.append(None)
        else:
            try:
                ganancias.append(float(str(val).replace(",", ".")))
            except ValueError:
                ganancias.append(None)
    df["_GANANCIA"] = ganancias

    # Filtrado de filas inválidas
    df = df[df["PRODUCTOS"].notna() & (df["PRODUCTOS"].str.strip() != "")]
    df = df[df["_PRECIO_VENTA"].notna()]

    # Normalización de categorías y marcas para ordenamiento
    df["_CATEGORIA"] = df["CATEGORIA"].fillna("Sin categoría").str.strip()
    df["_MARCA"] = df["MARCAS"].fillna("Marca desconocida").str.strip()
    df["_ORDEN_CAT"] = df["_CATEGORIA"].str.lower()
    df["_ORDEN_MARCA"] = df["_MARCA"].str.lower()
    df = df.sort_values(by=["_ORDEN_CAT", "_ORDEN_MARCA", "PRODUCTOS"])

    # Asignación de colores por categoría
    categorias_unicas: List[str] = df["_CATEGORIA"].unique().tolist()
    mapa_color: Dict[str, colors.HexColor] = {}
    for idx, cat in enumerate(categorias_unicas):
        hex_color: str = PALETA_CATEGORIAS[idx % len(PALETA_CATEGORIAS)][1]
        mapa_color[cat] = colors.HexColor(hex_color)
    df["_COLOR"] = df["_CATEGORIA"].map(mapa_color)

    print(f"✔ Se detectaron {len(categorias_unicas)} categorías:")
    for cat in categorias_unicas:
        print(f"   · {convertir_title_case(cat)}")
    return df, mapa_color

# ---------------------------------------------------------------------------
# Lectura de descripciones de categoría desde archivo de texto
# ---------------------------------------------------------------------------

def cargar_descripciones_categorias() -> Dict[str, str]:
    """
    Lee descripciones personalizadas por categoría desde un archivo de texto.
    Formato esperado (una línea por categoría):
        Categoria: Texto descriptivo que aparecerá debajo del título de la sección.
    """
    ruta: str = os.path.join(os.path.dirname(__file__), ARCHIVO_DESCRIPCIONES)
    textos: Dict[str, str] = {}
    if not os.path.exists(ruta):
        print(
            f"ℹ Archivo '{ARCHIVO_DESCRIPCIONES}' no encontrado. "
            "Las categorías no tendrán texto de presentación."
        )
        return textos

    with open(ruta, "r", encoding="utf-8") as archivo:
        for linea in archivo:
            linea = linea.strip()
            if not linea or ":" not in linea:
                continue
            partes: List[str] = linea.split(":", 1)
            categoria: str = partes[0].strip()
            descripcion: str = partes[1].strip()
            textos[categoria] = descripcion
    return textos

# ---------------------------------------------------------------------------
# Callbacks de ReportLab para portada y membrete
# ---------------------------------------------------------------------------

def _dibujar_portada(
    canvas: Any,
    doc: Any,
    fondo_path: Optional[str],
    logo_path: Optional[str],
    nombre: str,
    whatsapp_icon: Optional[str],
    instagram_icon: Optional[str],
) -> None:
    """
    Dibuja la portada del catálogo sobre el canvas de la primera página.
    Se adapta automáticamente al tamaño de página (vertical u horizontal).
    """
    canvas.saveState()
    page_w, page_h = doc.pagesize

    # Fondo (imagen o color corporativo)
    if fondo_path and os.path.exists(fondo_path):
        canvas.drawImage(
            fondo_path, 0, 0, width=page_w, height=page_h,
            preserveAspectRatio=True, anchor="c",
        )
        canvas.setFillColor(colors.black)
        canvas.setFillAlpha(0.45)
        canvas.rect(0, 0, page_w, page_h, fill=1, stroke=0)
        canvas.setFillAlpha(1.0)
    else:
        canvas.setFillColor(VERDE_CORPORATIVO)
        canvas.rect(0, 0, page_w, page_h, fill=1, stroke=0)

    # Logo principal
    if logo_path and os.path.exists(logo_path):
        logo_w, logo_h = redimensionar_imagen(logo_path, 5 * cm, 5 * cm)
        canvas.drawImage(
            logo_path,
            (page_w - logo_w) / 2,
            page_h * 0.65,
            width=logo_w,
            height=logo_h,
            mask="auto",
        )

    # Nombre del negocio
    canvas.setFillColor(BLANCO)
    canvas.setFont(FUENTE + "-Bold" if FUENTE != "Helvetica" else "Helvetica-Bold", 30)
    canvas.drawCentredString(page_w / 2, page_h * 0.55, nombre.upper())

    # Eslogan
    canvas.setFont(
        FUENTE + "-Oblique" if FUENTE != "Helvetica" else "Helvetica-Oblique", 14
    )
    canvas.setFillColor(DORADO)
    canvas.drawCentredString(page_w / 2, page_h * 0.51, ESLOGAN)

    # Línea decorativa
    canvas.setStrokeColor(DORADO)
    canvas.setLineWidth(2)
    canvas.line(page_w * 0.3, page_h * 0.48, page_w * 0.7, page_h * 0.48)

    # Subtítulo
    canvas.setFont(FUENTE, 14)
    canvas.setFillColor(BLANCO)
    canvas.drawCentredString(page_w / 2, page_h * 0.44, "Catálogo de Productos")

    # Barra inferior de contacto
    altura_barra: float = 1.8 * cm
    canvas.setFillColor(colors.black)
    canvas.setFillAlpha(0.35)
    canvas.rect(0, 0, page_w, altura_barra, fill=1, stroke=0)
    canvas.setFillAlpha(1.0)

    icon_size: float = 0.9 * cm
    y_texto: float = 0.6 * cm
    canvas.setFillColor(BLANCO)

    # WhatsApp
    x_icono_whats: float = 2.5 * cm
    x_texto_whats: float = x_icono_whats + 1.2 * cm
    if whatsapp_icon and os.path.exists(whatsapp_icon):
        canvas.drawImage(
            whatsapp_icon, x_icono_whats, y_texto - 0.2 * cm,
            width=icon_size, height=icon_size, mask="auto",
        )
    else:
        canvas.setFont(FUENTE, 16)
        canvas.drawString(x_icono_whats, y_texto, "📱")
    canvas.setFont(FUENTE, 10)
    canvas.drawString(x_texto_whats, y_texto, "2227-610778 / 2227-518289")

    # Instagram
    x_icono_insta: float = page_w - 9.0 * cm
    x_texto_insta: float = x_icono_insta + 1.2 * cm
    if instagram_icon and os.path.exists(instagram_icon):
        canvas.drawImage(
            instagram_icon, x_icono_insta, y_texto - 0.2 * cm,
            width=icon_size, height=icon_size, mask="auto",
        )
    else:
        canvas.setFont(FUENTE, 16)
        canvas.drawString(x_icono_insta, y_texto, "📷")
    canvas.setFont(FUENTE, 10)
    canvas.drawString(x_texto_insta, y_texto, "@delabuenaof")

    canvas.restoreState()


def _dibujar_membrete_paginas(
    canvas: Any, doc: Any, logo_path: Optional[str], nombre: str = NOMBRE_NEGOCIO
) -> None:
    """
    Dibuja el membrete superior y el pie de página en todas las páginas
    posteriores a la portada.
    """
    canvas.saveState()
    page_w, page_h = doc.pagesize

    # Banda superior
    canvas.setFillColor(VERDE_CORPORATIVO)
    canvas.rect(0, page_h - 1.5 * cm, page_w, 1.5 * cm, fill=1, stroke=0)

    if logo_path and os.path.exists(logo_path):
        canvas.drawImage(
            logo_path, 1 * cm, page_h - 1.3 * cm, width=1 * cm, height=1 * cm, mask="auto"
        )

    canvas.setFillColor(BLANCO)
    canvas.setFont(FUENTE + "-Bold" if FUENTE != "Helvetica" else "Helvetica-Bold", 12)
    canvas.drawString(2.3 * cm, page_h - 1.1 * cm, nombre.upper())

    # Línea inferior dorada
    canvas.setStrokeColor(DORADO)
    canvas.setLineWidth(1.5)
    canvas.line(1.5 * cm, 1.5 * cm, page_w - 1.5 * cm, 1.5 * cm)

    # Pie de página
    canvas.setFillColor(VERDE_CORPORATIVO)
    canvas.setFont(FUENTE, 7)
    canvas.drawCentredString(
        page_w / 2, 1 * cm, f"{nombre} — Catálogo de productos"
    )

    canvas.restoreState()

# ---------------------------------------------------------------------------
# Construcción del índice de categorías
# ---------------------------------------------------------------------------

def _crear_pagina_indice(categorias: List[str]) -> List[Any]:
    """
    Crea los elementos flowables para la página de índice.
    Lista las categorías en orden alfabético.
    """
    elementos: List[Any] = []
    estilos = getSampleStyleSheet()

    titulo: Paragraph = Paragraph(
        "Índice de Categorías",
        ParagraphStyle(
            "TituloIndice",
            parent=estilos["Title"],
            fontName=FUENTE + "-Bold" if FUENTE != "Helvetica" else "Helvetica-Bold",
            fontSize=20,
            leading=30,
            textColor=VERDE_CORPORATIVO,
            alignment=TA_LEFT,
        ),
    )
    elementos.append(titulo)
    elementos.append(Spacer(1, 0.3 * cm))

    for categoria in categorias:
        cat_mostrar: str = convertir_title_case(categoria)
        elementos.append(
            Paragraph(
                f"• {cat_mostrar}",
                ParagraphStyle(
                    "ItemIndice",
                    parent=estilos["Normal"],
                    fontName=FUENTE,
                    fontSize=14,
                    leading=21,
                    textColor=VERDE_CORPORATIVO,
                    leftIndent=0.8 * cm,
                ),
            )
        )
    return elementos

# ---------------------------------------------------------------------------
# Generación principal del PDF
# ---------------------------------------------------------------------------

def _generar_pdf(
    df: pd.DataFrame,
    mapa_color: Dict[str, colors.HexColor],
    directorio_imagenes: str,
    textos_categoria: Dict[str, str],
    orientacion_horizontal: bool = False,
) -> None:
    """
    Orquesta la creación de un archivo PDF del catálogo.
    Si 'orientacion_horizontal' es True, genera la versión apaisada para tablet.
    """
    nombre_archivo: str = PDF_HORIZONTAL if orientacion_horizontal else PDF_VERTICAL

    # Parámetros de diseño según orientación
    if orientacion_horizontal:
        pagesize: Tuple[float, float] = landscape(A4)
        margen: float = 1.5 * cm
        fs_categoria: int = 32
        fs_producto: int = 18
        fs_precios: int = 12
        fs_descripcion: int = 12
        fs_info: int = 10
        fs_marca: int = 16
        img_max: float = 4 * cm
        tamano_sello: float = 1.2 * cm
    else:
        pagesize = A4
        margen = 1 * cm
        fs_categoria = 28
        fs_producto = 16
        fs_precios = 12
        fs_descripcion = 11
        fs_info = 9
        fs_marca = 14
        img_max = 3.5 * cm
        tamano_sello = 1.2 * cm

    doc: SimpleDocTemplate = SimpleDocTemplate(
        nombre_archivo,
        pagesize=pagesize,
        rightMargin=margen,
        leftMargin=margen,
        topMargin=1.5 * cm,
        bottomMargin=1.2 * cm,
    )

    # Recursos gráficos
    logo_path: Optional[str] = buscar_archivo_imagen("logo", directorio_imagenes)
    fondo_portada: Optional[str] = buscar_archivo_imagen("portada", directorio_imagenes)
    whatsapp_icon: Optional[str] = buscar_archivo_imagen("whatsapp", directorio_imagenes)
    instagram_icon: Optional[str] = buscar_archivo_imagen("instagram", directorio_imagenes)

    # Estilos de párrafo
    estilos_base = getSampleStyleSheet()
    for estilo in estilos_base.byName.values():
        estilo.fontName = FUENTE

    estilo_nombre_prod: ParagraphStyle = ParagraphStyle(
        "NombreProd",
        parent=estilos_base["Normal"],
        fontSize=fs_producto,
        leading=fs_producto * 1.5,
        fontName=FUENTE + "-Bold" if FUENTE != "Helvetica" else "Helvetica-Bold",
        textColor=colors.HexColor("#1a1a1a"),
    )
    estilo_info: ParagraphStyle = ParagraphStyle(
        "Info",
        parent=estilos_base["Normal"],
        fontSize=fs_info,
        leading=fs_info * 1.5,
        textColor=GRIS_SUBTEXTO,
        fontName=FUENTE,
        spaceBefore=1,
        spaceAfter=2,
    )
    estilo_titulo_precios: ParagraphStyle = ParagraphStyle(
        "PreciosTit",
        parent=estilos_base["Normal"],
        fontSize=fs_precios,
        leading=fs_precios * 1.5,
        fontName=FUENTE + "-Bold" if FUENTE != "Helvetica" else "Helvetica-Bold",
        textColor=VERDE_CORPORATIVO,
        spaceBefore=6,
        spaceAfter=1,
    )
    estilo_precios: ParagraphStyle = ParagraphStyle(
        "Precios",
        parent=estilos_base["Normal"],
        fontSize=fs_precios,
        leading=fs_precios * 1.5,
        fontName=FUENTE,
        textColor=colors.HexColor("#1a1a1a"),
    )
    estilo_descripcion: ParagraphStyle = ParagraphStyle(
        "Desc",
        parent=estilos_base["Normal"],
        fontSize=fs_descripcion,
        leading=fs_descripcion * 1.5,
        textColor=colors.HexColor("#333333"),
        fontName=FUENTE + "-Oblique" if FUENTE != "Helvetica" else "Helvetica-Oblique",
        spaceBefore=4,
    )
    estilo_placeholder: ParagraphStyle = ParagraphStyle(
        "Placeholder",
        parent=estilos_base["Normal"],
        fontSize=fs_info - 1,
        leading=(fs_info - 1) * 1.5,
        textColor=colors.HexColor("#aaaaaa"),
        fontName=FUENTE,
    )
    estilo_marca: ParagraphStyle = ParagraphStyle(
        "Marca",
        parent=estilos_base["Heading2"],
        fontSize=fs_marca,
        leading=fs_marca * 1.5,
        textColor=VERDE_CORPORATIVO,
        fontName=FUENTE + "-Bold" if FUENTE != "Helvetica" else "Helvetica-Bold",
        spaceAfter=0.2 * cm,
    )
    estilo_intro_categoria: ParagraphStyle = ParagraphStyle(
        "IntroCat",
        parent=estilos_base["Normal"],
        fontSize=fs_descripcion,
        leading=fs_descripcion * 1.5,
        textColor=VERDE_CORPORATIVO,
        fontName=FUENTE + "-Oblique" if FUENTE != "Helvetica" else "Helvetica-Oblique",
        spaceAfter=8,
    )

    # Construcción del contenido
    story: List[Any] = []
    story.append(PageBreak())

    categorias_ordenadas: List[str] = df["_CATEGORIA"].unique().tolist()
    story.extend(_crear_pagina_indice(categorias_ordenadas))

    categoria_actual: Optional[str] = None
    marca_actual: Optional[str] = None

    for _, fila in df.iterrows():
        cat: str = fila["_CATEGORIA"]
        marca: str = fila["_MARCA"]
        color_cat: colors.HexColor = fila["_COLOR"]

        cat_mostrar: str = convertir_title_case(cat)
        marca_mostrar: str = convertir_title_case(marca)

        # --- Portada de categoría ---
        if cat != categoria_actual:
            story.append(PageBreak())

            fondo_categoria: Optional[str] = buscar_archivo_imagen(
                normalizar_nombre_categoria(cat), directorio_imagenes
            )
            if fondo_categoria:
                class _FondoCategoria(Flowable):
                    def __init__(
                        self, image_path: str, texto: str, color_texto=BLANCO
                    ):
                        super().__init__()
                        self.image_path = image_path
                        self.texto = texto
                        self.color_texto = color_texto
                        self.width = doc.width
                        self.height = doc.height

                    def wrap(self, availWidth, availHeight):
                        return (doc.width, doc.height)

                    def draw(self):
                        canv = self.canv
                        canv.drawImage(
                            self.image_path, -1.5 * cm, -2 * cm,
                            width=A4[0], height=A4[1],
                            preserveAspectRatio=True, anchor="c",
                        )
                        canv.setFillColor(colors.black)
                        canv.setFillAlpha(0.4)
                        canv.rect(
                            2 * cm,
                            self.height / 2 - 1.5 * cm,
                            self.width - 4 * cm,
                            3 * cm,
                            fill=1,
                            stroke=0,
                        )
                        canv.setFillAlpha(1.0)
                        canv.setFillColor(self.color_texto)
                        canv.setFont(
                            FUENTE + "-Bold" if FUENTE != "Helvetica" else "Helvetica-Bold",
                            fs_categoria,
                        )
                        canv.drawCentredString(
                            self.width / 2 + 1.5 * cm,
                            self.height / 2 + 0.5 * cm,
                            self.texto,
                        )

                story.append(_FondoCategoria(fondo_categoria, cat_mostrar))
            else:
                estilo_titulo_cat: ParagraphStyle = ParagraphStyle(
                    "CatColor",
                    parent=estilos_base["Title"],
                    fontSize=fs_categoria,
                    leading=fs_categoria * 1.2,
                    textColor=BLANCO,
                    alignment=TA_CENTER,
                    fontName=FUENTE + "-Bold",
                )
                tabla_fondo: Table = Table(
                    [[Paragraph(cat_mostrar, estilo_titulo_cat)]],
                    colWidths=[doc.width],
                )
                tabla_fondo.setStyle(
                    TableStyle([
                        ("BACKGROUND", (0, 0), (-1, -1), color_cat),
                        ("LEFTPADDING", (0, 0), (-1, -1), 10),
                        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                        ("TOPPADDING", (0, 0), (-1, -1), 20),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 20),
                        ("ROUNDEDCORNERS", (0, 0), (-1, -1), 4),
                    ])
                )
                story.append(tabla_fondo)

            # Texto introductorio de categoría (desde archivo)
            texto_intro: str = textos_categoria.get(cat, "").strip()
            if texto_intro:
                story.append(Spacer(1, 0.2 * cm))
                story.append(Paragraph(texto_intro, estilo_intro_categoria))

            story.append(Spacer(1, 0.3 * cm))
            categoria_actual = cat
            marca_actual = None

        # --- Encabezado de marca ---
        if marca != marca_actual:
            story.append(Spacer(1, 0.15 * cm))
            story.append(
                Table(
                    [[""]],
                    colWidths=[doc.width],
                    rowHeights=[1],
                    style=TableStyle([
                        ("LINEBELOW", (0, 0), (-1, 0), 0.5, DORADO),
                    ]),
                )
            )
            story.append(Spacer(1, 0.1 * cm))
            story.append(Paragraph(marca_mostrar, estilo_marca))
            story.append(Spacer(1, 0.15 * cm))
            marca_actual = marca

        # --- Ficha de producto ---
        ruta_imagen: Optional[str] = buscar_archivo_imagen(
            fila.get("IMAGEN", ""), directorio_imagenes
        )

        nombre_producto: str = convertir_title_case(str(fila["PRODUCTOS"]))
        descripcion: str = str(fila.get("DESCRIPCION", ""))
        precio_costo: Optional[float] = fila["_PRECIO_COSTO"]
        precio_venta: Optional[float] = fila["_PRECIO_VENTA"]
        ganancia: Optional[float] = fila["_GANANCIA"]

        sellos: List[str] = obtener_sellos_aplicables(
            fila["PRODUCTOS"], descripcion, cat
        )

        # Línea de nombre + sellos
        linea_nombre: List[Any] = [Paragraph(nombre_producto, estilo_nombre_prod)]
        for sello in sellos:
            try:
                w_s, h_s = redimensionar_imagen(sello, tamano_sello, tamano_sello)
                linea_nombre.append(Image(sello, width=w_s, height=h_s))
            except Exception:
                pass

        col_widths_nombre: List[Any] = [None] + [tamano_sello + 0.2 * cm] * len(sellos)
        tabla_nombre: Table = Table([linea_nombre], colWidths=col_widths_nombre)
        tabla_nombre.setStyle(
            TableStyle([
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 2),
            ])
        )
        lineas_ficha: List[Any] = [tabla_nombre]

        # Información de variante
        tamanio: str = str(fila.get("TAMAÑO", ""))
        presentacion: str = str(fila.get("PRESENTACION", ""))
        variantes: List[str] = []
        if pd.notna(tamanio) and tamanio.strip():
            variantes.append(tamanio.strip())
        if pd.notna(presentacion) and presentacion.strip():
            variantes.append(f"Presentación {presentacion.strip()}")
        if variantes:
            lineas_ficha.append(Paragraph(" · ".join(variantes), estilo_info))

        # Bloque de información comercial
        bloque_precios: List[Any] = [
            Paragraph("Información para el comercio:", estilo_titulo_precios)
        ]
        if precio_costo is not None and precio_venta is not None:
            texto_precios: str = (
                f"<b>Compra:</b> {formatear_precio(precio_costo)}<br/>"
                f"<b>Venta sugerida:</b> {formatear_precio(precio_venta)}<br/>"
                f"<b>Margen declarado:</b> {ganancia * 100:.1f}%"
            )
            bloque_precios.append(Paragraph(texto_precios, estilo_precios))
        else:
            bloque_precios.append(Paragraph("Precios no disponibles", estilo_info))

        tabla_precios: Table = Table([[bloque_precios]])
        tabla_precios.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), GRIS_BLOQUE_PRECIOS),
                ("LEFTPADDING", (0, 0), (-1, -1), 7),
                ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ("ROUNDEDCORNERS", (0, 0), (-1, -1), 3),
                ("LINEBELOW", (0, 0), (-1, -1), 0.7, DORADO),
                ("LINEABOVE", (0, 0), (-1, -1), 0.3, VERDE_CORPORATIVO),
            ])
        )
        lineas_ficha.append(tabla_precios)

        # Descripción del producto
        if pd.notna(descripcion) and descripcion.strip():
            desc_limpia: str = descripcion.strip()
            desc_limpia = desc_limpia.replace("\n", "<br/>")
            desc_limpia = re.sub(r"\.([A-Za-z])", r". \1", desc_limpia)
            lineas_ficha.append(Paragraph("Descripción:", estilo_titulo_precios))
            lineas_ficha.append(Paragraph(desc_limpia, estilo_descripcion))
        else:
            lineas_ficha.append(Paragraph("Descripción próximamente.", estilo_placeholder))

        # Imagen del producto
        if ruta_imagen:
            try:
                w_img, h_img = redimensionar_imagen(ruta_imagen, img_max, img_max)
                img = Image(ruta_imagen, width=w_img, height=h_img)
                contenido_ficha: List[List[Any]] = [[img, lineas_ficha]]
                ancho_cols: List[float] = [img_max + 1 * cm, doc.width - img_max - 1 * cm]
            except Exception:
                contenido_ficha = [[lineas_ficha]]
                ancho_cols = [doc.width]
        else:
            contenido_ficha = [[lineas_ficha]]
            ancho_cols = [doc.width]

        tabla_ficha: Table = Table(contenido_ficha, colWidths=ancho_cols)
        tabla_ficha.setStyle(
            TableStyle([
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("BACKGROUND", (0, 0), (-1, -1), FONDO_FICHA),
                ("LINEBEFORE", (0, 0), (0, -1), 2.5, color_cat),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#dddddd")),
                ("ROUNDEDCORNERS", (0, 0), (-1, -1), 3),
            ])
        )
        story.append(tabla_ficha)
        story.append(Spacer(1, 0.35 * cm))

    # Construcción final del documento
    doc.build(
        story,
        onFirstPage=lambda c, d: _dibujar_portada(
            c, d, fondo_portada, logo_path, NOMBRE_NEGOCIO, whatsapp_icon, instagram_icon
        ),
        onLaterPages=lambda c, d: _dibujar_membrete_paginas(c, d, logo_path, NOMBRE_NEGOCIO),
    )
    print(f"✔ PDF generado: {nombre_archivo}")

# ---------------------------------------------------------------------------
# Exportación a CSV sincronizado
# ---------------------------------------------------------------------------

def _exportar_csv(df: pd.DataFrame, directorio_imagenes: str) -> None:
    """Genera un archivo CSV con la misma información que el PDF, listo para Google Sheets."""
    df_out: pd.DataFrame = df.copy()
    rutas: List[str] = []
    for _, fila in df_out.iterrows():
        img_ref: str = str(fila.get("IMAGEN", ""))
        ruta: Optional[str] = buscar_archivo_imagen(img_ref, directorio_imagenes)
        rutas.append(ruta if ruta else "")
    df_out["RUTA_IMAGEN"] = rutas

    # Eliminar columnas internas auxiliares
    columnas_aux: List[str] = [c for c in df_out.columns if c.startswith("_")]
    df_out.drop(columns=columnas_aux, inplace=True, errors="ignore")

    df_out.to_csv(CSV_COMPLETO, index=False, encoding="utf-8-sig")
    print(f"✔ CSV para Google Sheets: {CSV_COMPLETO}")

# ---------------------------------------------------------------------------
# Punto de entrada principal
# ---------------------------------------------------------------------------

def main() -> None:
    """
    Función principal.
    Detecta el archivo de datos, procesa los productos y genera
    las dos versiones del catálogo (vertical y horizontal) más el CSV asociado.
    """
    print("=" * 50)
    print("  CATÁLOGO DE LA BUENA")
    print("=" * 50)

    ruta_datos: str = _detectar_archivo_datos()
    df: pd.DataFrame = cargar_datos(ruta_datos)
    df, mapa_color = procesar_datos(df)

    # Directorio de imágenes (relativo al archivo de datos)
    directorio_base: str = os.path.dirname(os.path.abspath(ruta_datos))
    global DIRECTORIO_IMAGENES
    DIRECTORIO_IMAGENES = os.path.join(directorio_base, DIRECTORIO_IMAGENES)
    if not os.path.exists(DIRECTORIO_IMAGENES):
        print(f"⚠ Carpeta '{DIRECTORIO_IMAGENES}' no encontrada. Se creará vacía.")
        os.makedirs(DIRECTORIO_IMAGENES, exist_ok=True)

    if df.empty:
        print("✘ No hay productos válidos para generar el catálogo.")
        sys.exit(1)

    textos_categoria: Dict[str, str] = cargar_descripciones_categorias()

    _generar_pdf(df, mapa_color, DIRECTORIO_IMAGENES, textos_categoria, orientacion_horizontal=False)
    _generar_pdf(df, mapa_color, DIRECTORIO_IMAGENES, textos_categoria, orientacion_horizontal=True)

    _exportar_csv(df, DIRECTORIO_IMAGENES)

    print("\n✅ ¡Listo! Revisá catalogo_vertical.pdf y catalogo_horizontal.pdf")


if __name__ == "__main__":
    main()