import os

import flet as ft

import l4d2_core as core
from l4d2_theme import ACCENT, BG, BORDER, SURFACE_2, TEXT, TEXT_DIM


def _detail_action_button(text, icon, on_click, primary=False):
    return ft.TextButton(
        text,
        icon=icon,
        on_click=on_click,
        icon_color=ACCENT if primary else TEXT_DIM,
        disabled=True,
        style=ft.ButtonStyle(
            color=TEXT if not primary else BG,
            bgcolor=ACCENT if primary else SURFACE_2,
            padding=ft.Padding.symmetric(horizontal=10, vertical=8),
            shape=ft.RoundedRectangleBorder(radius=8),
        ),
    )


def build_detail_panel(main_pane, on_open_workshop, on_open_folder,
                       on_copy_id, on_toggle_fav, get_current_addon,
                       on_tab_change=None):
    workshop_button = _detail_action_button(
        "Workshop",
        (ft.Icons.OPEN_IN_NEW if hasattr(ft.Icons, "OPEN_IN_NEW")
         else ft.Icons.LINK),
        on_open_workshop,
    )
    folder_button = _detail_action_button(
        "Abrir carpeta",
        (ft.Icons.FOLDER_OPEN if hasattr(ft.Icons, "FOLDER_OPEN")
         else ft.Icons.FOLDER),
        on_open_folder,
    )
    copy_id_button = _detail_action_button(
        "Copiar ID",
        getattr(ft.Icons, "CONTENT_COPY", ft.Icons.COPY),
        on_copy_id,
    )
    status = ft.Container(
        content=ft.Row(
            [
                ft.Icon(ft.Icons.KEY, size=15, color=TEXT_DIM),
                ft.Text("Inactivo", size=12, color=TEXT,
                        weight=ft.FontWeight.W_700),
            ],
            spacing=7,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        bgcolor=SURFACE_2,
        border=ft.Border.all(1, BORDER),
        border_radius=8,
        padding=ft.Padding.symmetric(horizontal=10, vertical=8),
    )
    favorite = ft.Container(
        content=ft.Text("☆", size=20, color=TEXT_DIM),
        width=38,
        height=38,
        bgcolor=SURFACE_2,
        border=ft.Border.all(1, BORDER),
        border_radius=8,
        alignment=ft.Alignment.CENTER,
        ink=True,
        tooltip="Marcar favorito",
        on_click=lambda e: (
            on_toggle_fav(get_current_addon()) if get_current_addon() else None
        ),
    )

    selected_tab = ["Información"]
    tab_content = ft.ListView(
        expand=True,
        spacing=7,
        padding=ft.Padding.only(top=8, bottom=8, right=4),
        scroll=ft.ScrollMode.AUTO,
    )
    tabs = {}

    def build_tab_content(name):
        addon = get_current_addon()
        if not addon:
            return [ft.Text("Selecciona un addon para ver sus detalles.",
                            size=12, color=TEXT_DIM)]

        if name == "Información":
            return [
                ft.Text("Descripción", size=12, color=TEXT,
                        weight=ft.FontWeight.W_700),
                main_pane["desc"],
                ft.Container(height=2),
                workshop_button,
                folder_button,
                copy_id_button,
            ]

        if name == "Archivos":
            path = addon.get("path") or ""
            return [
                ft.Text("Archivo instalado", size=12, color=TEXT,
                        weight=ft.FontWeight.W_700),
                ft.Text(os.path.basename(path) or "No disponible",
                        size=12, color=TEXT),
                ft.Text(path or "No hay una ruta local disponible.",
                        size=11, color=TEXT_DIM, max_lines=3,
                        overflow=ft.TextOverflow.ELLIPSIS),
                ft.Text("Tamaño: %s" % core.fmt_size(addon.get("size", 0)),
                        size=11, color=TEXT_DIM),
                ft.Text("Tipo: %s" % addon.get("type", "MOD"),
                        size=11, color=TEXT_DIM),
                folder_button,
            ]

        if name == "Capturas":
            source = addon.get("preview_local") or addon.get("_preview_url")
            details = [
                ft.Text("Vista previa de Workshop", size=12, color=TEXT,
                        weight=ft.FontWeight.W_700),
            ]
            if source:
                details.append(ft.Image(
                    src=source,
                    width=240,
                    height=180,
                    fit=ft.BoxFit.CONTAIN,
                    border_radius=8,
                ))
                details.append(ft.Text(
                    "Vista previa principal del addon; no hay capturas "
                    "adicionales disponibles.",
                    size=11,
                    color=TEXT_DIM,
                ))
            else:
                details.append(ft.Text(
                    "Este addon no tiene capturas disponibles.",
                    size=11,
                    color=TEXT_DIM,
                ))
            return details

        return []

    def refresh_tab_content():
        tab_content.controls = build_tab_content(selected_tab[0])

    def select_tab(name):
        selected_tab[0] = name
        for tab_name, tab in tabs.items():
            active = tab_name == name
            tab.content.color = ACCENT if active else TEXT_DIM
            tab.content.weight = (ft.FontWeight.W_700 if active
                                  else ft.FontWeight.NORMAL)
            tab.border = (ft.Border.only(
                bottom=ft.BorderSide(2, ACCENT)) if active else None)
        refresh_tab_content()
        if on_tab_change:
            on_tab_change()

    for name in ("Información", "Archivos", "Capturas"):
        tabs[name] = ft.Container(
            content=ft.Text(name, size=12, color=TEXT_DIM),
            padding=ft.Padding.only(bottom=8),
            on_click=lambda e, tab_name=name: select_tab(tab_name),
            ink=True,
            tooltip=name,
        )
    tab_row = ft.Row(list(tabs.values()), spacing=18)
    refresh_tab_content()

    panel = ft.Container(
        content=ft.Column(
            [
                main_pane["img"],
                ft.Container(height=8),
                main_pane["title"],
                main_pane["meta"],
                ft.Container(height=6),
                ft.Row(
                    [
                        status,
                        ft.Container(expand=True),
                        favorite,
                    ],
                    spacing=8,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                ft.Container(content=tab_row, padding=ft.Padding.only(top=8)),
                ft.Divider(color=BORDER, height=1),
                tab_content,
            ],
            spacing=7,
            expand=True,
        ),
        width=286,
        padding=12,
        bgcolor="#10131A",
        border=ft.Border.all(1, BORDER),
        border_radius=8,
    )
    return {
        "panel": panel,
        "workshop_button": workshop_button,
        "folder_button": folder_button,
        "copy_id_button": copy_id_button,
        "status": status,
        "favorite": favorite,
        "tabs": tabs,
        "tab_content": tab_content,
        "refresh": refresh_tab_content,
    }
