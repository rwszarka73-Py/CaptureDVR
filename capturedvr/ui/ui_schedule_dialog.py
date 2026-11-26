# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'schedule_dialog.ui'
##
## Created by: Qt User Interface Compiler version 6.12.0
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QAbstractButton, QApplication, QCheckBox, QComboBox,
    QDateEdit, QDialog, QDialogButtonBox, QFormLayout,
    QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QSizePolicy, QSpacerItem, QSpinBox, QTimeEdit,
    QVBoxLayout, QWidget)

class Ui_ScheduleDialog(object):
    def setupUi(self, ScheduleDialog):
        if not ScheduleDialog.objectName():
            ScheduleDialog.setObjectName(u"ScheduleDialog")
        ScheduleDialog.resize(560, 460)
        self.rootLayout = QVBoxLayout(ScheduleDialog)
        self.rootLayout.setSpacing(10)
        self.rootLayout.setObjectName(u"rootLayout")
        self.rootLayout.setContentsMargins(12, 12, 12, 12)
        self.formLayout = QFormLayout()
        self.formLayout.setSpacing(8)
        self.formLayout.setObjectName(u"formLayout")
        self.lblRow0 = QLabel(ScheduleDialog)
        self.lblRow0.setObjectName(u"lblRow0")

        self.formLayout.setWidget(0, QFormLayout.ItemRole.LabelRole, self.lblRow0)

        self.txtName = QLineEdit(ScheduleDialog)
        self.txtName.setObjectName(u"txtName")

        self.formLayout.setWidget(0, QFormLayout.ItemRole.FieldRole, self.txtName)

        self.lblRow1 = QLabel(ScheduleDialog)
        self.lblRow1.setObjectName(u"lblRow1")

        self.formLayout.setWidget(1, QFormLayout.ItemRole.LabelRole, self.lblRow1)

        self.dateRow = QHBoxLayout()
        self.dateRow.setSpacing(6)
        self.dateRow.setObjectName(u"dateRow")
        self.dateEdit = QDateEdit(ScheduleDialog)
        self.dateEdit.setObjectName(u"dateEdit")
        self.dateEdit.setCalendarPopup(True)

        self.dateRow.addWidget(self.dateEdit)

        self.lblTime = QLabel(ScheduleDialog)
        self.lblTime.setObjectName(u"lblTime")

        self.dateRow.addWidget(self.lblTime)

        self.timeEdit = QTimeEdit(ScheduleDialog)
        self.timeEdit.setObjectName(u"timeEdit")

        self.dateRow.addWidget(self.timeEdit)

        self.dateRowSpacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.dateRow.addItem(self.dateRowSpacer)


        self.formLayout.setLayout(1, QFormLayout.ItemRole.FieldRole, self.dateRow)

        self.lblRow2 = QLabel(ScheduleDialog)
        self.lblRow2.setObjectName(u"lblRow2")

        self.formLayout.setWidget(2, QFormLayout.ItemRole.LabelRole, self.lblRow2)

        self.lengthRow = QHBoxLayout()
        self.lengthRow.setSpacing(6)
        self.lengthRow.setObjectName(u"lengthRow")
        self.spinDuration = QSpinBox(ScheduleDialog)
        self.spinDuration.setObjectName(u"spinDuration")
        self.spinDuration.setMinimum(1)
        self.spinDuration.setMaximum(720)
        self.spinDuration.setSingleStep(5)
        self.spinDuration.setValue(60)

        self.lengthRow.addWidget(self.spinDuration)

        self.lengthRowSpacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.lengthRow.addItem(self.lengthRowSpacer)


        self.formLayout.setLayout(2, QFormLayout.ItemRole.FieldRole, self.lengthRow)

        self.lblRow3 = QLabel(ScheduleDialog)
        self.lblRow3.setObjectName(u"lblRow3")

        self.formLayout.setWidget(3, QFormLayout.ItemRole.LabelRole, self.lblRow3)

        self.cboRepeat = QComboBox(ScheduleDialog)
        self.cboRepeat.addItem("")
        self.cboRepeat.addItem("")
        self.cboRepeat.addItem("")
        self.cboRepeat.addItem("")
        self.cboRepeat.setObjectName(u"cboRepeat")

        self.formLayout.setWidget(3, QFormLayout.ItemRole.FieldRole, self.cboRepeat)

        self.lblRow4 = QLabel(ScheduleDialog)
        self.lblRow4.setObjectName(u"lblRow4")

        self.formLayout.setWidget(4, QFormLayout.ItemRole.LabelRole, self.lblRow4)

        self.daysRow = QHBoxLayout()
        self.daysRow.setSpacing(6)
        self.daysRow.setObjectName(u"daysRow")
        self.chkSun = QCheckBox(ScheduleDialog)
        self.chkSun.setObjectName(u"chkSun")

        self.daysRow.addWidget(self.chkSun)

        self.chkMon = QCheckBox(ScheduleDialog)
        self.chkMon.setObjectName(u"chkMon")

        self.daysRow.addWidget(self.chkMon)

        self.chkTue = QCheckBox(ScheduleDialog)
        self.chkTue.setObjectName(u"chkTue")

        self.daysRow.addWidget(self.chkTue)

        self.chkWed = QCheckBox(ScheduleDialog)
        self.chkWed.setObjectName(u"chkWed")

        self.daysRow.addWidget(self.chkWed)

        self.chkThu = QCheckBox(ScheduleDialog)
        self.chkThu.setObjectName(u"chkThu")

        self.daysRow.addWidget(self.chkThu)

        self.chkFri = QCheckBox(ScheduleDialog)
        self.chkFri.setObjectName(u"chkFri")

        self.daysRow.addWidget(self.chkFri)

        self.chkSat = QCheckBox(ScheduleDialog)
        self.chkSat.setObjectName(u"chkSat")

        self.daysRow.addWidget(self.chkSat)

        self.daysRowSpacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.daysRow.addItem(self.daysRowSpacer)


        self.formLayout.setLayout(4, QFormLayout.ItemRole.FieldRole, self.daysRow)

        self.lblRow5 = QLabel(ScheduleDialog)
        self.lblRow5.setObjectName(u"lblRow5")

        self.formLayout.setWidget(5, QFormLayout.ItemRole.LabelRole, self.lblRow5)

        self.cboApp = QComboBox(ScheduleDialog)
        self.cboApp.setObjectName(u"cboApp")

        self.formLayout.setWidget(5, QFormLayout.ItemRole.FieldRole, self.cboApp)

        self.lblRow6 = QLabel(ScheduleDialog)
        self.lblRow6.setObjectName(u"lblRow6")

        self.formLayout.setWidget(6, QFormLayout.ItemRole.LabelRole, self.lblRow6)

        self.txtKeys = QLineEdit(ScheduleDialog)
        self.txtKeys.setObjectName(u"txtKeys")

        self.formLayout.setWidget(6, QFormLayout.ItemRole.FieldRole, self.txtKeys)

        self.lblRow7 = QLabel(ScheduleDialog)
        self.lblRow7.setObjectName(u"lblRow7")

        self.formLayout.setWidget(7, QFormLayout.ItemRole.LabelRole, self.lblRow7)

        self.lblKeysHint = QLabel(ScheduleDialog)
        self.lblKeysHint.setObjectName(u"lblKeysHint")
        self.lblKeysHint.setWordWrap(True)

        self.formLayout.setWidget(7, QFormLayout.ItemRole.FieldRole, self.lblKeysHint)

        self.lblRow8 = QLabel(ScheduleDialog)
        self.lblRow8.setObjectName(u"lblRow8")

        self.formLayout.setWidget(8, QFormLayout.ItemRole.LabelRole, self.lblRow8)

        self.chkEnabled = QCheckBox(ScheduleDialog)
        self.chkEnabled.setObjectName(u"chkEnabled")
        self.chkEnabled.setChecked(True)

        self.formLayout.setWidget(8, QFormLayout.ItemRole.FieldRole, self.chkEnabled)


        self.rootLayout.addLayout(self.formLayout)

        self.lblStatus = QLabel(ScheduleDialog)
        self.lblStatus.setObjectName(u"lblStatus")
        self.lblStatus.setWordWrap(True)

        self.rootLayout.addWidget(self.lblStatus)

        self.spacerSched = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.rootLayout.addItem(self.spacerSched)

        self.bottomRow = QHBoxLayout()
        self.bottomRow.setObjectName(u"bottomRow")
        self.btnTest = QPushButton(ScheduleDialog)
        self.btnTest.setObjectName(u"btnTest")

        self.bottomRow.addWidget(self.btnTest)

        self.spacerBottom = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.bottomRow.addItem(self.spacerBottom)

        self.buttonBox = QDialogButtonBox(ScheduleDialog)
        self.buttonBox.setObjectName(u"buttonBox")
        self.buttonBox.setStandardButtons(QDialogButtonBox.StandardButton.Cancel|QDialogButtonBox.StandardButton.Ok)

        self.bottomRow.addWidget(self.buttonBox)


        self.rootLayout.addLayout(self.bottomRow)


        self.retranslateUi(ScheduleDialog)

        QMetaObject.connectSlotsByName(ScheduleDialog)
    # setupUi

    def retranslateUi(self, ScheduleDialog):
        ScheduleDialog.setWindowTitle(QCoreApplication.translate("ScheduleDialog", u"Scheduled Recording", None))
        self.lblRow0.setText(QCoreApplication.translate("ScheduleDialog", u"Name:", None))
        self.lblRow1.setText(QCoreApplication.translate("ScheduleDialog", u"Date:", None))
        self.lblTime.setText(QCoreApplication.translate("ScheduleDialog", u"   Time:", None))
        self.timeEdit.setDisplayFormat(QCoreApplication.translate("ScheduleDialog", u"h:mm AP", None))
        self.lblRow2.setText(QCoreApplication.translate("ScheduleDialog", u"Length:", None))
        self.spinDuration.setSuffix(QCoreApplication.translate("ScheduleDialog", u" min", None))
        self.lblRow3.setText(QCoreApplication.translate("ScheduleDialog", u"Repeat:", None))
        self.cboRepeat.setItemText(0, QCoreApplication.translate("ScheduleDialog", u"Once", None))
        self.cboRepeat.setItemText(1, QCoreApplication.translate("ScheduleDialog", u"Every day", None))
        self.cboRepeat.setItemText(2, QCoreApplication.translate("ScheduleDialog", u"Weekdays (Mon-Fri)", None))
        self.cboRepeat.setItemText(3, QCoreApplication.translate("ScheduleDialog", u"Weekly on these days:", None))

        self.lblRow4.setText(QCoreApplication.translate("ScheduleDialog", u"Days:", None))
        self.chkSun.setText(QCoreApplication.translate("ScheduleDialog", u"Sun", None))
        self.chkMon.setText(QCoreApplication.translate("ScheduleDialog", u"Mon", None))
        self.chkTue.setText(QCoreApplication.translate("ScheduleDialog", u"Tue", None))
        self.chkWed.setText(QCoreApplication.translate("ScheduleDialog", u"Wed", None))
        self.chkThu.setText(QCoreApplication.translate("ScheduleDialog", u"Thu", None))
        self.chkFri.setText(QCoreApplication.translate("ScheduleDialog", u"Fri", None))
        self.chkSat.setText(QCoreApplication.translate("ScheduleDialog", u"Sat", None))
        self.lblRow5.setText(QCoreApplication.translate("ScheduleDialog", u"Open Roku app:", None))
        self.lblRow6.setText(QCoreApplication.translate("ScheduleDialog", u"Then press keys:", None))
        self.lblRow7.setText("")
        self.lblKeysHint.setText(QCoreApplication.translate("ScheduleDialog", u"Comma-separated, e.g.  Down,Down,Select    Keys: Up Down Left Right Select Back Home Play Info.\n"
"Wait:3 = pause 3 sec.   Text:ESPN = type letters.   Leave blank for none.", None))
        self.lblKeysHint.setStyleSheet(QCoreApplication.translate("ScheduleDialog", u"color: gray;", None))
        self.lblRow8.setText("")
        self.chkEnabled.setText(QCoreApplication.translate("ScheduleDialog", u"Enabled", None))
        self.lblStatus.setText("")
        self.lblStatus.setStyleSheet(QCoreApplication.translate("ScheduleDialog", u"color: #1a4fa0;", None))
        self.btnTest.setText(QCoreApplication.translate("ScheduleDialog", u"Test on Roku", None))
    # retranslateUi

