from PySide6.QtWidgets import QApplication, QWidget, QLabel, QPushButton
from PySide6.QtGui import QPixmap

class About(QWidget):

    def __init__(self):
        super().__init__()

        self.setWindowTitle('About Me')
        self.setStyleSheet('font-size: 20px')
        self.resize(600,600)

        self.my_name = QLabel('Erel Vardi', self)
        self.my_name.setGeometry(20, 20, 300, 30)
        self.my_name.setStyleSheet('font-weight: bold')

        image = QPixmap('WalterWhite.jpg').scaled(300,300)

        self.my_picture = QLabel(self)
        self.my_picture.setGeometry(20, 60, 300, 300)
        self.my_picture.setPixmap(image)

        self.email = QLabel('Email: Erelvardi3@gmail.com', self)
        self.email.setGeometry(20, 400, 600, 30)
        self.email_button = QPushButton('Copy Email', self)
        self.email_button.setGeometry(300, 400, 200, 30)
        self.email_button.clicked.connect(self.copy_email)

        self.linkedin = QLabel("LinkedIn: <a href =  'https://www.linkedin.com/feed/foryou/'>LinkedIn Profile </a>", self)
        self.linkedin.setGeometry(20, 450, 600, 30)
        self.linkedin.setOpenExternalLinks(True)

        self.github_button = QLabel("GitHub: <a href =  'https://github.com/erelvardi3/HomeWorkLesson4'>GitHub Repository </a>", self)
        self.github_button.setGeometry(20, 500, 600, 30)
        self.github_button.setOpenExternalLinks(True)

        self.close_button = QPushButton ('Close', self)
        self.close_button.setGeometry(450, 550, 120, 30)
        self.close_button.clicked.connect(self.close)


    def copy_email(self):
        QApplication.clipboard().setText('Erelvardi3@gmail.com')




if __name__ == '__main__':
    app = QApplication()
    window = About()
    window.show()
    app.exec()