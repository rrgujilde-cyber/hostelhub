import flet as ft
from database import setup_schema
from models import User
from views import (build_auth_view, build_rooms_view, build_bookings_view,
                   build_guests_view, build_manage_rooms_view, build_users_view,
                   BG, CARD, ACCENT, DANGER, SUCCESS, SUB, BORDER, T, HR, bdr)


def main(page: ft.Page) -> None:
    setup_schema()

    page.title   = "HostelHub"
    page.bgcolor = BG
    page.padding = 0
    page.window.width  = 1150
    page.window.height = 760


    current_user: dict[str, User | None] = {"user": None}

    snk     = ft.SnackBar(ft.Text(""), bgcolor=CARD)
    dlg_ref = {"dlg": None}
    page.overlay.append(snk)


    def toast(msg: str, clr: str = SUCCESS) -> None:
        snk.content = ft.Text(msg, color=clr, weight=ft.FontWeight.BOLD)
        snk.open    = True
        page.update()

    def close_dialog(_=None) -> None:
        if dlg_ref["dlg"]:
            dlg_ref["dlg"].open = False
            page.update()

    def open_dialog(title, content, actions) -> None:
        dlg = ft.AlertDialog(
            modal=True, title=title, content=content, actions=actions,
            bgcolor=CARD, actions_alignment=ft.MainAxisAlignment.END
        )
        dlg_ref["dlg"] = dlg
        page.overlay.clear()
        page.overlay.append(snk)
        page.overlay.append(dlg)
        dlg.open = True
        page.update()

    def show(v) -> None:
        page.controls.clear()
        page.controls.append(v)
        page.update()


    def navigate(key: str) -> None:
        user: User = current_user["user"]

        base_items  = [("rooms","🛏","Rooms"), ("bookings","📋","Bookings"),
                       ("guests","👥","Guests")]
        admin_items = [("manage_rooms","🏗","Manage Rooms"), ("users","👤","User Accounts")]
        items       = base_items + (admin_items if user.is_admin else [])


        view_kwargs = dict(page=page, open_dialog=open_dialog,
                           close_dialog=close_dialog, toast=toast, navigate=navigate)

        if   key == "rooms":        body = build_rooms_view(user=user, **view_kwargs)
        elif key == "bookings":     body = build_bookings_view(user=user, **view_kwargs)
        elif key == "guests":       body = build_guests_view(page=page)
        elif key == "manage_rooms":
            if not user.is_admin: navigate("rooms"); return
            body = build_manage_rooms_view(**view_kwargs)
        elif key == "users":
            if not user.is_admin: navigate("rooms"); return
            body = build_users_view(current_user=user, **view_kwargs)
        else:
            navigate("rooms"); return


        role_badge = (
            ft.Container(T("ADMIN", 9, "#0f1117", True), bgcolor=ACCENT,
                         border_radius=4, padding=ft.Padding(6, 2, 6, 2))
            if user.is_admin else ft.Container()
        )

        nav_items = [
            ft.Container(
                ft.Row([T(ic, 16), T(lb, 13, ACCENT if k==key else SUB, k==key)], spacing=8),
                on_click=lambda _, k=k: navigate(k),
                bgcolor=ACCENT+"18" if k==key else "transparent",
                border_radius=8, padding=ft.Padding(14, 10, 14, 10),
                border=bdr(1, ACCENT+"33") if k==key else None
            )
            for k, ic, lb in items
        ]

        admin_header = (
            [HR(), ft.Container(T("ADMIN PANEL", 9, ACCENT), padding=ft.Padding(14, 4, 0, 4))]
            if user.is_admin else []
        )

        nav = ft.Container(
            ft.Column([
                ft.Container(
                    ft.Column([T("🏨", 28), T("HostelHub", 15, ACCENT, True)],
                              horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=2),
                    padding=ft.Padding(0, 0, 0, 12)
                ),
                HR(), T("MENU", 10, SUB),
                *nav_items,
                *admin_header,
                ft.Container(expand=True), HR(),
                ft.Container(ft.Column([
                    T("👤", 18), T(user.username, 12, SUB), role_badge,
                    ft.TextButton("Logout", on_click=lambda _: go_auth(),
                                  style=ft.ButtonStyle(color=DANGER))
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=2), padding=4)
            ], spacing=8, expand=True),
            bgcolor=CARD, width=185, padding=14,
            border=ft.Border(right=ft.BorderSide(1, BORDER))
        )

        show(ft.Row([
            nav,
            ft.Container(body, expand=True, padding=24, clip_behavior=ft.ClipBehavior.HARD_EDGE)
        ], spacing=0, expand=True))


    def go_auth(reg: bool = False) -> None:
        current_user["user"] = None

        def on_login_success(user: User) -> None:
            current_user["user"] = user
            navigate("rooms")

        show(build_auth_view(page, on_success=on_login_success, reg=reg))

    go_auth()


ft.run(main, view=ft.AppView.WEB_BROWSER, port=8550)
