#!/usr/bin/env python3
"""
Tunnel Tools - Android App
Combines functionality from netmod@waledpro.py and TunnelBot-@waledpro.py
Features:
1. Decrypt nm- links locally (AES-ECB with multiple keys)
2. Decrypt tunnel app configs via API (MNR, AboWaged, Hamo, HA Tunnel, etc.)
Modern KivyMD interface for Android
"""

import os
import sys
import base64
import binascii
import json
import logging
import threading
import urllib.request
import urllib.error
from io import BytesIO

# Kivy imports
import kivy
from kivy.app import App
from kivy.clock import Clock, mainthread
from kivy.core.window import Window
from kivy.lang import Builder
from kivy.metrics import dp, sp
from kivy.properties import StringProperty, ListProperty, BooleanProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.popup import Popup
from kivy.uix.filechooser import FileChooserListView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.progressbar import ProgressBar
from kivy.uix.image import Image
from kivy.graphics import Color, RoundedRectangle

# KivyMD imports
from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.card import MDCard
from kivymd.uix.button import MDRaisedButton, MDIconButton, MDFlatButton, MDFloatingActionButton
from kivymd.uix.label import MDLabel, MDIcon
from kivymd.uix.textfield import MDTextField
from kivymd.uix.toolbar import MDTopAppBar
from kivymd.uix.list import OneLineListItem, TwoLineListItem, ThreeLineListItem, MDList
from kivymd.uix.dialog import MDDialog
from kivymd.uix.menu import MDDropdownMenu
from kivymd.uix.selectioncontrol import MDSwitch
from kivymd.uix.snackbar import MDSnackbar, MDSnackbarText
from kivymd.uix.progressindicator import MDCircularProgressIndicator, MDLinearProgressIndicator
from kivymd.uix.tab import MDTabs, MDTabsItem
from kivymd.uix.chip import MDChip
from kivymd.uix.expansionpanel import MDExpansionPanel, MDExpansionPanelOneLine
from kivymd.uix.filemanager import MDFileManager
from kivymd.toast import toast

# Crypto
from Crypto.Cipher import AES

# Configure logging
logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)

# Constants
HIDDEN_KEY = "<n3t5yn4^n3tm0d>"
KEYS = [
    HIDDEN_KEY,
    "_netsyna_netmod_",
    "nicetrybuddygoon",
]

API_BASE = "https://waledpro.com/api/tunnel"
API_KEY = "by-telegram@waledpro"
CHANNEL_URL = "https://t.me/waledpro"

APPS = [
    ("mnr", "MNR TUNNEL PLUS"),
    ("abo", "AboWaged VPN"),
    ("hamo", "Hamo Tunnel Plus"),
    ("hat", "HA Tunnel Plus (.hat)"),
    ("apna", "APNA Tunnel Lite"),
    ("mx", "Mx Tunnel PRO"),
    ("mtm", "MTM Tunnel Lite"),
    ("fx", "Fx Tunnel"),
    ("trm", "TRM Tunnel"),
    ("tss", "TSS Tunnel"),
    ("oc", "Open Custom"),
    ("wolf", "Wolf Custom VPN"),
]

APP_DICT = dict(APPS)

# KV Language for UI
KV = """
<DecryptScreen>:
    orientation: 'vertical'
    md_bg_color: app.theme_cls.backgroundColor

    MDTopAppBar:
        title: "فك تشفير روابط NM"
        left_action_items: [["menu", lambda x: app.open_drawer()]]
        right_action_items: [["information", lambda x: app.show_info_dialog("nm_decrypt")]]
        elevation: 4

    ScrollView:
        MDBoxLayout:
            orientation: 'vertical'
            padding: dp(16)
            spacing: dp(16)
            adaptive_height: True

            MDCard:
                orientation: 'vertical'
                padding: dp(16)
                spacing: dp(12)
                size_hint_y: None
                height: dp(200)
                elevation: 2
                radius: [16, 16, 16, 16]

                MDLabel:
                    text: "أدخل رابط NM أو نص مشفر"
                    theme_text_color: "Primary"
                    font_style: "H6"
                    adaptive_height: True

                MDTextField:
                    id: nm_input
                    hint_text: "nm-ssh://... أو nm-v2ray://... أو نص Base64 مشفر"
                    mode: "rectangle"
                    multiline: True
                    max_text_length: 10000
                    on_text: root.on_text_change(self.text)

            MDRaisedButton:
                text: "فك التشفير"
                icon: "lock-open"
                size_hint_x: 1
                height: dp(50)
                font_style: "H6"
                on_release: root.decrypt_nm()
                md_bg_color: app.theme_cls.primaryColor

            MDCard:
                orientation: 'vertical'
                padding: dp(16)
                spacing: dp(12)
                size_hint_y: None
                height: dp(300)
                elevation: 2
                radius: [16, 16, 16, 16]

                MDBoxLayout:
                    orientation: 'horizontal'
                    size_hint_y: None
                    height: dp(30)
                    spacing: dp(8)

                    MDLabel:
                        text: "النتيجة"
                        theme_text_color: "Primary"
                        font_style: "H6"
                        adaptive_width: True

                    MDIconButton:
                        icon: "content-copy"
                        on_release: root.copy_result()
                        tooltip_text: "نسخ النتيجة"

                    MDIconButton:
                        icon: "file-export"
                        on_release: root.save_result()
                        tooltip_text: "حفظ كملف"

                MDTextField:
                    id: nm_result
                    hint_text: "ستظهر النتيجة هنا..."
                    mode: "rectangle"
                    multiline: True
                    readonly: True
                    max_text_length: 50000

<TunnelScreen>:
    orientation: 'vertical'
    md_bg_color: app.theme_cls.backgroundColor

    MDTopAppBar:
        title: "فك تطبيقات التانل"
        left_action_items: [["menu", lambda x: app.open_drawer()]]
        right_action_items: [["information", lambda x: app.show_info_dialog("tunnel")]]
        elevation: 4

    ScrollView:
        MDBoxLayout:
            orientation: 'vertical'
            padding: dp(16)
            spacing: dp(16)
            adaptive_height: True

            MDLabel:
                text: "اختر التطبيق لفك تشفيره"
                theme_text_color: "Primary"
                font_style: "H6"
                adaptive_height: True
                halign: "center"

            MDGridLayout:
                id: apps_grid
                cols: 2
                spacing: dp(12)
                adaptive_height: True
                padding: dp(4)

<AppCard>:
    orientation: 'vertical'
    padding: dp(16)
    spacing: dp(8)
    size_hint_y: None
    height: dp(120)
    elevation: 3
    radius: [16, 16, 16, 16]
    ripple_behavior: True
    on_release: root.on_card_click()

    MDIcon:
        icon: root.app_icon
        theme_text_color: "Custom"
        text_color: root.icon_color
        font_size: dp(32)
        halign: "center"
        adaptive_height: True

    MDLabel:
        text: root.app_name
        theme_text_color: "Primary"
        font_style: "Subtitle1"
        halign: "center"
        adaptive_height: True

    MDLabel:
        text: root.app_description
        theme_text_color: "Hint"
        font_style: "Caption"
        halign: "center"
        adaptive_height: True

<HATScreen>:
    orientation: 'vertical'
    md_bg_color: app.theme_cls.backgroundColor

    MDTopAppBar:
        title: "فك ملف HA Tunnel"
        left_action_items: [["arrow-left", lambda x: app.switch_screen("tunnel")]]
        right_action_items: [["information", lambda x: app.show_info_dialog("hat")]]
        elevation: 4

    ScrollView:
        MDBoxLayout:
            orientation: 'vertical'
            padding: dp(16)
            spacing: dp(16)
            adaptive_height: True

            MDCard:
                orientation: 'vertical'
                padding: dp(24)
                spacing: dp(16)
                elevation: 4
                radius: [20, 20, 20, 20]

                MDIcon:
                    icon: "file-document-outline"
                    theme_text_color: "Custom"
                    text_color: app.theme_cls.primaryColor
                    font_size: dp(64)
                    halign: "center"
                    adaptive_height: True

                MDLabel:
                    text: "ملف HA Tunnel Plus (.hat)"
                    theme_text_color: "Primary"
                    font_style: "H5"
                    halign: "center"
                    adaptive_height: True

                MDLabel:
                    text: "اختر ملف .hat من جهازك لفك تشفيره واستخراج الإعدادات"
                    theme_text_color: "Secondary"
                    font_style: "Body2"
                    halign: "center"
                    adaptive_height: True

                MDRaisedButton:
                    text: "اختر ملف .hat"
                    icon: "folder-upload"
                    size_hint_x: 1
                    height: dp(50)
                    font_style: "H6"
                    on_release: root.pick_hat_file()
                    md_bg_color: app.theme_cls.primaryColor

                MDLinearProgressIndicator:
                    id: hat_progress
                    size_hint_x: 1
                    active: False

                MDLabel:
                    id: hat_status
                    text: ""
                    theme_text_color: "Secondary"
                    font_style: "Body2"
                    halign: "center"
                    adaptive_height: True

<HistoryScreen>:
    orientation: 'vertical'
    md_bg_color: app.theme_cls.backgroundColor

    MDTopAppBar:
        title: "سجل العمليات"
        left_action_items: [["menu", lambda x: app.open_drawer()]]
        right_action_items: [["delete-sweep", lambda x: root.clear_history()]]
        elevation: 4

    ScrollView:
        MDList:
            id: history_list
            padding: dp(8)
            spacing: dp(8)

<SettingsScreen>:
    orientation: 'vertical'
    md_bg_color: app.theme_cls.backgroundColor

    MDTopAppBar:
        title: "الإعدادات"
        left_action_items: [["menu", lambda x: app.open_drawer()]]
        elevation: 4

    ScrollView:
        MDBoxLayout:
            orientation: 'vertical'
            padding: dp(16)
            spacing: dp(16)
            adaptive_height: True

            MDCard:
                orientation: 'vertical'
                padding: dp(16)
                spacing: dp(12)
                elevation: 2
                radius: [16, 16, 16, 16]

                MDLabel:
                    text: "المظهر"
                    theme_text_color: "Primary"
                    font_style: "H6"
                    adaptive_height: True

                MDBoxLayout:
                    orientation: 'horizontal'
                    size_hint_y: None
                    height: dp(50)
                    spacing: dp(16)

                    MDLabel:
                        text: "الوضع الداكن"
                        theme_text_color: "Primary"
                        font_style: "Subtitle1"
                        adaptive_width: True

                    MDSwitch:
                        id: dark_mode_switch
                        active: app.is_dark_mode
                        on_active: app.toggle_dark_mode(self.active)

            MDCard:
                orientation: 'vertical'
                padding: dp(16)
                spacing: dp(12)
                elevation: 2
                radius: [16, 16, 16, 16]

                MDLabel:
                    text: "مفاتيح فك التشفير المحلية"
                    theme_text_color: "Primary"
                    font_style: "H6"
                    adaptive_height: True

                MDLabel:
                    text: "المفاتيح المستخدمة لفك تشفير روابط NM محلياً"
                    theme_text_color: "Secondary"
                    font_style: "Body2"
                    adaptive_height: True

                MDBoxLayout:
                    orientation: 'vertical'
                    spacing: dp(8)
                    id: keys_container

            MDCard:
                orientation: 'vertical'
                padding: dp(16)
                spacing: dp(12)
                elevation: 2
                radius: [16, 16, 16, 16]

                MDLabel:
                    text: "حول التطبيق"
                    theme_text_color: "Primary"
                    font_style: "H6"
                    adaptive_height: True

                MDLabel:
                    text: "Tunnel Tools v1.0.0\\n\\nتطبيق متكامل لفك تشفير روابط NM وتطبيقات التانل\\n\\nالمطور: @waledpro\\nالقناة: https://t.me/waledpro"
                    theme_text_color: "Secondary"
                    font_style: "Body2"
                    adaptive_height: True

<LoadingOverlay>:
    orientation: 'vertical'
    size_hint: None, None
    size: dp(200), dp(200)
    pos_hint: {"center_x": 0.5, "center_y": 0.5}
    padding: dp(24)
    spacing: dp(16)
    md_bg_color: app.theme_cls.surfaceColor
    radius: [20, 20, 20, 20]
    elevation: 10

    MDCircularProgressIndicator:
        size_hint: None, None
        size: dp(48), dp(48)
        pos_hint: {"center_x": 0.5}
        active: True

    MDLabel:
        id: loading_text
        text: "جاري المعالجة..."
        theme_text_color: "Primary"
        font_style: "Subtitle1"
        halign: "center"
        adaptive_height: True
"""

# Load KV
Builder.load_string(KV)


class CryptoEngine:
    """Handles local AES-ECB decryption for nm- links"""

    @staticmethod
    def aes_ecb_decrypt(ct, key):
        cipher = AES.new(key, AES.MODE_ECB)
        return cipher.decrypt(ct)

    @staticmethod
    def pkcs7_unpad(data, bs=16):
        if not data or len(data) % bs != 0:
            raise ValueError("bad length for unpad")
        pad = data[-1]
        if pad < 1 or pad > bs:
            raise ValueError("bad padding len %d" % pad)
        if data[-pad:] != bytes([pad]) * pad:
            raise ValueError("bad padding bytes")
        return data[:-pad]

    @staticmethod
    def clean_b64(s):
        return "".join(s.split())

    @classmethod
    def decrypt_blob(cls, b64text, keys=None):
        raw = cls.clean_b64(b64text)
        raw += "=" * (-len(raw) % 4)
        try:
            ct = base64.b64decode(raw)
        except (binascii.Error, ValueError) as e:
            raise ValueError("base64 decode failed: %s" % e)

        last = None
        for k in (keys or KEYS):
            kb = k.encode("utf-8")
            if len(kb) not in (16, 24, 32):
                continue
            try:
                pt = cls.aes_ecb_decrypt(ct, kb)
                return cls.pkcs7_unpad(pt), k
            except Exception as e:
                last = e
                continue
        raise ValueError("no key matched (%s)" % last)

    @classmethod
    def decrypt_link(cls, link, keys=None):
        link = link.strip()
        proto, payload = None, link
        if "://" in link:
            scheme, rest = link.split("://", 1)
            if scheme.startswith("nm-"):
                proto = scheme[3:]
                payload = rest
            elif scheme.startswith("nm"):
                proto = scheme[2:].lstrip("-")
                payload = rest
        pt, key = cls.decrypt_blob(payload, keys)
        text = pt.decode("utf-8", "replace").replace("\x00", "")
        if proto:
            text = proto + "://" + text
        return text, key


class APIClient:
    """Handles API calls to waledpro.com for tunnel app decryption"""

    @staticmethod
    def api_call(path, payload, timeout=180):
        req = urllib.request.Request(
            API_BASE + path,
            data=json.dumps(payload).encode(),
            headers={
                "Content-Type": "application/json",
                "x-app-version": "1.9.7",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                              "AppleWebKit/537.36 (KHTML, like Gecko) "
                              "Chrome/126.0 Safari/537.36"
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode())


class AppCard(MDCard):
    app_name = StringProperty("")
    app_key = StringProperty("")
    app_icon = StringProperty("server")
    icon_color = ListProperty([1, 1, 1, 1])
    app_description = StringProperty("")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.bind(on_release=self.on_card_click)

    def on_card_click(self, *args):
        app = MDApp.get_running_app()
        if self.app_key == "hat":
            app.switch_screen("hat")
        else:
            app.decrypt_tunnel_app(self.app_key, self.app_name)


class DecryptScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "decrypt"

    def on_text_change(self, text):
        pass

    def decrypt_nm(self):
        app = MDApp.get_running_app()
        text = self.ids.nm_input.text.strip()
        if not text:
            toast("أدخل رابط أو نص مشفر")
            return

        # Run in background thread
        threading.Thread(target=self._decrypt_worker, args=(text,), daemon=True).start()
        app.show_loading("جاري فك التشفير محلياً...")

    def _decrypt_worker(self, text):
        try:
            tokens = text.replace("\n", " ").split()
            links = [
                t.strip("\"'`,;")
                for t in tokens
                if t.startswith("nm-") and "://" in t
            ]

            if not links:
                # Try as raw base64 blob
                if len(text) > 20 and all(c.isalnum() or c in "+/=\n\r " for c in text):
                    pt, key = CryptoEngine.decrypt_blob(text, KEYS)
                    out = pt.decode("utf-8", "replace").replace("\x00", "")
                    self.update_result(out)
                    return
                self.show_error("أرسل رابط nm- أو نص مشفر")
                return

            results = []
            for lk in links:
                try:
                    dec, key = CryptoEngine.decrypt_link(lk, KEYS)
                    results.append(dec)
                except Exception as e:
                    results.append("فشل: %s" % e)

            self.update_result("\n\n".join(results))
        except Exception as e:
            self.show_error(str(e))

    @mainthread
    def update_result(self, text):
        app = MDApp.get_running_app()
        app.hide_loading()
        self.ids.nm_result.text = text
        # Add to history
        app.add_to_history("NM Decrypt", text[:100] + "..." if len(text) > 100 else text)
        toast("تم فك التشفير بنجاح")

    @mainthread
    def show_error(self, msg):
        app = MDApp.get_running_app()
        app.hide_loading()
        toast("خطأ: %s" % msg[:100])

    def copy_result(self):
        from kivy.core.clipboard import Clipboard
        Clipboard.copy(self.ids.nm_result.text)
        toast("تم النسخ إلى الحافظة")

    def save_result(self):
        app = MDApp.get_running_app()
        app.file_manager.show(os.path.expanduser("~"))
        app.save_mode = "nm_result"


class TunnelScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "tunnel"

    def on_enter(self):
        self.build_apps_grid()

    def build_apps_grid(self):
        grid = self.ids.apps_grid
        grid.clear_widgets()

        # Icon mapping for different apps
        icons = {
            "mnr": "lan",
            "abo": "shield-vpn",
            "hamo": "rocket",
            "hat": "file-cog",
            "apna": "cellphone-link",
            "mx": "cog",
            "mtm": "layers",
            "fx": "flash",
            "trm": "route",
            "tss": "security-network",
            "oc": "window-open",
            "wolf": "wolf",
        }

        colors = [
            [0.2, 0.6, 1, 1],   # Blue
            [0.2, 0.8, 0.4, 1], # Green
            [1, 0.6, 0.2, 1],   # Orange
            [0.6, 0.2, 0.8, 1], # Purple
            [0.9, 0.3, 0.3, 1], # Red
            [0.3, 0.7, 0.7, 1], # Teal
            [0.8, 0.5, 0.2, 1], # Amber
            [0.5, 0.3, 0.8, 1], # Deep Purple
            [0.2, 0.7, 0.5, 1], # Light Green
            [0.7, 0.3, 0.6, 1], # Pink
            [0.4, 0.5, 0.8, 1], # Indigo
            [0.6, 0.4, 0.2, 1], # Brown
        ]

        for i, (key, title) in enumerate(APPS):
            card = AppCard(
                app_name=title,
                app_key=key,
                app_icon=icons.get(key, "server"),
                icon_color=colors[i % len(colors)],
                app_description="اضغط لفك التشفير",
            )
            grid.add_widget(card)


class HATScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "hat"
        self.selected_file = None

    def pick_hat_file(self):
        app = MDApp.get_running_app()
        app.file_manager.show(os.path.expanduser("~"))
        app.save_mode = "hat_file"

    def decrypt_hat(self, file_path):
        app = MDApp.get_running_app()
        app.show_loading("جاري فك ملف HA Tunnel...")
        self.ids.hat_progress.active = True
        self.ids.hat_status.text = "جاري رفع الملف وفك التشفير..."

        threading.Thread(target=self._decrypt_hat_worker, args=(file_path,), daemon=True).start()

    def _decrypt_hat_worker(self, file_path):
        try:
            with open(file_path, "rb") as f:
                raw = f.read()

            payload = APIClient.api_call("/decrypt_hat", {
                "key": API_KEY,
                "file": base64.b64encode(raw).decode()
            })

            if not payload.get("ok"):
                raise RuntimeError(payload.get("error", "unknown"))

            data = payload["data"]
            zip_data = base64.b64decode(data["zip"])

            # Save zip file
            output_path = os.path.join(os.path.expanduser("~"), "HA_Tunnel_Plus_hat.zip")
            with open(output_path, "wb") as f:
                f.write(zip_data)

            self.on_success(output_path, data)
        except Exception as e:
            log.error("hat failed: %s", e)
            self.on_error(str(e))

    @mainthread
    def on_success(self, output_path, data):
        app = MDApp.get_running_app()
        app.hide_loading()
        self.ids.hat_progress.active = False
        self.ids.hat_status.text = "✅ تم بنجاح! الملف محفوظ في: %s" % output_path
        toast("تم فك ملف HA Tunnel بنجاح")
        app.add_to_history("HA Tunnel Decrypt", output_path)

    @mainthread
    def on_error(self, error):
        app = MDApp.get_running_app()
        app.hide_loading()
        self.ids.hat_progress.active = False
        self.ids.hat_status.text = "❌ فشل: %s" % error[:150]
        toast("فشل فك الملف: %s" % error[:100])


class HistoryScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "history"

    def on_enter(self):
        self.refresh_history()

    def refresh_history(self):
        app = MDApp.get_running_app()
        history = app.get_history()
        self.ids.history_list.clear_widgets()

        for item in reversed(history):  # Latest first
            list_item = TwoLineListItem(
                text=item["title"],
                secondary_text=item["detail"],
                on_release=lambda x, i=item: self.show_detail(i),
            )
            self.ids.history_list.add_widget(list_item)

    def show_detail(self, item):
        dialog = MDDialog(
            title=item["title"],
            text=item["detail"],
            buttons=[
                MDFlatButton(text="إغلاق", on_release=lambda x: dialog.dismiss()),
                MDFlatButton(text="نسخ", on_release=lambda x: self.copy_detail(item["detail"])),
            ],
        )
        dialog.open()

    def copy_detail(self, text):
        from kivy.core.clipboard import Clipboard
        Clipboard.copy(text)
        toast("تم النسخ")

    def clear_history(self):
        app = MDApp.get_running_app()
        app.clear_history()
        self.refresh_history()
        toast("تم مسح السجل")


class SettingsScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "settings"

    def on_enter(self):
        self.load_keys()

    def load_keys(self):
        container = self.ids.keys_container
        container.clear_widgets()

        for i, key in enumerate(KEYS):
            chip = MDChip(
                text=key,
                icon="key",
                on_release=lambda x, k=key: self.copy_key(k),
            )
            container.add_widget(chip)

    def copy_key(self, key):
        from kivy.core.clipboard import Clipboard
        Clipboard.copy(key)
        toast("تم نسخ المفتاح: %s" % key)


class LoadingOverlay(MDCard):
    def set_text(self, text):
        self.ids.loading_text.text = text


class TunnelToolsApp(MDApp):
    is_dark_mode = BooleanProperty(False)
    save_mode = StringProperty("")
    file_manager = None
    loading_dialog = None

    def build(self):
        self.theme_cls.theme_style = "Light"
        self.theme_cls.primary_palette = "Blue"
        self.theme_cls.accent_palette = "Teal"
        self.theme_cls.material_style = "M3"

        # Initialize file manager
        self.file_manager = MDFileManager(
            exit_manager=self.exit_file_manager,
            select_path=self.select_path,
            preview=True,
        )

        # Initialize history
        self.history = []
        self.load_history()

        # Create screen manager
        sm = ScreenManager()
        sm.add_widget(DecryptScreen())
        sm.add_widget(TunnelScreen())
        sm.add_widget(HATScreen())
        sm.add_widget(HistoryScreen())
        sm.add_widget(SettingsScreen())

        # Main layout with navigation drawer
        from kivymd.uix.navigationdrawer import MDNavigationDrawer, MDNavigationDrawerMenu
        from kivymd.uix.list import MDNavigationDrawerItem

        main_layout = MDBoxLayout(orientation='vertical')

        # Navigation drawer
        self.nav_drawer = MDNavigationDrawer(
            MDNavigationDrawerMenu(
                MDNavigationDrawerItem(
                    text="فك روابط NM",
                    icon="link-variant",
                    on_release=lambda x: self.switch_screen("decrypt"),
                ),
                MDNavigationDrawerItem(
                    text="فك تطبيقات التانل",
                    icon="server",
                    on_release=lambda x: self.switch_screen("tunnel"),
                ),
                MDNavigationDrawerItem(
                    text="سجل العمليات",
                    icon="history",
                    on_release=lambda x: self.switch_screen("history"),
                ),
                MDNavigationDrawerItem(
                    text="الإعدادات",
                    icon="cog",
                    on_release=lambda x: self.switch_screen("settings"),
                ),
            ),
            radius=(0, 16, 16, 0),
        )

        main_layout.add_widget(self.nav_drawer)
        main_layout.add_widget(sm)

        self.screen_manager = sm
        return main_layout

    def on_start(self):
        # Set window size for desktop testing
        if not kivy.utils.platform == 'android':
            Window.size = (400, 700)

    def switch_screen(self, screen_name):
        self.screen_manager.current = screen_name
        self.nav_drawer.set_state("close")

    def open_drawer(self):
        self.nav_drawer.set_state("open")

    def show_loading(self, text="جاري المعالجة..."):
        if self.loading_dialog:
            self.loading_dialog.dismiss()

        self.loading_dialog = MDDialog(
            type="custom",
            content_cls=LoadingOverlay(),
            auto_dismiss=False,
        )
        self.loading_dialog.content_cls.set_text(text)
        self.loading_dialog.open()

    def hide_loading(self):
        if self.loading_dialog:
            self.loading_dialog.dismiss()
            self.loading_dialog = None

    def show_info_dialog(self, mode):
        texts = {
            "nm_decrypt": "فك تشفير روابط NM محلياً باستخدام مفاتيح AES-ECB متعددة.\nيدعم: nm-ssh، nm-v2ray، nm-trojan، nm-vless، nm-shadowsocks، إلخ.\nكما يدعم النصوص المشفرة Base64 مباشرة.",
            "tunnel": "فك تشفير تطبيقات التانل عبر API خارجي.\nيدعم: MNR، AboWaged، Hamo، HA Tunnel، APNA، Mx، MTM، Fx، TRM، TSS، Open Custom، Wolf.",
            "hat": "فك ملفات HA Tunnel Plus (.hat) واستخراج إعدادات VPN.\nيتم رفع الملف للخادم وفك تشفيره ثم إرجاع ملف ZIP بالإعدادات.",
        }
        dialog = MDDialog(
            title="معلومات",
            text=texts.get(mode, ""),
            buttons=[MDFlatButton(text="حسناً", on_release=lambda x: dialog.dismiss())],
        )
        dialog.open()

    def decrypt_tunnel_app(self, key, title):
        self.show_loading("جاري الفك على السيرفر: %s..." % title)
        threading.Thread(target=self._decrypt_tunnel_worker, args=(key, title), daemon=True).start()

    def _decrypt_tunnel_worker(self, key, title):
        try:
            payload = APIClient.api_call("/decrypt", {"key": API_KEY, "app": key})
            if not payload.get("ok"):
                raise RuntimeError(payload.get("error", "unknown"))

            data = payload["data"]
            zip_data = base64.b64decode(data["zip"])

            output_path = os.path.join(os.path.expanduser("~"), "%s.zip" % data.get("name", key))
            with open(output_path, "wb") as f:
                f.write(zip_data)

            self.on_tunnel_success(output_path, data, title)
        except Exception as e:
            log.error("decrypt %s failed: %s", key, e)
            self.on_tunnel_error(str(e), title)

    @mainthread
    def on_tunnel_success(self, output_path, data, title):
        self.hide_loading()
        toast("تم فك %s بنجاح!" % title)
        self.add_to_history("Tunnel Decrypt: %s" % title, "الإصدار: %s\nمحفوظ في: %s" % (data.get("version", "?"), output_path))

        # Show success dialog
        dialog = MDDialog(
            title="✅ تم بنجاح",
            text="تم فك تطبيق %s\nالإصدار: %s\n\nالملف محفوظ في:\n%s" % (title, data.get("version", "?"), output_path),
            buttons=[
                MDFlatButton(text="إغلاق", on_release=lambda x: dialog.dismiss()),
                MDRaisedButton(text="فتح المجلد", on_release=lambda x: self.open_folder(output_path)),
            ],
        )
        dialog.open()

    @mainthread
    def on_tunnel_error(self, error, title):
        self.hide_loading()
        toast("فشل فك %s: %s" % (title, error[:100]))
        dialog = MDDialog(
            title="❌ فشل الفك",
            text="فشل فك تطبيق %s:\n%s" % (title, error[:200]),
            buttons=[MDFlatButton(text="حسناً", on_release=lambda x: dialog.dismiss())],
        )
        dialog.open()

    def open_folder(self, path):
        import subprocess
        folder = os.path.dirname(path)
        try:
            if kivy.utils.platform == 'android':
                # Android: use intent
                from jnius import autoclass
                Intent = autoclass('android.content.Intent')
                Uri = autoclass('android.net.Uri')
                File = autoclass('java.io.File')
                PythonActivity = autoclass('org.kivy.android.PythonActivity')

                intent = Intent(Intent.ACTION_VIEW)
                file_obj = File(folder)
                uri = Uri.fromFile(file_obj)
                intent.setDataAndType(uri, "resource/folder")
                intent.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
                PythonActivity.mActivity.startActivity(intent)
            else:
                # Desktop
                subprocess.run(['xdg-open', folder] if sys.platform != 'win32' else ['explorer', folder])
        except Exception as e:
            toast("تعذر فتح المجلد: %s" % e)

    def exit_file_manager(self, *args):
        self.file_manager.close()

    def select_path(self, path):
        self.file_manager.close()
        if self.save_mode == "nm_result":
            self.save_nm_result(path)
        elif self.save_mode == "hat_file":
            hat_screen = self.screen_manager.get_screen("hat")
            hat_screen.decrypt_hat(path)
        self.save_mode = ""

    def save_nm_result(self, path):
        if os.path.isdir(path):
            path = os.path.join(path, "nm_decrypt_result.txt")
        elif not path.endswith(".txt"):
            path += ".txt"

        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(self.screen_manager.get_screen("decrypt").ids.nm_result.text)
            toast("تم الحفظ في: %s" % path)
        except Exception as e:
            toast("فشل الحفظ: %s" % e)

    def add_to_history(self, title, detail):
        from datetime import datetime
        self.history.append({
            "title": title,
            "detail": detail,
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        })
        # Keep only last 100 items
        if len(self.history) > 100:
            self.history = self.history[-100:]
        self.save_history()

    def get_history(self):
        return self.history

    def clear_history(self):
        self.history = []
        self.save_history()

    def save_history(self):
        try:
            history_file = os.path.join(os.path.expanduser("~"), ".tunnel_tools_history.json")
            with open(history_file, "w", encoding="utf-8") as f:
                json.dump(self.history, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def load_history(self):
        try:
            history_file = os.path.join(os.path.expanduser("~"), ".tunnel_tools_history.json")
            if os.path.exists(history_file):
                with open(history_file, "r", encoding="utf-8") as f:
                    self.history = json.load(f)
        except Exception:
            self.history = []

    def toggle_dark_mode(self, active):
        self.is_dark_mode = active
        self.theme_cls.theme_style = "Dark" if active else "Light"
        toast("تم تفعيل الوضع %s" % ("الداكن" if active else "الفاتح"))


if __name__ == "__main__":
    TunnelToolsApp().run()