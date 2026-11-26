# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'main_window.ui'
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
from PySide6.QtWidgets import (QApplication, QComboBox, QFrame, QGridLayout,
    QHBoxLayout, QHeaderView, QLabel, QPushButton,
    QSizePolicy, QSlider, QSpacerItem, QSplitter,
    QTabWidget, QToolButton, QTreeWidget, QTreeWidgetItem,
    QVBoxLayout, QWidget)

class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(1280, 760)
        self.rootLayout = QVBoxLayout(MainWindow)
        self.rootLayout.setSpacing(0)
        self.rootLayout.setObjectName(u"rootLayout")
        self.rootLayout.setContentsMargins(0, 0, 0, 0)
        self.toolbar = QWidget(MainWindow)
        self.toolbar.setObjectName(u"toolbar")
        self.toolbarLayout = QHBoxLayout(self.toolbar)
        self.toolbarLayout.setSpacing(4)
        self.toolbarLayout.setObjectName(u"toolbarLayout")
        self.toolbarLayout.setContentsMargins(6, 6, 6, 6)
        self.btnLive = QPushButton(self.toolbar)
        self.btnLive.setObjectName(u"btnLive")
        font = QFont()
        font.setPointSize(10)
        font.setBold(True)
        self.btnLive.setFont(font)

        self.toolbarLayout.addWidget(self.btnLive)

        self.spacerTb1 = QSpacerItem(12, 20, QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Minimum)

        self.toolbarLayout.addItem(self.spacerTb1)

        self.btnReplay = QPushButton(self.toolbar)
        self.btnReplay.setObjectName(u"btnReplay")

        self.toolbarLayout.addWidget(self.btnReplay)

        self.btnRew = QPushButton(self.toolbar)
        self.btnRew.setObjectName(u"btnRew")

        self.toolbarLayout.addWidget(self.btnRew)

        self.btnPlayPause = QPushButton(self.toolbar)
        self.btnPlayPause.setObjectName(u"btnPlayPause")
        self.btnPlayPause.setFont(font)

        self.toolbarLayout.addWidget(self.btnPlayPause)

        self.btnFwd = QPushButton(self.toolbar)
        self.btnFwd.setObjectName(u"btnFwd")

        self.toolbarLayout.addWidget(self.btnFwd)

        self.spacerTb2 = QSpacerItem(12, 20, QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Minimum)

        self.toolbarLayout.addItem(self.spacerTb2)

        self.btnRecord = QToolButton(self.toolbar)
        self.btnRecord.setObjectName(u"btnRecord")
        self.btnRecord.setFont(font)
        self.btnRecord.setPopupMode(QToolButton.ToolButtonPopupMode.MenuButtonPopup)
        self.btnRecord.setMinimumSize(QSize(110, 0))

        self.toolbarLayout.addWidget(self.btnRecord)

        self.lblRecTime = QLabel(self.toolbar)
        self.lblRecTime.setObjectName(u"lblRecTime")
        self.lblRecTime.setFont(font)

        self.toolbarLayout.addWidget(self.lblRecTime)

        self.spacerTb3 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.toolbarLayout.addItem(self.spacerTb3)

        self.btnRemoteSetup = QPushButton(self.toolbar)
        self.btnRemoteSetup.setObjectName(u"btnRemoteSetup")

        self.toolbarLayout.addWidget(self.btnRemoteSetup)

        self.btnTvMode = QPushButton(self.toolbar)
        self.btnTvMode.setObjectName(u"btnTvMode")
        self.btnTvMode.setFont(font)

        self.toolbarLayout.addWidget(self.btnTvMode)

        self.btnSettings = QPushButton(self.toolbar)
        self.btnSettings.setObjectName(u"btnSettings")

        self.toolbarLayout.addWidget(self.btnSettings)


        self.rootLayout.addWidget(self.toolbar)

        self.splitter = QSplitter(MainWindow)
        self.splitter.setObjectName(u"splitter")
        self.splitter.setOrientation(Qt.Orientation.Horizontal)
        self.splitter.setChildrenCollapsible(False)
        self.videoPanel = QWidget(self.splitter)
        self.videoPanel.setObjectName(u"videoPanel")
        self.videoLayout = QVBoxLayout(self.videoPanel)
        self.videoLayout.setSpacing(0)
        self.videoLayout.setObjectName(u"videoLayout")
        self.videoLayout.setContentsMargins(0, 0, 0, 0)
        self.videoFrame = QFrame(self.videoPanel)
        self.videoFrame.setObjectName(u"videoFrame")
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.videoFrame.sizePolicy().hasHeightForWidth())
        self.videoFrame.setSizePolicy(sizePolicy)
        self.videoFrame.setMinimumSize(QSize(480, 270))

        self.videoLayout.addWidget(self.videoFrame)

        self.timelineBar = QWidget(self.videoPanel)
        self.timelineBar.setObjectName(u"timelineBar")
        self.timelineLayout = QHBoxLayout(self.timelineBar)
        self.timelineLayout.setSpacing(8)
        self.timelineLayout.setObjectName(u"timelineLayout")
        self.timelineLayout.setContentsMargins(6, 6, 6, 6)
        self.sliderTimeline = QSlider(self.timelineBar)
        self.sliderTimeline.setObjectName(u"sliderTimeline")
        self.sliderTimeline.setOrientation(Qt.Orientation.Horizontal)
        self.sliderTimeline.setMaximum(1000)

        self.timelineLayout.addWidget(self.sliderTimeline)

        self.lblTimeline = QLabel(self.timelineBar)
        self.lblTimeline.setObjectName(u"lblTimeline")
        self.lblTimeline.setFont(font)
        self.lblTimeline.setMinimumSize(QSize(200, 0))
        self.lblTimeline.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.timelineLayout.addWidget(self.lblTimeline)

        self.lblVolume = QLabel(self.timelineBar)
        self.lblVolume.setObjectName(u"lblVolume")

        self.timelineLayout.addWidget(self.lblVolume)

        self.sliderVolume = QSlider(self.timelineBar)
        self.sliderVolume.setObjectName(u"sliderVolume")
        self.sliderVolume.setOrientation(Qt.Orientation.Horizontal)
        self.sliderVolume.setMaximum(100)
        self.sliderVolume.setValue(100)
        self.sliderVolume.setMaximumSize(QSize(120, 16777215))

        self.timelineLayout.addWidget(self.sliderVolume)


        self.videoLayout.addWidget(self.timelineBar)

        self.splitter.addWidget(self.videoPanel)
        self.tabSide = QTabWidget(self.splitter)
        self.tabSide.setObjectName(u"tabSide")
        self.tabSide.setMinimumSize(QSize(320, 0))
        self.tabRemote = QWidget()
        self.tabRemote.setObjectName(u"tabRemote")
        self.remoteLayout = QVBoxLayout(self.tabRemote)
        self.remoteLayout.setSpacing(8)
        self.remoteLayout.setObjectName(u"remoteLayout")
        self.remoteLayout.setContentsMargins(8, 8, 8, 8)
        self.lblRoku = QLabel(self.tabRemote)
        self.lblRoku.setObjectName(u"lblRoku")
        self.lblRoku.setWordWrap(True)

        self.remoteLayout.addWidget(self.lblRoku)

        self.rokuFindLayout = QHBoxLayout()
        self.rokuFindLayout.setObjectName(u"rokuFindLayout")
        self.btnRokuFind = QPushButton(self.tabRemote)
        self.btnRokuFind.setObjectName(u"btnRokuFind")

        self.rokuFindLayout.addWidget(self.btnRokuFind)

        self.spacerFind = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.rokuFindLayout.addItem(self.spacerFind)


        self.remoteLayout.addLayout(self.rokuFindLayout)

        self.rokuAppLayout = QHBoxLayout()
        self.rokuAppLayout.setObjectName(u"rokuAppLayout")
        self.cboApps = QComboBox(self.tabRemote)
        self.cboApps.setObjectName(u"cboApps")
        sizePolicy1 = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        sizePolicy1.setHorizontalStretch(0)
        sizePolicy1.setVerticalStretch(0)
        sizePolicy1.setHeightForWidth(self.cboApps.sizePolicy().hasHeightForWidth())
        self.cboApps.setSizePolicy(sizePolicy1)

        self.rokuAppLayout.addWidget(self.cboApps)

        self.btnLaunch = QPushButton(self.tabRemote)
        self.btnLaunch.setObjectName(u"btnLaunch")

        self.rokuAppLayout.addWidget(self.btnLaunch)


        self.remoteLayout.addLayout(self.rokuAppLayout)

        self.keypadLayout = QGridLayout()
        self.keypadLayout.setSpacing(6)
        self.keypadLayout.setObjectName(u"keypadLayout")
        self.btnKeyBack = QPushButton(self.tabRemote)
        self.btnKeyBack.setObjectName(u"btnKeyBack")
        self.btnKeyBack.setMinimumSize(QSize(0, 40))

        self.keypadLayout.addWidget(self.btnKeyBack, 0, 0, 1, 1)

        self.btnKeyHome = QPushButton(self.tabRemote)
        self.btnKeyHome.setObjectName(u"btnKeyHome")
        self.btnKeyHome.setMinimumSize(QSize(0, 40))

        self.keypadLayout.addWidget(self.btnKeyHome, 0, 2, 1, 1)

        self.btnKeyUp = QPushButton(self.tabRemote)
        self.btnKeyUp.setObjectName(u"btnKeyUp")
        self.btnKeyUp.setMinimumSize(QSize(0, 40))

        self.keypadLayout.addWidget(self.btnKeyUp, 1, 1, 1, 1)

        self.btnKeyLeft = QPushButton(self.tabRemote)
        self.btnKeyLeft.setObjectName(u"btnKeyLeft")
        self.btnKeyLeft.setMinimumSize(QSize(0, 40))

        self.keypadLayout.addWidget(self.btnKeyLeft, 2, 0, 1, 1)

        self.btnKeySelect = QPushButton(self.tabRemote)
        self.btnKeySelect.setObjectName(u"btnKeySelect")
        self.btnKeySelect.setMinimumSize(QSize(0, 40))

        self.keypadLayout.addWidget(self.btnKeySelect, 2, 1, 1, 1)

        self.btnKeyRight = QPushButton(self.tabRemote)
        self.btnKeyRight.setObjectName(u"btnKeyRight")
        self.btnKeyRight.setMinimumSize(QSize(0, 40))

        self.keypadLayout.addWidget(self.btnKeyRight, 2, 2, 1, 1)

        self.btnKeyDown = QPushButton(self.tabRemote)
        self.btnKeyDown.setObjectName(u"btnKeyDown")
        self.btnKeyDown.setMinimumSize(QSize(0, 40))

        self.keypadLayout.addWidget(self.btnKeyDown, 3, 1, 1, 1)

        self.btnKeyReplay = QPushButton(self.tabRemote)
        self.btnKeyReplay.setObjectName(u"btnKeyReplay")
        self.btnKeyReplay.setMinimumSize(QSize(0, 40))

        self.keypadLayout.addWidget(self.btnKeyReplay, 4, 0, 1, 1)

        self.btnKeyInfo = QPushButton(self.tabRemote)
        self.btnKeyInfo.setObjectName(u"btnKeyInfo")
        self.btnKeyInfo.setMinimumSize(QSize(0, 40))

        self.keypadLayout.addWidget(self.btnKeyInfo, 4, 2, 1, 1)

        self.btnKeyRev = QPushButton(self.tabRemote)
        self.btnKeyRev.setObjectName(u"btnKeyRev")
        self.btnKeyRev.setMinimumSize(QSize(0, 40))

        self.keypadLayout.addWidget(self.btnKeyRev, 5, 0, 1, 1)

        self.btnKeyPlay = QPushButton(self.tabRemote)
        self.btnKeyPlay.setObjectName(u"btnKeyPlay")
        self.btnKeyPlay.setMinimumSize(QSize(0, 40))

        self.keypadLayout.addWidget(self.btnKeyPlay, 5, 1, 1, 1)

        self.btnKeyFwd = QPushButton(self.tabRemote)
        self.btnKeyFwd.setObjectName(u"btnKeyFwd")
        self.btnKeyFwd.setMinimumSize(QSize(0, 40))

        self.keypadLayout.addWidget(self.btnKeyFwd, 5, 2, 1, 1)

        self.btnKeyVolDown = QPushButton(self.tabRemote)
        self.btnKeyVolDown.setObjectName(u"btnKeyVolDown")
        self.btnKeyVolDown.setMinimumSize(QSize(0, 40))

        self.keypadLayout.addWidget(self.btnKeyVolDown, 6, 0, 1, 1)

        self.btnKeyMute = QPushButton(self.tabRemote)
        self.btnKeyMute.setObjectName(u"btnKeyMute")
        self.btnKeyMute.setMinimumSize(QSize(0, 40))

        self.keypadLayout.addWidget(self.btnKeyMute, 6, 1, 1, 1)

        self.btnKeyVolUp = QPushButton(self.tabRemote)
        self.btnKeyVolUp.setObjectName(u"btnKeyVolUp")
        self.btnKeyVolUp.setMinimumSize(QSize(0, 40))

        self.keypadLayout.addWidget(self.btnKeyVolUp, 6, 2, 1, 1)


        self.remoteLayout.addLayout(self.keypadLayout)

        self.lblRemoteNote = QLabel(self.tabRemote)
        self.lblRemoteNote.setObjectName(u"lblRemoteNote")
        self.lblRemoteNote.setWordWrap(True)

        self.remoteLayout.addWidget(self.lblRemoteNote)

        self.spacerRemote = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.remoteLayout.addItem(self.spacerRemote)

        self.tabSide.addTab(self.tabRemote, "")
        self.tabRecordings = QWidget()
        self.tabRecordings.setObjectName(u"tabRecordings")
        self.recordingsLayout = QVBoxLayout(self.tabRecordings)
        self.recordingsLayout.setSpacing(6)
        self.recordingsLayout.setObjectName(u"recordingsLayout")
        self.recordingsLayout.setContentsMargins(6, 6, 6, 6)
        self.treeRecordings = QTreeWidget(self.tabRecordings)
        self.treeRecordings.setObjectName(u"treeRecordings")
        self.treeRecordings.setRootIsDecorated(False)
        self.treeRecordings.setAlternatingRowColors(True)

        self.recordingsLayout.addWidget(self.treeRecordings)

        self.recButtonsLayout = QHBoxLayout()
        self.recButtonsLayout.setObjectName(u"recButtonsLayout")
        self.btnRecPlay = QPushButton(self.tabRecordings)
        self.btnRecPlay.setObjectName(u"btnRecPlay")

        self.recButtonsLayout.addWidget(self.btnRecPlay)

        self.btnRecRename = QPushButton(self.tabRecordings)
        self.btnRecRename.setObjectName(u"btnRecRename")

        self.recButtonsLayout.addWidget(self.btnRecRename)

        self.btnRecDelete = QPushButton(self.tabRecordings)
        self.btnRecDelete.setObjectName(u"btnRecDelete")

        self.recButtonsLayout.addWidget(self.btnRecDelete)

        self.btnRecFolder = QPushButton(self.tabRecordings)
        self.btnRecFolder.setObjectName(u"btnRecFolder")

        self.recButtonsLayout.addWidget(self.btnRecFolder)

        self.btnRecRefresh = QPushButton(self.tabRecordings)
        self.btnRecRefresh.setObjectName(u"btnRecRefresh")

        self.recButtonsLayout.addWidget(self.btnRecRefresh)


        self.recordingsLayout.addLayout(self.recButtonsLayout)

        self.tabSide.addTab(self.tabRecordings, "")
        self.tabSchedule = QWidget()
        self.tabSchedule.setObjectName(u"tabSchedule")
        self.scheduleLayout = QVBoxLayout(self.tabSchedule)
        self.scheduleLayout.setSpacing(6)
        self.scheduleLayout.setObjectName(u"scheduleLayout")
        self.scheduleLayout.setContentsMargins(6, 6, 6, 6)
        self.treeSchedule = QTreeWidget(self.tabSchedule)
        self.treeSchedule.setObjectName(u"treeSchedule")
        self.treeSchedule.setRootIsDecorated(False)
        self.treeSchedule.setAlternatingRowColors(True)

        self.scheduleLayout.addWidget(self.treeSchedule)

        self.lblSchedNote = QLabel(self.tabSchedule)
        self.lblSchedNote.setObjectName(u"lblSchedNote")
        self.lblSchedNote.setWordWrap(True)

        self.scheduleLayout.addWidget(self.lblSchedNote)

        self.schedButtonsLayout = QHBoxLayout()
        self.schedButtonsLayout.setObjectName(u"schedButtonsLayout")
        self.btnSchedAdd = QPushButton(self.tabSchedule)
        self.btnSchedAdd.setObjectName(u"btnSchedAdd")

        self.schedButtonsLayout.addWidget(self.btnSchedAdd)

        self.btnSchedEdit = QPushButton(self.tabSchedule)
        self.btnSchedEdit.setObjectName(u"btnSchedEdit")

        self.schedButtonsLayout.addWidget(self.btnSchedEdit)

        self.btnSchedDelete = QPushButton(self.tabSchedule)
        self.btnSchedDelete.setObjectName(u"btnSchedDelete")

        self.schedButtonsLayout.addWidget(self.btnSchedDelete)


        self.scheduleLayout.addLayout(self.schedButtonsLayout)

        self.tabSide.addTab(self.tabSchedule, "")
        self.splitter.addWidget(self.tabSide)

        self.rootLayout.addWidget(self.splitter)

        self.statusBar = QWidget(MainWindow)
        self.statusBar.setObjectName(u"statusBar")
        self.statusLayout = QHBoxLayout(self.statusBar)
        self.statusLayout.setSpacing(8)
        self.statusLayout.setObjectName(u"statusLayout")
        self.statusLayout.setContentsMargins(6, 6, 6, 6)
        self.lblStatus = QLabel(self.statusBar)
        self.lblStatus.setObjectName(u"lblStatus")
        sizePolicy2 = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        sizePolicy2.setHorizontalStretch(0)
        sizePolicy2.setVerticalStretch(0)
        sizePolicy2.setHeightForWidth(self.lblStatus.sizePolicy().hasHeightForWidth())
        self.lblStatus.setSizePolicy(sizePolicy2)

        self.statusLayout.addWidget(self.lblStatus)

        self.lblEncoder = QLabel(self.statusBar)
        self.lblEncoder.setObjectName(u"lblEncoder")

        self.statusLayout.addWidget(self.lblEncoder)


        self.rootLayout.addWidget(self.statusBar)


        self.retranslateUi(MainWindow)

        self.tabSide.setCurrentIndex(0)


        QMetaObject.connectSlotsByName(MainWindow)
    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"Capture DVR", None))
        self.btnLive.setText(QCoreApplication.translate("MainWindow", u"Live TV", None))
#if QT_CONFIG(tooltip)
        self.btnLive.setToolTip(QCoreApplication.translate("MainWindow", u"Jump to live", None))
#endif // QT_CONFIG(tooltip)
        self.btnReplay.setText(QCoreApplication.translate("MainWindow", u"\u21ba Replay", None))
#if QT_CONFIG(tooltip)
        self.btnReplay.setToolTip(QCoreApplication.translate("MainWindow", u"Roku instant replay / recording back 8 s", None))
#endif // QT_CONFIG(tooltip)
        self.btnRew.setText(QCoreApplication.translate("MainWindow", u"\u25c0\u25c0 Rew", None))
#if QT_CONFIG(tooltip)
        self.btnRew.setToolTip(QCoreApplication.translate("MainWindow", u"Roku rewind / recording back 30 s", None))
#endif // QT_CONFIG(tooltip)
        self.btnPlayPause.setText(QCoreApplication.translate("MainWindow", u"\u25b6 \u275a\u275a Play/Pause", None))
#if QT_CONFIG(tooltip)
        self.btnPlayPause.setToolTip(QCoreApplication.translate("MainWindow", u"Roku play/pause / recording play/pause", None))
#endif // QT_CONFIG(tooltip)
        self.btnFwd.setText(QCoreApplication.translate("MainWindow", u"FF \u25b6\u25b6", None))
#if QT_CONFIG(tooltip)
        self.btnFwd.setToolTip(QCoreApplication.translate("MainWindow", u"Roku fast-forward / recording ahead 30 s", None))
#endif // QT_CONFIG(tooltip)
        self.btnRecord.setText(QCoreApplication.translate("MainWindow", u"\u25cf Record", None))
#if QT_CONFIG(tooltip)
        self.btnRecord.setToolTip(QCoreApplication.translate("MainWindow", u"Start / stop recording. Arrow = record for a set time.", None))
#endif // QT_CONFIG(tooltip)
        self.lblRecTime.setText("")
        self.lblRecTime.setStyleSheet(QCoreApplication.translate("MainWindow", u"color: red;", None))
        self.btnRemoteSetup.setText(QCoreApplication.translate("MainWindow", u"Remote Setup", None))
#if QT_CONFIG(tooltip)
        self.btnRemoteSetup.setToolTip(QCoreApplication.translate("MainWindow", u"Map the buttons on your remote", None))
#endif // QT_CONFIG(tooltip)
        self.btnTvMode.setText(QCoreApplication.translate("MainWindow", u"TV Mode", None))
#if QT_CONFIG(tooltip)
        self.btnTvMode.setToolTip(QCoreApplication.translate("MainWindow", u"Full screen for the TV (F11 or the remote button to exit)", None))
#endif // QT_CONFIG(tooltip)
        self.btnSettings.setText(QCoreApplication.translate("MainWindow", u"\u2699 Settings", None))
        self.videoFrame.setStyleSheet(QCoreApplication.translate("MainWindow", u"background-color: black;", None))
        self.lblTimeline.setText("")
        self.lblVolume.setText(QCoreApplication.translate("MainWindow", u"Vol", None))
        self.lblRoku.setText(QCoreApplication.translate("MainWindow", u"Roku: not connected", None))
        self.btnRokuFind.setText(QCoreApplication.translate("MainWindow", u"Find Roku", None))
        self.btnLaunch.setText(QCoreApplication.translate("MainWindow", u"Launch", None))
        self.btnKeyBack.setText(QCoreApplication.translate("MainWindow", u"\u2190 Back", None))
        self.btnKeyBack.setProperty(u"rokuKey", QCoreApplication.translate("MainWindow", u"Back", None))
        self.btnKeyHome.setText(QCoreApplication.translate("MainWindow", u"\u2302 Home", None))
        self.btnKeyHome.setProperty(u"rokuKey", QCoreApplication.translate("MainWindow", u"Home", None))
        self.btnKeyUp.setText(QCoreApplication.translate("MainWindow", u"\u25b2", None))
        self.btnKeyUp.setProperty(u"rokuKey", QCoreApplication.translate("MainWindow", u"Up", None))
        self.btnKeyLeft.setText(QCoreApplication.translate("MainWindow", u"\u25c0", None))
        self.btnKeyLeft.setProperty(u"rokuKey", QCoreApplication.translate("MainWindow", u"Left", None))
        self.btnKeySelect.setText(QCoreApplication.translate("MainWindow", u"OK", None))
        self.btnKeySelect.setProperty(u"rokuKey", QCoreApplication.translate("MainWindow", u"Select", None))
        self.btnKeyRight.setText(QCoreApplication.translate("MainWindow", u"\u25b6", None))
        self.btnKeyRight.setProperty(u"rokuKey", QCoreApplication.translate("MainWindow", u"Right", None))
        self.btnKeyDown.setText(QCoreApplication.translate("MainWindow", u"\u25bc", None))
        self.btnKeyDown.setProperty(u"rokuKey", QCoreApplication.translate("MainWindow", u"Down", None))
        self.btnKeyReplay.setText(QCoreApplication.translate("MainWindow", u"\u21ba Replay", None))
        self.btnKeyReplay.setProperty(u"rokuKey", QCoreApplication.translate("MainWindow", u"InstantReplay", None))
        self.btnKeyInfo.setText(QCoreApplication.translate("MainWindow", u"\u2731 Options", None))
        self.btnKeyInfo.setProperty(u"rokuKey", QCoreApplication.translate("MainWindow", u"Info", None))
        self.btnKeyRev.setText(QCoreApplication.translate("MainWindow", u"\u25c0\u25c0", None))
        self.btnKeyRev.setProperty(u"rokuKey", QCoreApplication.translate("MainWindow", u"Rev", None))
        self.btnKeyPlay.setText(QCoreApplication.translate("MainWindow", u"\u25b6 \u275a\u275a", None))
        self.btnKeyPlay.setProperty(u"rokuKey", QCoreApplication.translate("MainWindow", u"Play", None))
        self.btnKeyFwd.setText(QCoreApplication.translate("MainWindow", u"\u25b6\u25b6", None))
        self.btnKeyFwd.setProperty(u"rokuKey", QCoreApplication.translate("MainWindow", u"Fwd", None))
        self.btnKeyVolDown.setText(QCoreApplication.translate("MainWindow", u"Vol \u2212", None))
        self.btnKeyVolDown.setProperty(u"rokuKey", QCoreApplication.translate("MainWindow", u"VolumeDown", None))
        self.btnKeyMute.setText(QCoreApplication.translate("MainWindow", u"Mute", None))
        self.btnKeyMute.setProperty(u"rokuKey", QCoreApplication.translate("MainWindow", u"VolumeMute", None))
        self.btnKeyVolUp.setText(QCoreApplication.translate("MainWindow", u"Vol +", None))
        self.btnKeyVolUp.setProperty(u"rokuKey", QCoreApplication.translate("MainWindow", u"VolumeUp", None))
        self.lblRemoteNote.setStyleSheet(QCoreApplication.translate("MainWindow", u"color: gray;", None))
        self.lblRemoteNote.setText(QCoreApplication.translate("MainWindow", u"Controls the Roku over your network. Roku volume buttons only work on Roku TVs / soundbars - use the Vol slider under the video for PC volume.", None))
        self.tabSide.setTabText(self.tabSide.indexOf(self.tabRemote), QCoreApplication.translate("MainWindow", u"Roku Remote", None))
        ___qtreewidgetitem = self.treeRecordings.headerItem()
        ___qtreewidgetitem.setText(2, QCoreApplication.translate("MainWindow", u"Size", None))
        ___qtreewidgetitem.setText(1, QCoreApplication.translate("MainWindow", u"Date", None))
        ___qtreewidgetitem.setText(0, QCoreApplication.translate("MainWindow", u"Name", None))
        self.btnRecPlay.setText(QCoreApplication.translate("MainWindow", u"Play", None))
        self.btnRecRename.setText(QCoreApplication.translate("MainWindow", u"Rename", None))
        self.btnRecDelete.setText(QCoreApplication.translate("MainWindow", u"Delete", None))
        self.btnRecFolder.setText(QCoreApplication.translate("MainWindow", u"Folder", None))
        self.btnRecRefresh.setText(QCoreApplication.translate("MainWindow", u"Refresh", None))
        self.tabSide.setTabText(self.tabSide.indexOf(self.tabRecordings), QCoreApplication.translate("MainWindow", u"Recordings", None))
        ___qtreewidgetitem1 = self.treeSchedule.headerItem()
        ___qtreewidgetitem1.setText(3, QCoreApplication.translate("MainWindow", u"Repeat", None))
        ___qtreewidgetitem1.setText(2, QCoreApplication.translate("MainWindow", u"Length", None))
        ___qtreewidgetitem1.setText(1, QCoreApplication.translate("MainWindow", u"Next", None))
        ___qtreewidgetitem1.setText(0, QCoreApplication.translate("MainWindow", u"Name", None))
        self.lblSchedNote.setStyleSheet(QCoreApplication.translate("MainWindow", u"color: gray;", None))
        self.lblSchedNote.setText(QCoreApplication.translate("MainWindow", u"Capture DVR must be open for schedules to record. The PC is kept awake while a recording is coming up.", None))
        self.btnSchedAdd.setText(QCoreApplication.translate("MainWindow", u"Add...", None))
        self.btnSchedEdit.setText(QCoreApplication.translate("MainWindow", u"Edit...", None))
        self.btnSchedDelete.setText(QCoreApplication.translate("MainWindow", u"Delete", None))
        self.tabSide.setTabText(self.tabSide.indexOf(self.tabSchedule), QCoreApplication.translate("MainWindow", u"Schedule", None))
        self.lblStatus.setText(QCoreApplication.translate("MainWindow", u"Ready", None))
        self.lblEncoder.setText("")
    # retranslateUi

