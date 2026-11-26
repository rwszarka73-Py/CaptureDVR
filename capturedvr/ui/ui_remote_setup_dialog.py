# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'remote_setup_dialog.ui'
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
from PySide6.QtWidgets import (QAbstractButton, QApplication, QDialog, QDialogButtonBox,
    QHBoxLayout, QHeaderView, QLabel, QPushButton,
    QSizePolicy, QSpacerItem, QTreeWidget, QTreeWidgetItem,
    QVBoxLayout, QWidget)

class Ui_RemoteSetupDialog(object):
    def setupUi(self, RemoteSetupDialog):
        if not RemoteSetupDialog.objectName():
            RemoteSetupDialog.setObjectName(u"RemoteSetupDialog")
        RemoteSetupDialog.resize(600, 600)
        self.rootLayout = QVBoxLayout(RemoteSetupDialog)
        self.rootLayout.setSpacing(8)
        self.rootLayout.setObjectName(u"rootLayout")
        self.rootLayout.setContentsMargins(12, 12, 12, 12)
        self.lblIntro = QLabel(RemoteSetupDialog)
        self.lblIntro.setObjectName(u"lblIntro")
        self.lblIntro.setWordWrap(True)

        self.rootLayout.addWidget(self.lblIntro)

        self.treeActions = QTreeWidget(RemoteSetupDialog)
        self.treeActions.setObjectName(u"treeActions")
        self.treeActions.setRootIsDecorated(False)
        self.treeActions.setAlternatingRowColors(True)

        self.rootLayout.addWidget(self.treeActions)

        self.remoteButtonsRow = QHBoxLayout()
        self.remoteButtonsRow.setObjectName(u"remoteButtonsRow")
        self.btnAssign = QPushButton(RemoteSetupDialog)
        self.btnAssign.setObjectName(u"btnAssign")

        self.remoteButtonsRow.addWidget(self.btnAssign)

        self.btnClear = QPushButton(RemoteSetupDialog)
        self.btnClear.setObjectName(u"btnClear")

        self.remoteButtonsRow.addWidget(self.btnClear)

        self.spacerRemoteBtns = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.remoteButtonsRow.addItem(self.spacerRemoteBtns)

        self.btnDefaults = QPushButton(RemoteSetupDialog)
        self.btnDefaults.setObjectName(u"btnDefaults")

        self.remoteButtonsRow.addWidget(self.btnDefaults)


        self.rootLayout.addLayout(self.remoteButtonsRow)

        self.lblCapture = QLabel(RemoteSetupDialog)
        self.lblCapture.setObjectName(u"lblCapture")
        self.lblCapture.setWordWrap(True)
        font = QFont()
        font.setPointSize(12)
        font.setBold(True)
        self.lblCapture.setFont(font)
        self.lblCapture.setMinimumSize(QSize(0, 48))

        self.rootLayout.addWidget(self.lblCapture)

        self.buttonBox = QDialogButtonBox(RemoteSetupDialog)
        self.buttonBox.setObjectName(u"buttonBox")
        self.buttonBox.setStandardButtons(QDialogButtonBox.StandardButton.Cancel|QDialogButtonBox.StandardButton.Save)

        self.rootLayout.addWidget(self.buttonBox)


        self.retranslateUi(RemoteSetupDialog)

        QMetaObject.connectSlotsByName(RemoteSetupDialog)
    # setupUi

    def retranslateUi(self, RemoteSetupDialog):
        RemoteSetupDialog.setWindowTitle(QCoreApplication.translate("RemoteSetupDialog", u"Remote Setup", None))
        self.lblIntro.setText(QCoreApplication.translate("RemoteSetupDialog", u"Pick an action, click Assign, then press the button on your remote. Press any button any time to see what it sends.", None))
        ___qtreewidgetitem = self.treeActions.headerItem()
        ___qtreewidgetitem.setText(2, QCoreApplication.translate("RemoteSetupDialog", u"Remote button(s)", None))
        ___qtreewidgetitem.setText(1, QCoreApplication.translate("RemoteSetupDialog", u"For", None))
        ___qtreewidgetitem.setText(0, QCoreApplication.translate("RemoteSetupDialog", u"Action", None))
        self.btnAssign.setText(QCoreApplication.translate("RemoteSetupDialog", u"Assign...", None))
        self.btnClear.setText(QCoreApplication.translate("RemoteSetupDialog", u"Clear", None))
        self.btnDefaults.setText(QCoreApplication.translate("RemoteSetupDialog", u"Reset to defaults", None))
        self.lblCapture.setText(QCoreApplication.translate("RemoteSetupDialog", u"Last button pressed: -", None))
    # retranslateUi

