import os
import sys
import subprocess
import time
from datetime import datetime
from PyQt5.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QWidget, QLabel, 
                            QListWidget, QPushButton, QSpinBox, QFileDialog, QMessageBox,
                            QComboBox, QHBoxLayout, QTabWidget, QTextEdit, QGroupBox, 
                            QFrame, QProgressBar, QScrollArea, QSizePolicy)
from PyQt5.QtPrintSupport import QPrinter, QPrintDialog, QPrinterInfo
from PyQt5.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, pyqtProperty, QSize
from PyQt5.QtGui import QFont, QPalette, QColor, QIcon, QPainter, QBrush, QLinearGradient, QPixmap, QFontDatabase
from PyPDF2 import PdfReader, PdfWriter
import tempfile
import math

class ModernButton(QPushButton):
    def __init__(self, text="", parent=None):
        super().__init__(text, parent)
        self.setCursor(Qt.PointingHandCursor)
        self.setMinimumHeight(45)
        self.setFont(QFont("Segoe UI", 10, QFont.Medium))
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Градиентный фон
        gradient = QLinearGradient(0, 0, 0, self.height())
        if self.isEnabled():
            if self.underMouse() or self.isDown():
                gradient.setColorAt(0, QColor(86, 156, 246))
                gradient.setColorAt(1, QColor(66, 133, 244))
            else:
                gradient.setColorAt(0, QColor(100, 170, 255))
                gradient.setColorAt(1, QColor(66, 133, 244))
        else:
            gradient.setColorAt(0, QColor(120, 120, 120))
            gradient.setColorAt(1, QColor(100, 100, 100))
        
        # Закругленный прямоугольник
        painter.setBrush(QBrush(gradient))
        painter.setPen(Qt.NoPen)
        painter.drawRoundedRect(0, 0, self.width(), self.height(), 8, 8)
        
        # Текст
        painter.setPen(QColor(255, 255, 255))
        painter.setFont(self.font())
        painter.drawText(self.rect(), Qt.AlignCenter, self.text())

class ModernListWidget(QListWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("""
            QListWidget {
                background-color: #2d2d2d;
                border: 1px solid #444;
                border-radius: 8px;
                padding: 8px;
                color: #e0e0e0;
                font-size: 13px;
                font-family: Segoe UI;
                outline: none;
            }
            QListWidget::item {
                background-color: #363636;
                border-radius: 6px;
                padding: 12px;
                margin: 2px;
                border: none;
            }
            QListWidget::item:selected {
                background-color: #4a90e2;
                color: white;
            }
            QListWidget::item:hover {
                background-color: #404040;
            }
        """)

class ModernSpinBox(QSpinBox):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(36)
        self.setStyleSheet("""
            QSpinBox {
                background-color: #2d2d2d;
                border: 1px solid #444;
                border-radius: 6px;
                padding: 8px 12px;
                color: #e0e0e0;
                font-size: 13px;
                font-family: Segoe UI;
                selection-background-color: #4a90e2;
            }
            QSpinBox:focus {
                border: 1px solid #4a90e2;
            }
            QSpinBox::up-button, QSpinBox::down-button {
                background-color: #404040;
                border: none;
                width: 20px;
                border-radius: 3px;
            }
            QSpinBox::up-button:hover, QSpinBox::down-button:hover {
                background-color: #4a90e2;
            }
        """)

class ModernComboBox(QComboBox):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(36)
        self.setStyleSheet("""
            QComboBox {
                background-color: #2d2d2d;
                border: 1px solid #444;
                border-radius: 6px;
                padding: 8px 12px;
                color: #e0e0e0;
                font-size: 13px;
                font-family: Segoe UI;
                selection-background-color: #4a90e2;
            }
            QComboBox:focus {
                border: 1px solid #4a90e2;
            }
            QComboBox::drop-down {
                border: none;
                width: 20px;
            }
            QComboBox::down-arrow {
                width: 12px;
                height: 12px;
            }
            QComboBox QAbstractItemView {
                background-color: #2d2d2d;
                border: 1px solid #444;
                border-radius: 6px;
                color: #e0e0e0;
                selection-background-color: #4a90e2;
            }
        """)

class ModernTextEdit(QTextEdit):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("""
            QTextEdit {
                background-color: #2d2d2d;
                border: 1px solid #444;
                border-radius: 8px;
                padding: 12px;
                color: #e0e0e0;
                font-size: 12px;
                font-family: Consolas, monospace;
            }
        """)

class PrintDialog(QMainWindow):
    def __init__(self, pdf_path, pages_to_print, copies, parent=None):
        super().__init__(parent)
        self.pdf_path = pdf_path
        self.pages_to_print = pages_to_print
        self.copies = copies
        self.setWindowTitle("Подтверждение печати")
        self.setGeometry(200, 200, 500, 500)
        self.setStyleSheet("background-color: #1e1e1e; color: #e0e0e0;")
        self.init_ui()
        
    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout()
        layout.setSpacing(16)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Заголовок
        title = QLabel("🖨️ Подтверждение печати")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("""
            QLabel {
                font-size: 20px;
                font-weight: bold;
                color: #4a90e2;
                padding: 16px;
                margin-bottom: 8px;
            }
        """)
        
        # Карточка с информацией
        info_card = QFrame()
        info_card.setStyleSheet("""
            QFrame {
                background-color: #2d2d2d;
                border: 1px solid #444;
                border-radius: 10px;
                padding: 0px;
            }
        """)
        info_layout = QVBoxLayout()
        info_layout.setSpacing(12)
        info_layout.setContentsMargins(20, 20, 20, 20)
        
        # Информация о файле
        file_info = QLabel(f"📄 {os.path.basename(self.pdf_path)}")
        file_info.setStyleSheet("font-size: 14px; font-weight: bold;")
        
        # Статистика печати
        stats_layout = QVBoxLayout()
        stats_layout.setSpacing(6)
        
        stats = [
            f"• Страниц в файле: {self.get_total_pages()}",
            f"• Будет напечатано: {self.pages_to_print} стр. × {self.copies} копий",
            f"• Всего листов: {self.pages_to_print * self.copies}",
            f"• Принтер: будет выбран в системном диалоге",
            f"• Ориентация: автоматическая (под размер стикера)",
            f"• Масштаб: на всю страницу",
            f"• Формат: все копии страницы подряд"
        ]
        
        for stat in stats:
            stat_label = QLabel(stat)
            stat_label.setStyleSheet("font-size: 13px; color: #b0b0b0;")
            stats_layout.addWidget(stat_label)
        
        # Предупреждение если много страниц
        if self.pages_to_print * self.copies > 10:
            warning = QLabel("⚠️ Печатается много страниц")
            warning.setStyleSheet("color: #ffa726; font-size: 12px; font-weight: bold; margin-top: 8px;")
            stats_layout.addWidget(warning)
        
        info_layout.addWidget(file_info)
        info_layout.addLayout(stats_layout)
        info_card.setLayout(info_layout)
        
        # Кнопки
        button_layout = QHBoxLayout()
        button_layout.setSpacing(12)
        
        self.print_btn = ModernButton("🖨️ Открыть окно печати")
        self.print_btn.clicked.connect(self.accept_print)
        
        self.cancel_btn = ModernButton("Отмена")
        self.cancel_btn.clicked.connect(self.reject_print)
        
        button_layout.addWidget(self.print_btn)
        button_layout.addWidget(self.cancel_btn)
        
        layout.addWidget(title)
        layout.addWidget(info_card)
        layout.addStretch()
        layout.addLayout(button_layout)
        
        central_widget.setLayout(layout)
    
    def get_total_pages(self):
        """Возвращает общее количество страниц в PDF"""
        try:
            with open(self.pdf_path, 'rb') as file:
                pdf = PdfReader(file)
                return len(pdf.pages)
        except:
            return "?"
    
    def accept_print(self):
        self.close()
        self.parent().confirm_print()
    
    def reject_print(self):
        self.close()
        self.parent().cancel_print()

class PDFPagePrinter(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PDF Sticker Printer")
        self.setGeometry(100, 100, 1000, 700)
        
        # Папки для хранения файлов
        self.source_folder = "pdf_source"
        self.processed_folder = "pdf_processed"
        self.printed_folder = "pdf_printed"
        
        # Создаем папки, если они не существуют
        os.makedirs(self.source_folder, exist_ok=True)
        os.makedirs(self.processed_folder, exist_ok=True)
        os.makedirs(self.printed_folder, exist_ok=True)
        
        # Переменные для управления печатью
        self.current_print_job = None
        self.retry_count = 0
        self.max_retries = 3
        self.print_dialog = None
        
        # Устанавливаем темную тему
        self.set_dark_theme()
        self.init_ui()
        self.update_file_list()
        self.update_printed_list()
    
    def set_dark_theme(self):
        """Устанавливает темную тему для приложения"""
        dark_palette = QPalette()
        dark_palette.setColor(QPalette.Window, QColor(25, 25, 25))
        dark_palette.setColor(QPalette.WindowText, QColor(240, 240, 240))
        dark_palette.setColor(QPalette.Base, QColor(35, 35, 35))
        dark_palette.setColor(QPalette.AlternateBase, QColor(45, 45, 45))
        dark_palette.setColor(QPalette.ToolTipBase, QColor(240, 240, 240))
        dark_palette.setColor(QPalette.ToolTipText, QColor(240, 240, 240))
        dark_palette.setColor(QPalette.Text, QColor(240, 240, 240))
        dark_palette.setColor(QPalette.Button, QColor(45, 45, 45))
        dark_palette.setColor(QPalette.ButtonText, QColor(240, 240, 240))
        dark_palette.setColor(QPalette.BrightText, QColor(255, 255, 255))
        dark_palette.setColor(QPalette.Highlight, QColor(74, 144, 226))
        dark_palette.setColor(QPalette.HighlightedText, QColor(255, 255, 255))
        
        self.setPalette(dark_palette)
        self.setStyleSheet("""
            QMainWindow {
                background-color: #191919;
                color: #f0f0f0;
                font-family: Segoe UI;
            }
            QTabWidget::pane {
                border: none;
                background-color: #1e1e1e;
            }
            QTabWidget::tab-bar {
                alignment: center;
            }
            QTabBar::tab {
                background-color: #2d2d2d;
                color: #b0b0b0;
                padding: 12px 24px;
                margin: 2px;
                border: none;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
                font-family: Segoe UI;
                font-size: 13px;
                font-weight: medium;
            }
            QTabBar::tab:selected {
                background-color: #4a90e2;
                color: white;
            }
            QTabBar::tab:hover {
                background-color: #3d3d3d;
            }
            QGroupBox {
                font-family: Segoe UI;
                font-size: 14px;
                font-weight: medium;
                color: #4a90e2;
                border: 1px solid #444;
                border-radius: 8px;
                margin-top: 12px;
                padding-top: 12px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 8px 0 8px;
            }
            QLabel {
                font-family: Segoe UI;
                color: #e0e0e0;
                font-size: 13px;
            }
        """)
    
    def init_ui(self):
        # Создаем вкладки
        self.tabs = QTabWidget()
        self.tabs.setFont(QFont("Segoe UI", 10))
        
        # Вкладка для печати
        self.print_tab = QWidget()
        self.setup_print_tab()
        
        # Вкладка для распечатанных стикеров
        self.printed_tab = QWidget()
        self.setup_printed_tab()
        
        self.tabs.addTab(self.print_tab, "🖨️ Печать")
        self.tabs.addTab(self.printed_tab, "📋 История")
        
        self.setCentralWidget(self.tabs)
        
        # Добавляем обработчик изменения вкладок
        self.tabs.currentChanged.connect(self.on_tab_changed)
    
    def setup_print_tab(self):
        """Настраивает вкладку для печати"""
        layout = QVBoxLayout()
        layout.setSpacing(16)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Заголовок
        title_label = QLabel("🎯 Печать стикеров")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("""
            QLabel {
                font-size: 18px;
                font-weight: bold;
                color: #4a90e2;
                padding: 16px;
                margin-bottom: 8px;
            }
        """)
        
        # Основной контент
        content_layout = QHBoxLayout()
        content_layout.setSpacing(20)
        
        # Левая колонка
        left_column = QVBoxLayout()
        left_column.setSpacing(12)
        
        # Файлы
        file_card = QFrame()
        file_card.setStyleSheet("""
            QFrame {
                background-color: #2d2d2d;
                border: 1px solid #444;
                border-radius: 8px;
                padding: 0px;
            }
        """)
        file_layout = QVBoxLayout()
        file_layout.setSpacing(8)
        file_layout.setContentsMargins(16, 16, 16, 16)
        
        file_label = QLabel("📁 Файлы PDF")
        file_label.setStyleSheet("font-weight: bold; margin-bottom: 8px;")
        
        self.file_list = ModernListWidget()
        self.file_list.itemClicked.connect(self.file_selected)
        file_layout.addWidget(file_label)
        file_layout.addWidget(self.file_list)
        file_card.setLayout(file_layout)
        
        # Информация о файле
        info_card = QFrame()
        info_card.setStyleSheet("""
            QFrame {
                background-color: #2d2d2d;
                border: 1px solid #444;
                border-radius: 8px;
                padding: 16px;
            }
        """)
        info_layout = QVBoxLayout()
        
        self.pages_label = QLabel("📊 Страниц: -")
        self.pages_label.setAlignment(Qt.AlignCenter)
        self.pages_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #4a90e2;")
        info_layout.addWidget(self.pages_label)
        
        info_card.setLayout(info_layout)
        
        left_column.addWidget(file_card)
        left_column.addWidget(info_card)
        
        # Правая колонка
        right_column = QVBoxLayout()
        right_column.setSpacing(12)
        
        # Настройки
        settings_card = QFrame()
        settings_card.setStyleSheet("""
            QFrame {
                background-color: #2d2d2d;
                border: 1px solid #444;
                border-radius: 8px;
                padding: 0px;
            }
        """)
        settings_layout = QVBoxLayout()
        settings_layout.setSpacing(12)
        settings_layout.setContentsMargins(16, 16, 16, 16)
        
        settings_label = QLabel("⚙️ Настройки печати")
        settings_label.setStyleSheet("font-weight: bold; margin-bottom: 8px;")
        settings_layout.addWidget(settings_label)
        
        # Количество копий
        copies_layout = QHBoxLayout()
        copies_label = QLabel("Копий:")
        self.copies_spin = ModernSpinBox()
        self.copies_spin.setMinimum(1)
        self.copies_spin.setMaximum(999)
        self.copies_spin.setValue(1)
        copies_layout.addWidget(copies_label)
        copies_layout.addWidget(self.copies_spin)
        copies_layout.addStretch()
        
        # Страницы для печати
        pages_layout = QHBoxLayout()
        pages_label = QLabel("Страниц:")
        self.pages_spin = ModernSpinBox()
        self.pages_spin.setMinimum(1)
        self.pages_spin.setMaximum(1)
        self.pages_spin.setEnabled(False)
        pages_layout.addWidget(pages_label)
        pages_layout.addWidget(self.pages_spin)
        pages_layout.addStretch()
        
        settings_layout.addLayout(copies_layout)
        settings_layout.addLayout(pages_layout)
        settings_card.setLayout(settings_layout)
        
        # Действия
        actions_card = QFrame()
        actions_card.setStyleSheet("""
            QFrame {
                background-color: #2d2d2d;
                border: 1px solid #444;
                border-radius: 8px;
                padding: 0px;
            }
        """)
        actions_layout = QVBoxLayout()
        actions_layout.setSpacing(8)
        actions_layout.setContentsMargins(16, 16, 16, 16)
        
        actions_label = QLabel("🚀 Действия")
        actions_label.setStyleSheet("font-weight: bold; margin-bottom: 8px;")
        actions_layout.addWidget(actions_label)
        
        self.print_btn = ModernButton("🖨️ Печать")
        self.print_btn.setEnabled(False)
        self.print_btn.clicked.connect(self.show_print_dialog)
        
        self.save_pdf_btn = ModernButton("💾 Сохранить PDF")
        self.save_pdf_btn.setEnabled(False)
        self.save_pdf_btn.clicked.connect(self.save_pages_to_pdf)
        
        self.open_folder_btn = ModernButton("📂 Папка с файлами")
        self.open_folder_btn.clicked.connect(self.open_source_folder)
        
        actions_layout.addWidget(self.print_btn)
        actions_layout.addWidget(self.save_pdf_btn)
        actions_layout.addWidget(self.open_folder_btn)
        actions_card.setLayout(actions_layout)
        
        # Лог
        log_card = QFrame()
        log_card.setStyleSheet("""
            QFrame {
                background-color: #2d2d2d;
                border: 1px solid #444;
                border-radius: 8px;
                padding: 0px;
            }
        """)
        log_layout = QVBoxLayout()
        log_layout.setSpacing(8)
        log_layout.setContentsMargins(16, 16, 16, 16)
        
        log_label = QLabel("📝 Лог операций")
        log_label.setStyleSheet("font-weight: bold; margin-bottom: 8px;")
        
        self.log_text = ModernTextEdit()
        self.log_text.setMaximumHeight(120)
        
        log_layout.addWidget(log_label)
        log_layout.addWidget(self.log_text)
        log_card.setLayout(log_layout)
        
        right_column.addWidget(settings_card)
        right_column.addWidget(actions_card)
        right_column.addWidget(log_card)
        
        content_layout.addLayout(left_column, 2)
        content_layout.addLayout(right_column, 1)
        
        layout.addWidget(title_label)
        layout.addLayout(content_layout)
        
        self.print_tab.setLayout(layout)
    
    def setup_printed_tab(self):
        """Настраивает вкладку для распечатанных стикеров"""
        layout = QVBoxLayout()
        layout.setSpacing(16)
        layout.setContentsMargins(20, 20, 20, 20)
        
        title_label = QLabel("📋 История печати")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("""
            QLabel {
                font-size: 18px;
                font-weight: bold;
                color: #4a90e2;
                padding: 16px;
                margin-bottom: 8px;
            }
        """)
        
        self.printed_list = ModernListWidget()
        self.printed_list.itemDoubleClicked.connect(self.show_printed_details)
        self.printed_list.itemClicked.connect(self.printed_file_selected)
        
        # Кнопки
        button_layout = QHBoxLayout()
        button_layout.setSpacing(8)
        
        self.open_printed_folder_btn = ModernButton("📂 Открыть папку")
        self.open_printed_folder_btn.clicked.connect(self.open_printed_folder)
        
        self.refresh_printed_btn = ModernButton("🔄 Обновить")
        self.refresh_printed_btn.clicked.connect(self.update_printed_list)
        
        self.print_from_history_btn = ModernButton("🖨️ Печать из истории")
        self.print_from_history_btn.setEnabled(False)
        self.print_from_history_btn.clicked.connect(self.print_from_history)
        
        self.clear_printed_btn = ModernButton("🗑️ Очистить")
        self.clear_printed_btn.clicked.connect(self.clear_printed_history)
        
        button_layout.addWidget(self.open_printed_folder_btn)
        button_layout.addWidget(self.refresh_printed_btn)
        button_layout.addWidget(self.print_from_history_btn)
        button_layout.addWidget(self.clear_printed_btn)
        
        layout.addWidget(title_label)
        layout.addWidget(self.printed_list)
        layout.addLayout(button_layout)
        
        self.printed_tab.setLayout(layout)
    
    def show_print_dialog(self):
        """Показывает диалог подтверждения печати"""
        if not hasattr(self, 'selected_file') or not self.selected_file:
            QMessageBox.warning(self, "Ошибка", "Сначала выберите файл для печати")
            return
        
        file_path = self.get_current_file_path()
        if not file_path:
            QMessageBox.warning(self, "Ошибка", "Не удалось найти файл для печати")
            return
        
        # Проверяем, что количество страниц для печати не превышает доступное
        try:
            with open(file_path, 'rb') as file:
                pdf = PdfReader(file)
                total_pages = len(pdf.pages)
                if self.pages_spin.value() > total_pages:
                    QMessageBox.warning(self, "Ошибка", 
                                      f"В файле только {total_pages} страниц, нельзя напечатать {self.pages_spin.value()}")
                    return
        except Exception as e:
            QMessageBox.warning(self, "Ошибка", f"Не удалось проверить файл: {str(e)}")
            return
        
        self.print_dialog = PrintDialog(
            file_path, 
            self.pages_spin.value(), 
            self.copies_spin.value(),
            self
        )
        self.print_dialog.show()
    
    def confirm_print(self):
        """Подтверждение печати после диалога"""
        self.print_with_retry()
    
    def cancel_print(self):
        """Отмена печати после диалога"""
        self.log_message("❌ Печать отменена")
    
    def on_tab_changed(self, index):
        """Обрабатывает изменение активной вкладки"""
        if index == 0:  # Вкладка печати
            self.update_file_list()
            if hasattr(self, 'selected_file') and self.selected_file:
                self.update_file_info()
        elif index == 1:  # Вкладка распечатанных
            self.update_printed_list()
    
    def log_message(self, message):
        """Добавляет сообщение в лог"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.append(f"[{timestamp}] {message}")
        self.log_text.verticalScrollBar().setValue(
            self.log_text.verticalScrollBar().maximum()
        )
    
    def update_file_list(self):
        """Обновляет список файлов в интерфейсе"""
        self.file_list.clear()
        pdf_files = [f for f in os.listdir(self.source_folder) if f.lower().endswith('.pdf')]
        
        if not pdf_files:
            self.file_list.addItem("📁 В папке нет PDF файлов")
            return
        
        for filename in pdf_files:
            self.file_list.addItem(f"📄 {filename}")
    
    def get_current_file_path(self):
        """Возвращает актуальный путь к файлу (исходный или обработанный)"""
        if not hasattr(self, 'selected_file') or not self.selected_file:
            return None
            
        processed_path = os.path.join(self.processed_folder, self.selected_file)
        source_path = os.path.join(self.source_folder, self.selected_file)
        
        if os.path.exists(processed_path):
            try:
                with open(processed_path, 'rb') as file:
                    pdf = PdfReader(file)
                    if len(pdf.pages) > 0:
                        return processed_path
            except:
                pass
        
        return source_path
    
    def update_file_info(self):
        """Обновляет информацию о текущем выбранном файле"""
        if hasattr(self, 'selected_file') and self.selected_file:
            file_path = self.get_current_file_path()
            
            if not file_path or not os.path.exists(file_path):
                self.pages_label.setText("📊 Страниц: 0")
                self.pages_spin.setMaximum(1)
                self.pages_spin.setValue(1)
                self.pages_spin.setEnabled(False)
                self.print_btn.setEnabled(False)
                self.save_pdf_btn.setEnabled(False)
                return
            
            try:
                with open(file_path, 'rb') as file:
                    pdf = PdfReader(file)
                    total_pages = len(pdf.pages)
                    self.pages_label.setText(f"📊 Страниц: {total_pages}")
                    
                    if total_pages > 0:
                        self.pages_spin.setMaximum(total_pages)
                        self.pages_spin.setValue(min(1, total_pages))
                        self.pages_spin.setEnabled(True)
                    else:
                        self.pages_spin.setMaximum(1)
                        self.pages_spin.setValue(1)
                        self.pages_spin.setEnabled(False)
                    
                    if total_pages == 0:
                        self.print_btn.setEnabled(False)
                        self.save_pdf_btn.setEnabled(False)
                        self.statusBar().showMessage("✅ Файл распечатан", 2000)
                    else:
                        self.print_btn.setEnabled(True)
                        self.save_pdf_btn.setEnabled(True)
                        status_msg = f"🟢 Готово: {total_pages} стр."
                        if file_path != os.path.join(self.source_folder, self.selected_file):
                            status_msg += " (обработанная версия)"
                        self.statusBar().showMessage(status_msg, 2000)
                        
            except Exception as e:
                QMessageBox.warning(self, "Ошибка", f"Не удалось обновить информацию о файле: {str(e)}")
                self.pages_spin.setEnabled(False)
                self.print_btn.setEnabled(False)
                self.save_pdf_btn.setEnabled(False)
    
    def update_printed_list(self):
        """Обновляет список распечатанных файлов"""
        self.printed_list.clear()
        printed_files = [f for f in os.listdir(self.printed_folder) if f.lower().endswith('.pdf')]
        
        if not printed_files:
            self.printed_list.addItem("📋 Нет распечатанных файлов")
            return
        
        printed_files.sort(key=lambda x: os.path.getmtime(os.path.join(self.printed_folder, x)), reverse=True)
        
        for filename in printed_files:
            file_path = os.path.join(self.printed_folder, filename)
            mod_time = datetime.fromtimestamp(os.path.getmtime(file_path))
            display_text = f"✅ {filename} ({mod_time.strftime('%d.%m %H:%M')})"
            self.printed_list.addItem(display_text)
    
    def file_selected(self, item):
        """Обрабатывает выбор файла"""
        if item.text().startswith("📁") or item.text().startswith("📋"):
            return
            
        self.selected_file = item.text().replace("📄 ", "")
        self.update_file_info()
        self.log_message(f"📄 Выбран: {self.selected_file}")
    
    def printed_file_selected(self, item):
        """Обрабатывает выбор файла в истории"""
        if item.text().startswith("📋"):
            self.print_from_history_btn.setEnabled(False)
            return
        
        self.selected_printed_file = item.text().split(' (')[0].replace('✅ ', '')
        self.print_from_history_btn.setEnabled(True)
    
    def print_with_retry(self):
        """Печатает с возможностью повтора при ошибке"""
        self.retry_count = 0
        self.current_print_job = {
            'file': self.selected_file,
            'copies': self.copies_spin.value(),
            'pages': self.pages_spin.value(),
            'timestamp': datetime.now()
        }
        
        self.execute_print_job()
    
    def execute_print_job(self):
        """Выполняет задание на печать"""
        try:
            copies = self.current_print_job['copies']
            pages_to_print = self.current_print_job['pages']
            
            self.log_message(f"🖨️ Подготовка к печати {pages_to_print} стр. × {copies} копий...")
            
            file_path = self.get_current_file_path()
            if not file_path:
                self.log_message("❌ Файл не найден")
                self.handle_print_error()
                return
            
            # Создаем оптимизированный PDF для печати
            temp_print_path = os.path.join(self.source_folder, f"temp_print_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf")
            self.create_optimized_print_pdf(file_path, temp_print_path, pages_to_print, copies)
            
            if self.print_with_windows_dialog(temp_print_path):
                self.log_message("✅ Печать отправлена на принтер!")
                self.handle_successful_print()
            else:
                self.handle_print_error()
            
            self.safe_delete_file(temp_print_path)
            
        except Exception as e:
            self.log_message(f"❌ Ошибка: {str(e)}")
            self.handle_print_error()
    
    def create_optimized_print_pdf(self, source_path, temp_path, pages_to_print, copies):
        """Создает оптимизированный PDF для печати с правильной ориентацией и масштабированием"""
        output_pdf = PdfWriter()
        
        with open(source_path, 'rb') as file:
            pdf = PdfReader(file)
            
            # Анализируем размеры первой страницы для определения ориентации
            first_page = pdf.pages[0]
            media_box = first_page.mediabox
            page_width = float(media_box.width)
            page_height = float(media_box.height)
            
            # Определяем ориентацию на основе соотношения сторон
            is_landscape = page_width > page_height
            self.log_message(f"📐 Размер страницы: {page_width:.1f} × {page_height:.1f} ({'альбомная' if is_landscape else 'книжная'})")
            
            # Для каждой страницы добавляем все копии подряд
            for page_num in range(min(pages_to_print, len(pdf.pages))):
                page = pdf.pages[page_num]
                
                for copy in range(copies):
                    # Добавляем страницу без изменений - масштабирование сделает принтер
                    output_pdf.add_page(page)
        
        with open(temp_path, 'wb') as output_file:
            output_pdf.write(output_file)
    
    def print_with_windows_dialog(self, file_path):
        """Печатает PDF файл через стандартный диалог Windows с автоматической ориентацией"""
        try:
            # Создаем QPrinter для использования в диалоге печати
            printer = QPrinter(QPrinter.HighResolution)
            
            # Устанавливаем высокое качество печати
            printer.setColorMode(QPrinter.Color)
            printer.setResolution(300)  # Высокое разрешение для четких стикеров
            
            # Автоматическая ориентация
            printer.setPageOrientation(QPrinter.Auto)
            
            # Настройка полей - минимальные поля для максимального использования площади
            printer.setPageMargins(2, 2, 2, 2, QPrinter.Millimeter)
            
            # Создаем диалог печати
            print_dialog = QPrintDialog(printer, self)
            print_dialog.setWindowTitle("Печать стикеров - автоматическая ориентация")
            
            # Настраиваем параметры печати
            print_dialog.setOption(QPrintDialog.PrintToFile, False)
            print_dialog.setOption(QPrintDialog.PrintSelection, False)
            print_dialog.setOption(QPrintDialog.PrintPageRange, True)
            
            # Устанавливаем масштабирование на всю страницу
            printer.setFullPage(True)
            
            # Показываем диалог и ждем выбора пользователя
            if print_dialog.exec_() == QPrintDialog.Accepted:
                printer_name = printer.printerName()
                self.log_message(f"🖨️ Выбран принтер: {printer_name}")
                self.log_message(f"📐 Ориентация: автоматическая")
                self.log_message(f"🎯 Масштаб: на всю страницу")
                
                # Печатаем через системную команду
                if sys.platform == 'win32':
                    try:
                        # Пробуем использовать SumatraPDF с настройками для стикеров
                        result = subprocess.run([
                            'SumatraPDF', 
                            '-print-to', printer_name,
                            '-print-settings', 'fit',  # Масштабирование по размеру страницы
                            file_path
                        ], capture_output=True, text=True, timeout=30)
                        
                        if result.returncode == 0:
                            return True
                    except FileNotFoundError:
                        # Если SumatraPDF не установлен, используем системную команду
                        result = subprocess.run([
                            'powershell', '-Command',
                            f'Start-Process -FilePath "{file_path}" -Verb Print -WindowStyle Hidden -Wait'
                        ], capture_output=True, text=True, timeout=60)
                        return result.returncode == 0
                
                return True
            else:
                self.log_message("❌ Пользователь отменил печать в диалоге")
                return False
                
        except Exception as e:
            self.log_message(f"❌ Ошибка при открытии диалога печати: {str(e)}")
            # Fallback: используем простой системный вызов
            try:
                os.startfile(file_path, "print")
                return True
            except Exception as e2:
                self.log_message(f"❌ Fallback также не сработал: {str(e2)}")
                return False
    
    def handle_successful_print(self):
        """Обрабатывает успешную печать"""
        self.archive_printed_pages()
        
        reply = QMessageBox.question(
            self,
            "Печать завершена",
            "Печать отправлена на принтер! Всё в порядке?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.Yes
        )
        
        if reply == QMessageBox.Yes:
            self.process_file_after_print()
            self.log_message("✅ Подтверждено")
        else:
            self.ask_for_retry()
    
    def handle_print_error(self):
        """Обрабатывает ошибку печати"""
        self.retry_count += 1
        
        if self.retry_count <= self.max_retries:
            reply = QMessageBox.question(
                self,
                "Ошибка печати",
                f"Попробовать еще раз? ({self.retry_count}/{self.max_retries})",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.Yes
            )
            
            if reply == QMessageBox.Yes:
                self.log_message(f"🔄 Повтор... ({self.retry_count}/{self.max_retries})")
                QTimer.singleShot(2000, self.execute_print_job)
            else:
                self.log_message("❌ Отменено")
        else:
            QMessageBox.warning(self, "Ошибка", "Достигнуто максимальное количество попыток.")
            self.log_message("❌ Максимум попыток")
    
    def ask_for_retry(self):
        """Спрашивает是否需要 повторить печать"""
        reply = QMessageBox.question(
            self,
            "Проблема с печатью",
            "Хотите повторить печать?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.Yes
        )
        
        if reply == QMessageBox.Yes:
            self.retry_count = 0
            self.execute_print_job()
        else:
            self.log_message("❌ Повтор отменен")
    
    def archive_printed_pages(self):
        """Архивирует распечатанные страницы в отдельную папку"""
        try:
            pages_to_print = self.current_print_job['pages']
            copies = self.current_print_job['copies']
            
            file_path = self.get_current_file_path()
            if not file_path:
                self.log_message("❌ Файл для архивации не найден")
                return
            
            printed_pdf = PdfWriter()
            
            with open(file_path, 'rb') as file:
                pdf = PdfReader(file)
                
                # Сохраняем оригинальные страницы (без копий) для архива
                for page_num in range(min(pages_to_print, len(pdf.pages))):
                    printed_pdf.add_page(pdf.pages[page_num])
            
            printed_filename = f"printed_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{pages_to_print}pages_{copies}copies_{self.selected_file}"
            printed_path = os.path.join(self.printed_folder, printed_filename)
            
            with open(printed_path, 'wb') as output_file:
                printed_pdf.write(output_file)
                
            self.log_message(f"📁 Архив: {printed_filename}")
            
        except Exception as e:
            self.log_message(f"❌ Ошибка архивации: {str(e)}")
    
    def process_file_after_print(self):
        """Обрабатывает файл после успешной печати"""
        pages_to_remove = self.current_print_job['pages']
        processed_path = os.path.join(self.processed_folder, self.selected_file)
        
        source_path = self.get_current_file_path()
        if not source_path:
            self.log_message("❌ Файл для обработки не найден")
            return
        
        output_pdf = PdfWriter()
        
        with open(source_path, 'rb') as file:
            pdf = PdfReader(file)
            
            for page_num in range(pages_to_remove, len(pdf.pages)):
                output_pdf.add_page(pdf.pages[page_num])
        
        try:
            with open(processed_path, 'wb') as output_file:
                output_pdf.write(output_file)
        except PermissionError:
            try:
                if os.path.exists(processed_path):
                    backup_path = processed_path + '.backup'
                    if os.path.exists(backup_path):
                        os.remove(backup_path)
                    os.rename(processed_path, backup_path)
                
                with open(processed_path, 'wb') as output_file:
                    output_pdf.write(output_file)
                    
                if os.path.exists(backup_path):
                    os.remove(backup_path)
                    
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить файл: {str(e)}")
                return
        
        self.update_file_info()
        self.update_printed_list()
        
        self.log_message(f"✅ Обработано: удалено {pages_to_remove} стр.")
    
    def save_pages_to_pdf(self):
        """Сохраняет выбранное количество страниц в отдельный PDF файл"""
        pages_to_save = self.pages_spin.value()
        
        if not hasattr(self, 'selected_file') or not self.selected_file:
            QMessageBox.warning(self, "Ошибка", "Сначала выберите файл")
            return
        
        source_path = self.get_current_file_path()
        if not source_path:
            QMessageBox.warning(self, "Ошибка", "Файл не найден")
            return
            
        processed_path = os.path.join(self.processed_folder, self.selected_file)
        
        file_name, _ = QFileDialog.getSaveFileName(
            self, 
            "Сохранить PDF", 
            f"{os.path.splitext(self.selected_file)[0]}_страницы_1-{pages_to_save}.pdf",
            "PDF Files (*.pdf)"
        )
        
        if not file_name:
            return
        
        try:
            output_pdf = PdfWriter()
            
            with open(source_path, 'rb') as file:
                pdf = PdfReader(file)
                
                for page_num in range(min(pages_to_save, len(pdf.pages))):
                    output_pdf.add_page(pdf.pages[page_num])
            
            with open(file_name, 'wb') as output_file:
                output_pdf.write(output_file)
            
            remaining_pdf = PdfWriter()
            with open(source_path, 'rb') as file:
                pdf = PdfReader(file)
                
                for page_num in range(pages_to_save, len(pdf.pages)):
                    remaining_pdf.add_page(pdf.pages[page_num])
            
            with open(processed_path, 'wb') as output_file:
                remaining_pdf.write(output_file)
            
            self.update_file_info()
            
            self.log_message(f"💾 Сохранено: {pages_to_save} стр.")
            QMessageBox.information(
                self, 
                "Успех", 
                f"Сохранено {pages_to_save} страниц\nОсталось: {len(remaining_pdf.pages)} стр."
            )
            
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить файл: {str(e)}")
    
    def show_printed_details(self, item):
        """Показывает детали распечатанного файла"""
        filename = item.text().split(' (')[0].replace('✅ ', '')
        file_path = os.path.join(self.printed_folder, filename)
        
        try:
            with open(file_path, 'rb') as file:
                pdf = PdfReader(file)
                page_count = len(pdf.pages)
                
            file_size = os.path.getsize(file_path) / 1024
            mod_time = datetime.fromtimestamp(os.path.getmtime(file_path))
            
            QMessageBox.information(
                self,
                "Детали файла",
                f"Файл: {filename}\n"
                f"Страниц: {page_count}\n"
                f"Размер: {file_size:.1f} KB\n"
                f"Время: {mod_time.strftime('%d.%m.%Y %H:%M')}"
            )
        except Exception as e:
            QMessageBox.warning(self, "Ошибка", f"Не удалось прочитать файл: {str(e)}")
    
    def print_from_history(self):
        """Печать выбранного файла из истории"""
        if not hasattr(self, 'selected_printed_file') or not self.selected_printed_file:
            QMessageBox.warning(self, "Ошибка", "Сначала выберите файл из истории")
            return
        
        file_path = os.path.join(self.printed_folder, self.selected_printed_file)
        
        if not os.path.exists(file_path):
            QMessageBox.warning(self, "Ошибка", "Файл не найден")
            return
        
        try:
            with open(file_path, 'rb') as file:
                pdf = PdfReader(file)
                total_pages = len(pdf.pages)
                
            self.log_message(f"🖨️ Печать из истории: {self.selected_printed_file} ({total_pages} стр.)")
            
            if self.print_with_windows_dialog(file_path):
                self.log_message("✅ Печать из истории отправлена на принтер!")
                QMessageBox.information(self, "Успех", "Печать отправлена на принтер!")
            else:
                self.log_message("❌ Ошибка печати из истории")
                QMessageBox.warning(self, "Ошибка", "Не удалось отправить на печать")
                
        except Exception as e:
            self.log_message(f"❌ Ошибка при печати из истории: {str(e)}")
            QMessageBox.critical(self, "Ошибка", f"Не удалось распечатать файл: {str(e)}")
    
    def clear_printed_history(self):
        """Очищает историю распечатанных файлов"""
        reply = QMessageBox.question(
            self,
            "Очистка истории",
            "Удалить все распечатанные файлы?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                for filename in os.listdir(self.printed_folder):
                    file_path = os.path.join(self.printed_folder, filename)
                    if os.path.isfile(file_path):
                        os.remove(file_path)
                
                self.update_printed_list()
                self.print_from_history_btn.setEnabled(False)
                self.log_message("🗑️ История очищена")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Не удалось очистить: {str(e)}")
    
    def open_printed_folder(self):
        """Открывает папку с распечатанными файлами"""
        os.startfile(self.printed_folder)
    
    def safe_delete_file(self, file_path):
        """Безопасное удаление файла"""
        max_attempts = 5
        for attempt in range(max_attempts):
            try:
                if os.path.exists(file_path):
                    os.remove(file_path)
                    return True
            except PermissionError:
                if attempt < max_attempts - 1:
                    time.sleep(0.5)
                else:
                    self.log_message(f"⚠️ Не удалось удалить: {file_path}")
                    return False
        return True
    
    def open_source_folder(self):
        """Открывает папку с исходными файлами"""
        os.startfile(self.source_folder)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    window = PDFPagePrinter()
    window.show()
    sys.exit(app.exec_())
