from pathlib import Path

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QDesktopServices, QPixmap
from PySide6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QDialog,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from About import About


TABLE_ROW_COUNT = 50
TABLE_HEADERS = ("ID", "Original Grades", "Corrected Grades")


class AboutDialog(QDialog):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("About Grade Correction")
        self.setObjectName("aboutDialog")
        self.setModal(True)
        self.setMinimumWidth(420)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 26, 28, 24)
        layout.setSpacing(14)

        title = QLabel("Grade Correction")
        title.setObjectName("aboutTitle")
        layout.addWidget(title)

        description = QLabel(
            "A simple workspace for reviewing and correcting student grades."
        )
        description.setObjectName("aboutDescription")
        description.setWordWrap(True)
        layout.addWidget(description)

        repository_label = QLabel("GitHub repository")
        repository_label.setObjectName("fieldLabel")
        layout.addWidget(repository_label)

        self.github_url = QLineEdit()
        self.github_url.setObjectName("githubUrl")
        self.github_url.setPlaceholderText(
            "https://github.com/your-name/your-repository"
        )
        layout.addWidget(self.github_url)

        close_button = QPushButton("Close")
        close_button.setObjectName("secondaryButton")
        close_button.clicked.connect(self.accept)
        layout.addWidget(close_button, alignment=Qt.AlignmentFlag.AlignRight)


class GradeCorrectionWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()

        self.about_window = None
        self.student_ids = []
        self.original_grades = []
        self.corrected_grades = []
        self.selected_file = ""

        self.setWindowTitle("Grade Correction")
        self.setMinimumSize(820, 620)
        self.resize(1040, 760)

        self._build_ui()

    def _build_ui(self) -> None:
        central_widget = QWidget()
        central_widget.setObjectName("centralWidget")
        self.setCentralWidget(central_widget)

        root_layout = QVBoxLayout(central_widget)
        root_layout.setContentsMargins(34, 30, 34, 28)
        root_layout.setSpacing(20)

        heading_layout = QHBoxLayout()
        heading_text = QVBoxLayout()
        heading_text.setSpacing(5)

        title = QLabel("Grade correction")
        title.setObjectName("pageTitle")
        heading_text.addWidget(title)

        subtitle = QLabel("Review original grades and prepare corrected results.")
        subtitle.setObjectName("pageSubtitle")
        heading_text.addWidget(subtitle)
        heading_layout.addLayout(heading_text)
        heading_layout.addStretch()

        self.about_button = QPushButton("About")
        self.about_button.setObjectName("secondaryButton")
        self.about_button.clicked.connect(self.show_about)
        heading_layout.addWidget(self.about_button, alignment=Qt.AlignmentFlag.AlignTop)
        root_layout.addLayout(heading_layout)

        file_card = QFrame()
        file_card.setObjectName("card")
        file_layout = QHBoxLayout(file_card)
        file_layout.setContentsMargins(20, 17, 20, 17)
        file_layout.setSpacing(16)

        file_text = QVBoxLayout()
        file_text.setSpacing(4)
        file_title = QLabel("Grades file")
        file_title.setObjectName("sectionTitle")
        file_text.addWidget(file_title)
        self.file_status = QLabel("No CSV file selected")
        self.file_status.setObjectName("fileStatus")
        self.file_status.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        file_text.addWidget(self.file_status)
        file_layout.addLayout(file_text, stretch=1)

        self.select_file_button = QPushButton("Choose CSV")
        self.select_file_button.setObjectName("primaryButton")
        self.select_file_button.clicked.connect(self.select_csv_file)
        file_layout.addWidget(self.select_file_button)
        root_layout.addWidget(file_card)

        table_card = QFrame()
        table_card.setObjectName("card")
        table_layout = QVBoxLayout(table_card)
        table_layout.setContentsMargins(20, 18, 20, 16)
        table_layout.setSpacing(12)

        table_heading = QHBoxLayout()
        table_title = QLabel("Student grades")
        table_title.setObjectName("sectionTitle")
        table_heading.addWidget(table_title)
        table_heading.addStretch()
        table_hint = QLabel("Up to 50 students")
        table_hint.setObjectName("subtleText")
        table_heading.addWidget(table_hint)
        table_layout.addLayout(table_heading)

        self.grades_table = QTableWidget(TABLE_ROW_COUNT, len(TABLE_HEADERS))
        self.grades_table.setObjectName("gradesTable")
        self.grades_table.setHorizontalHeaderLabels(TABLE_HEADERS)
        self.grades_table.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOn
        )
        self.grades_table.verticalHeader().setVisible(False)
        self.grades_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.grades_table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        self.grades_table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )
        self.grades_table.setAlternatingRowColors(True)
        self.grades_table.setShowGrid(False)
        self.grades_table.horizontalHeader().setStretchLastSection(True)
        self.grades_table.horizontalHeader().setSectionResizeMode(
            self.grades_table.horizontalHeader().ResizeMode.Stretch
        )
        self.grades_table.setMinimumHeight(300)
        table_layout.addWidget(self.grades_table)
        root_layout.addWidget(table_card, stretch=1)

        actions_layout = QHBoxLayout()
        actions_layout.setSpacing(12)

        bonus_label = QLabel("Correction points")
        bonus_label.setObjectName("fieldLabel")
        actions_layout.addWidget(bonus_label)

        self.bonus_input = QSpinBox()
        self.bonus_input.setObjectName("bonusInput")
        self.bonus_input.setRange(-999999, 999999)
        self.bonus_input.setValue(0)
        self.bonus_input.setFixedWidth(130)
        self.bonus_input.setToolTip("Enter the points to apply, then press Enter.")
        self.bonus_input.editingFinished.connect(self.apply_bonus_points)
        actions_layout.addWidget(self.bonus_input)

        actions_layout.addStretch()

        self.update_file_button = QPushButton("Update File")
        self.update_file_button.setObjectName("primaryButton")
        self.update_file_button.clicked.connect(self.update_file)
        actions_layout.addWidget(self.update_file_button)
        root_layout.addLayout(actions_layout)

    def select_csv_file(self) -> None:
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select grades CSV",
            "",
            "CSV files (*.csv);;All files (*)",
        )
        if not file_path:
            return

        self.selected_file = file_path
        self.file_status.setText(Path(file_path).name)
        self.file_status.setToolTip(file_path)
        self.load_grades_from_file()

    def load_grades_from_file(self) -> None:
        if not self.selected_file:
            return

        self.student_ids.clear()
        self.original_grades.clear()
        self.corrected_grades.clear()

        with open(self.selected_file, 'r') as csv_file:
            first_line = True
            for line in csv_file:
                clean_line = line.strip()
                if not clean_line:
                    continue

                if first_line:
                    first_line = False
                    continue

                parts = clean_line.split(',')
                student_id = parts[0].strip()
                grade = int(parts[1].strip())

                self.student_ids.append(student_id)
                self.original_grades.append(grade)
                self.corrected_grades.append(grade)

        self.populate_table()


    def populate_table(self) -> None:
        """Refresh the fixed-size table from the three grade lists."""
        columns = (
            self.student_ids,
            self.original_grades,
            self.corrected_grades,
        )
        self.grades_table.clearContents()

        for row in range(TABLE_ROW_COUNT):
            for column, values in enumerate(columns):
                if row >= len(values):
                    continue

                item = QTableWidgetItem(str(values[row]))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.grades_table.setItem(row, column, item)

    def apply_bonus_points(self) -> None:
        bonus = self.bonus_input.value()
        updated_grades = []

        for original_grade in self.original_grades:
            new_grade = original_grade + bonus
            if new_grade > 100:
                new_grade = 100
            updated_grades.append(new_grade)

        self.corrected_grades = updated_grades
        self.populate_table()

    def update_file(self) -> None:
        if not self.selected_file:
            return

        with open(self.selected_file, 'w') as csv_file:
            csv_file.write('ID,Grade\n')
            for i in range(len(self.student_ids)):
                student_id = self.student_ids[i]
                corrected_grade = self.corrected_grades[i]
                csv_file.write(f"{student_id},{corrected_grade}\n")

        self.open_updated_file(self.selected_file)


    @staticmethod
    def open_updated_file(file_path: str) -> None:
        """Open a file with the operating system's default application."""
        path = Path(file_path)
        if not path.is_file():
            raise FileNotFoundError(f"Updated file does not exist: {path}")

        if not QDesktopServices.openUrl(QUrl.fromLocalFile(str(path.resolve()))):
            raise RuntimeError(f"Could not open updated file: {path}")

    def show_about(self) -> None:
        if self.about_window is None:
            self.about_window = About()
        self.about_window.show()
        self.about_window.raise_()
        self.about_window.activateWindow()


def main() -> None:
    app = QApplication([])
    stylesheet_path = Path(__file__).with_name("style.qss")
    app.setStyleSheet(stylesheet_path.read_text(encoding="utf-8"))

    window = GradeCorrectionWindow()
    window.show()
    app.exec()


if __name__ == "__main__":
    main()