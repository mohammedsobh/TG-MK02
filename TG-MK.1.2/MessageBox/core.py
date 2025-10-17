from PyQt5.QtWidgets import QWidget, QMessageBox


class MessageBox(QWidget):

    def show_info_message(self, Head, masseg):
        # Show an informational message box
        QMessageBox.information(self, Head, masseg)

    def show_yes_no_message(self, Head, masseg):
        # Show a Yes/No message box
        reply = QMessageBox.question(self, Head, masseg,
                                     QMessageBox.Yes | QMessageBox.No,
                                     QMessageBox.No)
        return reply

    def show_error_message(self, Head, masseg):
        # Show an error message box
        QMessageBox.critical(self, Head, masseg)
