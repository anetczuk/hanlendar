# Copyright (c) 2026 Hanlendar contributors
# SPDX-License-Identifier: MIT

import unittest
from unittest.mock import Mock, patch

from PyQt5.QtCore import QRect
from PyQt5.QtGui import QColor, QImage, QPainter
from PyQt5.QtWidgets import QApplication, QMenu

from hanlendar.domainmodel.local.task import LocalTask
from hanlendar.domainmodel.taskoccurrence import TaskOccurrence
from hanlendar.gui.widget.monthcalendar import MonthCalendar


class MonthCalendarTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.calendar = MonthCalendar()
        self.addCleanup(self.calendar.close)
        self.day = self.calendar.selectedDate()
        self.rect = QRect(0, 0, 120, 110)
        self.calendar.dateToCellRect[self.day] = self.rect
        self.entries = [TaskOccurrence(LocalTask(f"Task {n}")) for n in range(1, 8)]
        self.calendar.data = Mock()
        self.calendar.data.getTaskOccurrences.return_value = self.entries

    def test_partial_row_is_neither_drawn_nor_selectable(self):
        image = QImage(120, 140, QImage.Format_RGB32)
        image.fill(QColor("white"))
        painter = QPainter(image)
        try:
            self.calendar.paintCell(painter, self.rect, self.day)
        finally:
            painter.end()
        self.assertNotEqual(image.pixelColor(40, 88), QColor("white"))
        self.assertEqual(image.pixelColor(40, 112), QColor("white"))
        with patch.object(self.calendar, "clickedItemRow", return_value=5):
            self.assertEqual(self.calendar.clickedTaskIndex(self.day), (-1, None))

    def test_header_lists_only_hidden_tasks_and_selects_the_chosen_task(self):
        def choose(menu, _pos):
            self.assertEqual([action.text() for action in menu.actions()], ["Task 5", "Task 6", "Task 7"])
            return menu.actions()[-1]

        selected = []
        self.calendar.selectedTask.connect(selected.append)
        with patch.object(self.calendar, "clickedItemRow", return_value=0), patch.object(QMenu, "exec_", choose):
            self.calendar.dateClicked(self.day)
        self.assertEqual(selected, [self.entries[-1].task])

    def test_all_tasks_fit_after_resize(self):
        self.calendar.dateToCellRect[self.day] = QRect(0, 0, 120, 160)
        with patch.object(self.calendar, "clickedItemRow", return_value=7):
            self.assertEqual(self.calendar.clickedTaskIndex(self.day), (6, self.entries[-1].task))
