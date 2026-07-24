from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QFormLayout, QCheckBox, 
                             QDoubleSpinBox, QPushButton, QMessageBox, QComboBox, 
                             QLabel, QGroupBox, QHBoxLayout, QFileDialog)
import json
import os
import shutil
from database.db_manager import DBManager

class SettingsTab(QWidget):
    def __init__(self, user_role):
        super().__init__()
        self.db = DBManager()
        self.user_role = user_role
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        
        # Dil ve Ceza Ayarları Grubu
        general_group = QGroupBox(_("General Settings"))
        form = QFormLayout()
        
        self.penalty_checkbox = QCheckBox(_("Penalty System Active"))
        self.penalty_fee_input = QDoubleSpinBox()
        self.penalty_fee_input.setPrefix("₺ ")
        self.penalty_fee_input.setSingleStep(0.5)
        
        self.lang_combo = QComboBox()
        self.lang_combo.addItems(["Türkçe", "English"])
        current_lang = "tr"
        if os.path.exists("config.json"):
            try:
                with open("config.json", "r") as f:
                    current_lang = json.load(f).get("language", "tr")
            except:
                pass
        self.lang_combo.setCurrentText("English" if current_lang == "en" else "Türkçe")
        
        form.addRow(_("Penalty System Active") + ":", self.penalty_checkbox)
        form.addRow(_("Daily Penalty Amount (₺):"), self.penalty_fee_input)
        form.addRow(_("Application Language") + ":", self.lang_combo)
        
        general_group.setLayout(form)
        layout.addWidget(general_group)
        
        self.save_btn = QPushButton(_("Save Settings"))
        self.save_btn.clicked.connect(self.save_settings)
        layout.addWidget(self.save_btn)
        
        # Veri Güvenliği Grubu (Backup / Restore)
        security_group = QGroupBox(_("Data Security"))
        sec_layout = QHBoxLayout()
        
        self.backup_btn = QPushButton(_("Backup Database"))
        self.backup_btn.clicked.connect(self.backup_db)
        
        self.restore_btn = QPushButton(_("Restore Database"))
        self.restore_btn.clicked.connect(self.restore_db)
        
        sec_layout.addWidget(self.backup_btn)
        sec_layout.addWidget(self.restore_btn)
        security_group.setLayout(sec_layout)
        
        layout.addWidget(security_group)
        layout.addStretch()
        
        self.load_settings()
        
        # Eğer admin (Kütüphaneci) değilse ayarları pasif yap
        if self.user_role != "Kütüphaneci":
            general_group.setEnabled(False)
            security_group.setEnabled(False)
            self.save_btn.setEnabled(False)

    def load_settings(self):
        enabled = self.db.get_setting("penalty_enabled")
        fee = self.db.get_setting("penalty_fee")
        
        self.penalty_checkbox.setChecked(enabled == "1")
        if fee:
            self.penalty_fee_input.setValue(float(fee))
    def backup_db(self):
        source = os.path.join("database", "library.db")
        if not os.path.exists(source):
            QMessageBox.warning(self, _("Error"), _("Database file not found."))
            return
            
        file_path, _ = QFileDialog.getSaveFileName(self, _("Save Backup"), "kutuphane_yedek.db", "Database Files (*.db)")
        if file_path:
            try:
                shutil.copy2(source, file_path)
                QMessageBox.information(self, _("Success"), _("Database backup saved successfully!"))
            except Exception as e:
                QMessageBox.critical(self, _("Error"), f"{_('An error occurred:')}\n{str(e)}")
                
    def restore_db(self):
        target = os.path.join("database", "library.db")
        file_path, _ = QFileDialog.getOpenFileName(self, _("Select Backup File"), "", "Database Files (*.db)")
        if file_path:
            reply = QMessageBox.warning(self, _("Warning"), 
                                     _("Restoring a backup will OVERWRITE the current database! Are you sure?"),
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if reply == QMessageBox.StandardButton.Yes:
                try:
                    # Kopyalamadan önce db bağlantılarını zorla kapatamıyoruz ancak SQLite copy2 ile değiştirilebilir
                    shutil.copy2(file_path, target)
                    QMessageBox.information(self, _("Success"), _("Database restored successfully! Please restart the application."))
                except Exception as e:
                    QMessageBox.critical(self, _("Error"), f"{_('An error occurred:')}\n{str(e)}")
    def save_settings(self):
        self.db.set_setting("penalty_enabled", "1" if self.penalty_checkbox.isChecked() else "0")
        self.db.set_setting("penalty_fee", str(self.penalty_fee_input.value()))
        
        lang_code = "en" if self.lang_combo.currentText() == "English" else "tr"
        with open("config.json", "w") as f:
            json.dump({"language": lang_code}, f)
            
        QMessageBox.information(self, _("Success"), _("Settings saved! Please restart the application for language changes to take effect."))
