from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path

from PyQt6.QtCore import QSettings, Qt
from PyQt6.QtGui import (
    QAction,
    QIcon,
    QKeySequence,
    QShortcut,
    QTextCursor,
    QTextDocument,
)
from PyQt6.QtWidgets import (
    QApplication,
    QDialog,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from .crypto import CryptoError, decrypt_text, encrypt_text, is_encrypted
from .editor import CodeEditor
from .theme import apply_theme


PROJECT_ROOT = Path(__file__).resolve().parent.parent
ICON_PATH = PROJECT_ROOT / "assets" / "gnotes.svg"


class NotesWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.settings = QSettings("gnotes", "gnotes")
        stored_dir = self.settings.value(
            "notes_dir",
            str(Path.home() / "Documents" / "GNOTES"),
        )
        self.default_dir = Path(str(stored_dir)).expanduser()
        stored_stealth = self.settings.value("stealth_mode", True)
        if isinstance(stored_stealth, bool):
            self.stealth_mode = stored_stealth
        else:
            self.stealth_mode = str(stored_stealth).lower() not in (
                "0",
                "false",
                "no",
                "",
            )
        self.current_path: Path | None = None
        self.encrypted = False
        self.passphrase: str | None = None
        self.dirty = False
        self._loading = False
        self.setWindowTitle("GNOTES // UNTITLED")
        self.resize(1160, 720)
        self.setMinimumSize(760, 480)
        if ICON_PATH.exists():
            self.setWindowIcon(QIcon(str(ICON_PATH)))
        self._build_ui()
        self._build_shortcuts()
        self._update_all()
        self._center_window()

    def _build_ui(self) -> None:
        central = QWidget()
        outer = QVBoxLayout(central)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        header = QFrame()
        header.setObjectName("Header")
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(18, 14, 18, 12)
        header_layout.setSpacing(8)

        top_row = QHBoxLayout()
        top_row.setSpacing(12)
        brand_box = QVBoxLayout()
        brand_box.setSpacing(0)
        brand = QLabel("▚ GNOTES")
        brand.setObjectName("Brand")
        self.sub_brand = QLabel("// GABRIEL NOTES // LOCAL MEMORY")
        self.sub_brand.setObjectName("SubBrand")
        brand_box.addWidget(brand)
        brand_box.addWidget(self.sub_brand)
        top_row.addLayout(brand_box)
        top_row.addStretch(1)
        self.config_button = QPushButton("CONFIG")
        self.config_button.setObjectName("ConfigButton")
        self.config_button.setCursor(Qt.CursorShape.PointingHandCursor)
        config_menu = QMenu(self.config_button)
        self.stealth_action = QAction("Modo furtivo", self)
        self.stealth_action.setCheckable(True)
        self.stealth_action.setChecked(self.stealth_mode)
        self.stealth_action.toggled.connect(self.set_stealth_mode)
        config_menu.addAction(self.stealth_action)
        config_menu.addSeparator()
        folder_action = QAction("Pasta de notas...", self)
        folder_action.triggered.connect(self.choose_folder)
        config_menu.addAction(folder_action)
        config_menu.addSeparator()
        quit_action = QAction("Sair", self)
        quit_action.triggered.connect(self.close)
        config_menu.addAction(quit_action)
        self.config_button.setMenu(config_menu)
        top_row.addWidget(self.config_button)
        self.state_label = QLabel("[ PLAINTEXT ]")
        self.state_label.setObjectName("State")
        self.state_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.state_label.setProperty("encrypted", False)
        top_row.addWidget(self.state_label)
        header_layout.addLayout(top_row)

        path_row = QHBoxLayout()
        path_row.setSpacing(12)
        self.path_label = QLabel("// UNTITLED")
        self.path_label.setObjectName("PathLabel")
        self.path_label.setSizePolicy(
            QSizePolicy.Policy.Ignored,
            QSizePolicy.Policy.Preferred,
        )
        self.path_label.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        self.mode_label = QLabel("// LOCAL NOTE // PLAINTEXT")
        self.mode_label.setObjectName("Mode")
        path_row.addWidget(self.path_label, 1)
        path_row.addWidget(self.mode_label, 0)
        header_layout.addLayout(path_row)

        button_row = QHBoxLayout()
        button_row.setSpacing(6)
        self.new_button = self._make_button("NOVO", self.new_note)
        self.open_button = self._make_button("ABRIR", self.open_note)
        self.save_button = self._make_button("SALVAR", self.save_note)
        self.save_as_button = self._make_button("SALVAR COMO", self.save_as)
        self.folder_button = self._make_button("PASTA", self.choose_folder)
        for button in (
            self.new_button,
            self.open_button,
            self.save_button,
            self.save_as_button,
            self.folder_button,
        ):
            button_row.addWidget(button)
        button_row.addStretch(1)
        self.search_button = self._make_button("BUSCAR", self.show_search)
        self.clear_button = self._make_button("LIMPAR", self.clear_note)
        self.crypt_button = self._make_button(
            "CRIPTOGRAFAR",
            self.toggle_encryption,
            "CryptButton",
        )
        self.crypt_button.setProperty("encrypted", False)
        button_row.addWidget(self.search_button)
        button_row.addWidget(self.clear_button)
        button_row.addWidget(self.crypt_button)
        header_layout.addLayout(button_row)

        self.search_bar = QFrame()
        self.search_bar.setObjectName("SearchBar")
        self.search_bar.setVisible(False)
        search_layout = QHBoxLayout(self.search_bar)
        search_layout.setContentsMargins(18, 8, 18, 8)
        search_layout.setSpacing(8)
        search_prefix = QLabel("BUSCAR //")
        search_prefix.setObjectName("Status")
        self.search_input = QLineEdit()
        self.search_input.setObjectName("SearchInput")
        self.search_input.setPlaceholderText("texto para localizar...")
        self.search_input.setClearButtonEnabled(True)
        previous_button = self._make_button("<", self.find_previous)
        next_button = self._make_button(">", self.find_next)
        close_button = self._make_button("X", self.hide_search)
        for button in (previous_button, next_button, close_button):
            button.setFixedWidth(34)
        search_layout.addWidget(search_prefix)
        search_layout.addWidget(self.search_input, 1)
        search_layout.addWidget(previous_button)
        search_layout.addWidget(next_button)
        search_layout.addWidget(close_button)
        self.search_input.returnPressed.connect(self.find_next)

        self.editor = CodeEditor()
        self.editor.setObjectName("Editor")
        self.editor.textChanged.connect(self._on_text_changed)
        self.editor.cursorPositionChanged.connect(self._update_status)

        status_bar = QFrame()
        status_bar.setObjectName("StatusBar")
        status_layout = QHBoxLayout(status_bar)
        status_layout.setContentsMargins(18, 5, 18, 5)
        status_layout.setSpacing(12)
        self.status_label = QLabel(
            "LINE 0001  COL 001  WORDS 0000  CHARS 00000  BLOCKS 0001"
        )
        self.status_label.setObjectName("Status")
        self.status_label.setSizePolicy(
            QSizePolicy.Policy.Ignored,
            QSizePolicy.Policy.Preferred,
        )
        self.mode_label = QLabel("// AES-256-CBC + HMAC-SHA256")
        self.mode_label.setObjectName("Mode")
        status_layout.addWidget(self.status_label, 1)
        status_layout.addWidget(self.mode_label, 0)

        outer.addWidget(header)
        outer.addWidget(self.search_bar)
        outer.addWidget(self.editor, 1)
        outer.addWidget(status_bar)
        self.setCentralWidget(central)

    def _make_button(self, text: str, slot, name: str = "") -> QPushButton:
        button = QPushButton(text)
        if name:
            button.setObjectName(name)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.clicked.connect(slot)
        return button

    def _build_shortcuts(self) -> None:
        bindings = (
            ("Ctrl+N", self.new_note),
            ("Ctrl+O", self.open_note),
            ("Ctrl+S", self.save_note),
            ("Ctrl+Shift+S", self.save_as),
            ("Ctrl+F", self.show_search),
            ("Ctrl+L", self.clear_note),
            ("Ctrl+E", self.toggle_encryption),
            ("Ctrl+Q", self.close),
            ("F3", self.find_next),
            ("Shift+F3", self.find_previous),
            ("Escape", self.hide_search),
        )
        for sequence, slot in bindings:
            shortcut = QShortcut(QKeySequence(sequence), self)
            shortcut.activated.connect(slot)

    def _center_window(self) -> None:
        screen = QApplication.primaryScreen()
        if not screen:
            return
        available = screen.availableGeometry()
        frame = self.frameGeometry()
        frame.moveCenter(available.center())
        self.move(frame.topLeft())

    def set_stealth_mode(self, enabled: bool) -> None:
        self.stealth_mode = bool(enabled)
        self.settings.setValue("stealth_mode", self.stealth_mode)
        self.settings.sync()
        self._update_all()

    def _update_all(self) -> None:
        self.editor.setReadOnly(self.encrypted)
        self.state_label.setText("[ ENCRYPTED ]" if self.encrypted else "[ PLAINTEXT ]")
        self.state_label.setProperty("encrypted", self.encrypted)
        self.state_label.setVisible(not self.stealth_mode)
        self.crypt_button.setText(
            "DESCRIPTOGRAFAR" if self.encrypted else "CRIPTOGRAFAR"
        )
        self.crypt_button.setProperty("encrypted", self.encrypted)
        self.crypt_button.setVisible(not self.stealth_mode)
        self.mode_label.setVisible(not self.stealth_mode)
        self.sub_brand.setText(
            "// GABRIEL NOTES // LOCAL MEMORY"
            if self.stealth_mode
            else "// GABRIEL NOTES // LOCAL ENCRYPTED MEMORY"
        )
        self._repolish(self.state_label)
        self._repolish(self.crypt_button)
        if self.current_path:
            self.path_label.setText(f"// {self.current_path}")
            self.path_label.setToolTip(str(self.current_path))
        else:
            self.path_label.setText("// UNTITLED")
            self.path_label.setToolTip("")
        self.mode_label.setText(
            "// CIPHER: AES-256-CBC + HMAC-SHA256"
            if self.encrypted
            else "// LOCAL NOTE // PLAINTEXT"
        )
        self._update_status()
        self._update_title()

    def _repolish(self, widget: QWidget) -> None:
        widget.style().unpolish(widget)
        widget.style().polish(widget)
        widget.update()

    def _update_status(self) -> None:
        text = self.editor.toPlainText()
        cursor = self.editor.textCursor()
        line = cursor.blockNumber() + 1
        column = cursor.positionInBlock() + 1
        words = len(text.split())
        characters = len(text)
        blocks = self.editor.blockCount()
        self.status_label.setText(
            f"LINE {line:04d}  COL {column:03d}  WORDS {words:04d}  "
            f"CHARS {characters:05d}  BLOCKS {blocks:04d}"
        )

    def _update_title(self) -> None:
        name = self.current_path.name if self.current_path else "UNTITLED"
        mark = " *" if self.dirty else ""
        if self.stealth_mode:
            self.setWindowTitle(f"GNOTES // {name}{mark}")
            return
        mode = "ENCRYPTED" if self.encrypted else "PLAINTEXT"
        self.setWindowTitle(f"GNOTES // {name} // {mode}{mark}")

    def _on_text_changed(self) -> None:
        if self._loading:
            return
        self.dirty = True
        self._update_title()
        self._update_status()

    def _confirm_discard(self) -> bool:
        if not self.dirty:
            return True
        choice = QMessageBox.question(
            self,
            "ALTERAÇÕES NÃO SALVAS",
            "Existem alterações não salvas nesta nota.",
            QMessageBox.StandardButton.Save
            | QMessageBox.StandardButton.Discard
            | QMessageBox.StandardButton.Cancel,
            QMessageBox.StandardButton.Save,
        )
        if choice == QMessageBox.StandardButton.Save:
            return self.save_note()
        return choice == QMessageBox.StandardButton.Discard

    def _startup_directory(self) -> Path:
        if self.default_dir.exists():
            return self.default_dir
        return Path.home()

    def _file_dialog(
        self,
        title: str,
        mode: QFileDialog.FileMode,
        name_filter: str,
        start_path: Path,
        accept_mode: QFileDialog.AcceptMode | None = None,
    ) -> str | None:
        dialog = QFileDialog(self, title, str(start_path), name_filter)
        dialog.setFileMode(mode)
        dialog.setOption(QFileDialog.Option.DontUseNativeDialog, True)
        if accept_mode is not None:
            dialog.setAcceptMode(accept_mode)
        if mode == QFileDialog.FileMode.Directory:
            dialog.setOption(QFileDialog.Option.ShowDirsOnly, True)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return None
        selected = dialog.selectedFiles()
        return selected[0] if selected else None

    def new_note(self) -> None:
        if not self._confirm_discard():
            return
        self._loading = True
        self.editor.clear()
        self._loading = False
        self.current_path = None
        self.encrypted = False
        self.dirty = False
        self._update_all()
        self.editor.setFocus()

    def open_note(self) -> None:
        if not self._confirm_discard():
            return
        path = self._file_dialog(
            "ABRIR NOTA",
            QFileDialog.FileMode.ExistingFile,
            "Notas (*.txt *.md *.note);;Todos (*)",
            self._startup_directory(),
        )
        if not path:
            return
        try:
            text = Path(path).read_text(encoding="utf-8", errors="replace")
        except OSError as exc:
            QMessageBox.critical(self, "ERRO AO ABRIR", str(exc))
            return
        encrypted = is_encrypted(text)
        self._loading = True
        self.editor.setPlainText(text)
        self._loading = False
        self.current_path = Path(path)
        self.encrypted = encrypted
        self.dirty = False
        self._update_all()
        self.editor.setFocus()

    def save_note(self) -> bool:
        if self.current_path is None:
            return self.save_as()
        return self._write_current()

    def _write_current(self) -> bool:
        if self.current_path is None:
            return False
        try:
            self.current_path.parent.mkdir(parents=True, exist_ok=True)
            self.current_path.write_text(
                self.editor.toPlainText(),
                encoding="utf-8",
            )
        except OSError as exc:
            QMessageBox.critical(self, "ERRO AO SALVAR", str(exc))
            return False
        self.dirty = False
        self._update_all()
        return True

    def save_as(self) -> bool:
        if self.current_path:
            filename = self.current_path.name
        else:
            filename = f"nota-{datetime.now().strftime('%Y%m%d-%H%M')}.txt"
        start_path = self.default_dir / filename
        path = self._file_dialog(
            "SALVAR NOTA COMO",
            QFileDialog.FileMode.AnyFile,
            "Notas (*.txt);;Markdown (*.md);;Todos (*)",
            start_path,
            QFileDialog.AcceptMode.AcceptSave,
        )
        if not path:
            return False
        target = Path(path)
        if target.suffix == "":
            target = target.with_suffix(".txt")
        self.current_path = target
        self.dirty = True
        return self._write_current()

    def choose_folder(self) -> None:
        path = self._file_dialog(
            "PASTA PADRÃO DE NOTAS",
            QFileDialog.FileMode.Directory,
            "",
            self._startup_directory(),
        )
        if not path:
            return
        self.default_dir = Path(path)
        self.settings.setValue("notes_dir", str(self.default_dir))
        self.settings.sync()
        self.mode_label.setText(f"// PASTA: {self.default_dir}")

    def clear_note(self) -> None:
        if not self._confirm_discard():
            return
        self._loading = True
        self.editor.clear()
        self._loading = False
        self.encrypted = False
        self.dirty = True
        self._update_all()
        self.editor.setFocus()

    def _ensure_passphrase(self) -> str | None:
        if self.passphrase:
            return self.passphrase
        title = "ACESSO" if self.stealth_mode else "CHAVE DO COFRE"
        label = "Senha:" if self.stealth_mode else "Passphrase:"
        text, accepted = QInputDialog.getText(
            self,
            title,
            label,
            QLineEdit.EchoMode.Password,
        )
        if not accepted or not text:
            return None
        self.passphrase = text
        return text

    def toggle_encryption(self) -> None:
        if self.encrypted:
            self.decrypt_note()
        else:
            self.encrypt_note()

    def encrypt_note(self) -> None:
        if self.encrypted:
            return
        text = self.editor.toPlainText()
        if not text:
            message = (
                "Escreva algo antes de continuar."
                if self.stealth_mode
                else "Escreva algo antes de criptografar."
            )
            QMessageBox.information(self, "NOTA VAZIA", message)
            return
        passphrase = self._ensure_passphrase()
        if not passphrase:
            return
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            encrypted_text = encrypt_text(text, passphrase)
        except CryptoError as exc:
            if self.stealth_mode:
                QMessageBox.critical(
                    self,
                    "ERRO",
                    "Não foi possível processar o conteúdo.",
                )
            else:
                QMessageBox.critical(self, "ERRO NA CRIPTOGRAFIA", str(exc))
            return
        finally:
            QApplication.restoreOverrideCursor()
        self._loading = True
        self.editor.setPlainText(encrypted_text)
        self._loading = False
        self.encrypted = True
        self.dirty = True
        self._update_all()

    def decrypt_note(self) -> None:
        if not self.encrypted:
            return
        passphrase = self._ensure_passphrase()
        if not passphrase:
            return
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            plain_text = decrypt_text(self.editor.toPlainText(), passphrase)
        except CryptoError as exc:
            self.passphrase = None
            if self.stealth_mode:
                QMessageBox.critical(
                    self,
                    "ACESSO NEGADO",
                    "Senha incorreta ou conteúdo indisponível.",
                )
            else:
                QMessageBox.critical(self, "FALHA NA DESCRIPTOGRAFIA", str(exc))
            return
        finally:
            QApplication.restoreOverrideCursor()
        self._loading = True
        self.editor.setPlainText(plain_text)
        self._loading = False
        self.encrypted = False
        self.dirty = True
        self._update_all()

    def show_search(self) -> None:
        if self.encrypted:
            if not self.stealth_mode:
                QMessageBox.information(
                    self,
                    "NOTA CRIPTOGRAFADA",
                    "Descriptografe a nota antes de buscar.",
                )
            return
        self.search_bar.setVisible(True)
        self.search_input.setFocus()
        self.search_input.selectAll()

    def hide_search(self) -> None:
        if self.search_bar.isVisible():
            self.search_bar.setVisible(False)
            self.editor.setFocus()

    def _find(self, forward: bool) -> None:
        query = self.search_input.text().strip()
        if not query:
            return
        flags = (
            QTextDocument.FindFlag(0)
            if forward
            else QTextDocument.FindFlag.FindBackward
        )
        cursor = self.editor.textCursor()
        if cursor.hasSelection():
            if forward:
                cursor.setPosition(cursor.selectionEnd())
            else:
                cursor.setPosition(cursor.selectionStart())
        found = self.editor.document().find(query, cursor, flags)
        if found.isNull():
            wrap_cursor = QTextCursor(self.editor.document())
            if not forward:
                wrap_cursor.movePosition(QTextCursor.MoveOperation.End)
            found = self.editor.document().find(query, wrap_cursor, flags)
        if found.isNull():
            self.mode_label.setText("// BUSCA: NÃO ENCONTRADO")
            return
        self.editor.setTextCursor(found)
        self.editor.centerCursor()
        self.mode_label.setText(f"// BUSCA: {query}")

    def find_next(self) -> None:
        self._find(True)

    def find_previous(self) -> None:
        self._find(False)

    def closeEvent(self, event) -> None:
        if self._confirm_discard():
            event.accept()
        else:
            event.ignore()


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("GNOTES")
    app.setOrganizationName("gnotes")
    app.setDesktopFileName("gnotes")
    apply_theme(app)
    window = NotesWindow()
    window.show()
    return app.exec()
