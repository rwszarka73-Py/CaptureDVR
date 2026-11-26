# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'settings_dialog.ui'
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
from PySide6.QtWidgets import (QAbstractButton, QApplication, QComboBox, QDialog,
    QDialogButtonBox, QFormLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QSizePolicy, QSpacerItem,
    QSpinBox, QVBoxLayout, QWidget)

class Ui_SettingsDialog(object):
    def setupUi(self, SettingsDialog):
        if not SettingsDialog.objectName():
            SettingsDialog.setObjectName(u"SettingsDialog")
        SettingsDialog.resize(640, 560)
        self.rootLayout = QVBoxLayout(SettingsDialog)
        self.rootLayout.setSpacing(10)
        self.rootLayout.setObjectName(u"rootLayout")
        self.rootLayout.setContentsMargins(12, 12, 12, 12)
        self.formLayout = QFormLayout()
        self.formLayout.setSpacing(8)
        self.formLayout.setObjectName(u"formLayout")
        self.lblRow0 = QLabel(SettingsDialog)
        self.lblRow0.setObjectName(u"lblRow0")

        self.formLayout.setWidget(0, QFormLayout.ItemRole.LabelRole, self.lblRow0)

        self.videoRow = QHBoxLayout()
        self.videoRow.setSpacing(6)
        self.videoRow.setObjectName(u"videoRow")
        self.cboVideo = QComboBox(SettingsDialog)
        self.cboVideo.setObjectName(u"cboVideo")
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.cboVideo.sizePolicy().hasHeightForWidth())
        self.cboVideo.setSizePolicy(sizePolicy)

        self.videoRow.addWidget(self.cboVideo)

        self.btnRefreshDevices = QPushButton(SettingsDialog)
        self.btnRefreshDevices.setObjectName(u"btnRefreshDevices")

        self.videoRow.addWidget(self.btnRefreshDevices)


        self.formLayout.setLayout(0, QFormLayout.ItemRole.FieldRole, self.videoRow)

        self.lblRow1 = QLabel(SettingsDialog)
        self.lblRow1.setObjectName(u"lblRow1")

        self.formLayout.setWidget(1, QFormLayout.ItemRole.LabelRole, self.lblRow1)

        self.cboAudio = QComboBox(SettingsDialog)
        self.cboAudio.setObjectName(u"cboAudio")

        self.formLayout.setWidget(1, QFormLayout.ItemRole.FieldRole, self.cboAudio)

        self.lblRow2 = QLabel(SettingsDialog)
        self.lblRow2.setObjectName(u"lblRow2")

        self.formLayout.setWidget(2, QFormLayout.ItemRole.LabelRole, self.lblRow2)

        self.cboMode = QComboBox(SettingsDialog)
        self.cboMode.setObjectName(u"cboMode")

        self.formLayout.setWidget(2, QFormLayout.ItemRole.FieldRole, self.cboMode)

        self.lblRow3 = QLabel(SettingsDialog)
        self.lblRow3.setObjectName(u"lblRow3")

        self.formLayout.setWidget(3, QFormLayout.ItemRole.LabelRole, self.lblRow3)

        self.cboEncoder = QComboBox(SettingsDialog)
        self.cboEncoder.setObjectName(u"cboEncoder")

        self.formLayout.setWidget(3, QFormLayout.ItemRole.FieldRole, self.cboEncoder)

        self.lblRow4 = QLabel(SettingsDialog)
        self.lblRow4.setObjectName(u"lblRow4")

        self.formLayout.setWidget(4, QFormLayout.ItemRole.LabelRole, self.lblRow4)

        self.gpuRow = QHBoxLayout()
        self.gpuRow.setSpacing(6)
        self.gpuRow.setObjectName(u"gpuRow")
        self.lblGpu = QLabel(SettingsDialog)
        self.lblGpu.setObjectName(u"lblGpu")
        self.lblGpu.setWordWrap(True)
        sizePolicy1 = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        sizePolicy1.setHorizontalStretch(0)
        sizePolicy1.setVerticalStretch(0)
        sizePolicy1.setHeightForWidth(self.lblGpu.sizePolicy().hasHeightForWidth())
        self.lblGpu.setSizePolicy(sizePolicy1)

        self.gpuRow.addWidget(self.lblGpu)

        self.btnInstallDriver = QPushButton(SettingsDialog)
        self.btnInstallDriver.setObjectName(u"btnInstallDriver")
        self.btnInstallDriver.setVisible(False)

        self.gpuRow.addWidget(self.btnInstallDriver)


        self.formLayout.setLayout(4, QFormLayout.ItemRole.FieldRole, self.gpuRow)

        self.lblRow5 = QLabel(SettingsDialog)
        self.lblRow5.setObjectName(u"lblRow5")

        self.formLayout.setWidget(5, QFormLayout.ItemRole.LabelRole, self.lblRow5)

        self.bitrateRow = QHBoxLayout()
        self.bitrateRow.setSpacing(6)
        self.bitrateRow.setObjectName(u"bitrateRow")
        self.spinBitrate = QSpinBox(SettingsDialog)
        self.spinBitrate.setObjectName(u"spinBitrate")
        self.spinBitrate.setMinimum(2)
        self.spinBitrate.setMaximum(40)
        self.spinBitrate.setValue(8)

        self.bitrateRow.addWidget(self.spinBitrate)

        self.lblBitrateHint = QLabel(SettingsDialog)
        self.lblBitrateHint.setObjectName(u"lblBitrateHint")

        self.bitrateRow.addWidget(self.lblBitrateHint)

        self.bitrateRowSpacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.bitrateRow.addItem(self.bitrateRowSpacer)


        self.formLayout.setLayout(5, QFormLayout.ItemRole.FieldRole, self.bitrateRow)

        self.lblRow6 = QLabel(SettingsDialog)
        self.lblRow6.setObjectName(u"lblRow6")

        self.formLayout.setWidget(6, QFormLayout.ItemRole.LabelRole, self.lblRow6)

        self.bufferRow = QHBoxLayout()
        self.bufferRow.setSpacing(6)
        self.bufferRow.setObjectName(u"bufferRow")
        self.spinBuffer = QSpinBox(SettingsDialog)
        self.spinBuffer.setObjectName(u"spinBuffer")
        self.spinBuffer.setMinimum(5)
        self.spinBuffer.setMaximum(480)
        self.spinBuffer.setSingleStep(5)
        self.spinBuffer.setValue(10)

        self.bufferRow.addWidget(self.spinBuffer)

        self.lblBufferHint = QLabel(SettingsDialog)
        self.lblBufferHint.setObjectName(u"lblBufferHint")

        self.bufferRow.addWidget(self.lblBufferHint)

        self.bufferRowSpacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.bufferRow.addItem(self.bufferRowSpacer)


        self.formLayout.setLayout(6, QFormLayout.ItemRole.FieldRole, self.bufferRow)

        self.lblRow7 = QLabel(SettingsDialog)
        self.lblRow7.setObjectName(u"lblRow7")

        self.formLayout.setWidget(7, QFormLayout.ItemRole.LabelRole, self.lblRow7)

        self.offsetRow = QHBoxLayout()
        self.offsetRow.setSpacing(6)
        self.offsetRow.setObjectName(u"offsetRow")
        self.spinAudioOffset = QSpinBox(SettingsDialog)
        self.spinAudioOffset.setObjectName(u"spinAudioOffset")
        self.spinAudioOffset.setMinimum(-1000)
        self.spinAudioOffset.setMaximum(1000)
        self.spinAudioOffset.setSingleStep(10)

        self.offsetRow.addWidget(self.spinAudioOffset)

        self.lblOffsetHint = QLabel(SettingsDialog)
        self.lblOffsetHint.setObjectName(u"lblOffsetHint")
        self.lblOffsetHint.setWordWrap(True)

        self.offsetRow.addWidget(self.lblOffsetHint)


        self.formLayout.setLayout(7, QFormLayout.ItemRole.FieldRole, self.offsetRow)

        self.lblRow8 = QLabel(SettingsDialog)
        self.lblRow8.setObjectName(u"lblRow8")

        self.formLayout.setWidget(8, QFormLayout.ItemRole.LabelRole, self.lblRow8)

        self.recFolderRow = QHBoxLayout()
        self.recFolderRow.setSpacing(6)
        self.recFolderRow.setObjectName(u"recFolderRow")
        self.txtRecFolder = QLineEdit(SettingsDialog)
        self.txtRecFolder.setObjectName(u"txtRecFolder")

        self.recFolderRow.addWidget(self.txtRecFolder)

        self.btnBrowseRec = QPushButton(SettingsDialog)
        self.btnBrowseRec.setObjectName(u"btnBrowseRec")

        self.recFolderRow.addWidget(self.btnBrowseRec)


        self.formLayout.setLayout(8, QFormLayout.ItemRole.FieldRole, self.recFolderRow)

        self.lblRow9 = QLabel(SettingsDialog)
        self.lblRow9.setObjectName(u"lblRow9")

        self.formLayout.setWidget(9, QFormLayout.ItemRole.LabelRole, self.lblRow9)

        self.bufFolderRow = QHBoxLayout()
        self.bufFolderRow.setSpacing(6)
        self.bufFolderRow.setObjectName(u"bufFolderRow")
        self.txtBufFolder = QLineEdit(SettingsDialog)
        self.txtBufFolder.setObjectName(u"txtBufFolder")

        self.bufFolderRow.addWidget(self.txtBufFolder)

        self.btnBrowseBuf = QPushButton(SettingsDialog)
        self.btnBrowseBuf.setObjectName(u"btnBrowseBuf")

        self.bufFolderRow.addWidget(self.btnBrowseBuf)


        self.formLayout.setLayout(9, QFormLayout.ItemRole.FieldRole, self.bufFolderRow)

        self.lblRow10 = QLabel(SettingsDialog)
        self.lblRow10.setObjectName(u"lblRow10")

        self.formLayout.setWidget(10, QFormLayout.ItemRole.LabelRole, self.lblRow10)

        self.rokuRow = QHBoxLayout()
        self.rokuRow.setSpacing(6)
        self.rokuRow.setObjectName(u"rokuRow")
        self.txtRokuIp = QLineEdit(SettingsDialog)
        self.txtRokuIp.setObjectName(u"txtRokuIp")
        self.txtRokuIp.setMaximumSize(QSize(180, 16777215))

        self.rokuRow.addWidget(self.txtRokuIp)

        self.btnDiscover = QPushButton(SettingsDialog)
        self.btnDiscover.setObjectName(u"btnDiscover")

        self.rokuRow.addWidget(self.btnDiscover)

        self.rokuRowSpacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.rokuRow.addItem(self.rokuRowSpacer)


        self.formLayout.setLayout(10, QFormLayout.ItemRole.FieldRole, self.rokuRow)


        self.rootLayout.addLayout(self.formLayout)

        self.lblStatus = QLabel(SettingsDialog)
        self.lblStatus.setObjectName(u"lblStatus")
        self.lblStatus.setWordWrap(True)
        self.lblStatus.setMinimumSize(QSize(0, 40))

        self.rootLayout.addWidget(self.lblStatus)

        self.spacerSettings = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.rootLayout.addItem(self.spacerSettings)

        self.buttonBox = QDialogButtonBox(SettingsDialog)
        self.buttonBox.setObjectName(u"buttonBox")
        self.buttonBox.setStandardButtons(QDialogButtonBox.StandardButton.Cancel|QDialogButtonBox.StandardButton.Ok)

        self.rootLayout.addWidget(self.buttonBox)


        self.retranslateUi(SettingsDialog)

        QMetaObject.connectSlotsByName(SettingsDialog)
    # setupUi

    def retranslateUi(self, SettingsDialog):
        SettingsDialog.setWindowTitle(QCoreApplication.translate("SettingsDialog", u"Settings", None))
        self.lblRow0.setText(QCoreApplication.translate("SettingsDialog", u"Video device:", None))
        self.btnRefreshDevices.setText(QCoreApplication.translate("SettingsDialog", u"Refresh", None))
        self.lblRow1.setText(QCoreApplication.translate("SettingsDialog", u"Audio device:", None))
        self.lblRow2.setText(QCoreApplication.translate("SettingsDialog", u"Video mode:", None))
        self.lblRow3.setText(QCoreApplication.translate("SettingsDialog", u"Encoder:", None))
        self.lblRow4.setText(QCoreApplication.translate("SettingsDialog", u"Graphics:", None))
        self.lblGpu.setText(QCoreApplication.translate("SettingsDialog", u"Checking...", None))
        self.btnInstallDriver.setText(QCoreApplication.translate("SettingsDialog", u"Install video driver", None))
        self.lblRow5.setText(QCoreApplication.translate("SettingsDialog", u"Video bitrate:", None))
        self.spinBitrate.setSuffix(QCoreApplication.translate("SettingsDialog", u" Mbps", None))
        self.lblBitrateHint.setText(QCoreApplication.translate("SettingsDialog", u"8 = good 1080p. Higher = better picture, bigger files.", None))
        self.lblBitrateHint.setStyleSheet(QCoreApplication.translate("SettingsDialog", u"color: gray;", None))
        self.lblRow6.setText(QCoreApplication.translate("SettingsDialog", u"Temp buffer:", None))
        self.spinBuffer.setSuffix(QCoreApplication.translate("SettingsDialog", u" min", None))
        self.lblBufferHint.setText(QCoreApplication.translate("SettingsDialog", u"Temporary video kept on disk (recordings are kept).", None))
        self.lblBufferHint.setStyleSheet(QCoreApplication.translate("SettingsDialog", u"color: gray;", None))
        self.lblRow7.setText(QCoreApplication.translate("SettingsDialog", u"Audio delay:", None))
        self.spinAudioOffset.setSuffix(QCoreApplication.translate("SettingsDialog", u" ms", None))
        self.lblOffsetHint.setText(QCoreApplication.translate("SettingsDialog", u"Sound BEFORE lips move: raise it (try 100). Sound AFTER: negative.", None))
        self.lblOffsetHint.setStyleSheet(QCoreApplication.translate("SettingsDialog", u"color: gray;", None))
        self.lblRow8.setText(QCoreApplication.translate("SettingsDialog", u"Recordings folder:", None))
        self.btnBrowseRec.setText(QCoreApplication.translate("SettingsDialog", u"Browse...", None))
        self.lblRow9.setText(QCoreApplication.translate("SettingsDialog", u"Buffer (temp) folder:", None))
        self.btnBrowseBuf.setText(QCoreApplication.translate("SettingsDialog", u"Browse...", None))
        self.lblRow10.setText(QCoreApplication.translate("SettingsDialog", u"Roku IP address:", None))
        self.btnDiscover.setText(QCoreApplication.translate("SettingsDialog", u"Find Roku", None))
        self.lblStatus.setText("")
        self.lblStatus.setStyleSheet(QCoreApplication.translate("SettingsDialog", u"color: #1a4fa0;", None))
    # retranslateUi

