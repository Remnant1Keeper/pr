from PySide6.QtCore import Qt, QRectF, QPointF
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import QSplitter, QSplitterHandle, QDialog, QLineEdit, QLabel, QFileDialog, QVBoxLayout, QMessageBox as NativeMessageBox
from vector_style.design_system import tokens
from vector_dialogs import ThemedDialog

class DividerHandle(QSplitterHandle):
    def __init__(self, orientation, parent):
        super().__init__(orientation, parent); self.hovered = False; self.dragging = False
        self.setMouseTracking(True)
    def enterEvent(self, event): self.hovered=True; self.update(); super().enterEvent(event)
    def leaveEvent(self, event): self.hovered=False; self.update(); super().leaveEvent(event)
    def mousePressEvent(self, event): self.dragging=True; self.update(); super().mousePressEvent(event)
    def mouseReleaseEvent(self, event): self.dragging=False; self.update(); super().mouseReleaseEvent(event)
    def paintEvent(self, event):
        painter=QPainter(self); painter.setRenderHint(QPainter.Antialiasing); t=tokens()
        active=self.hovered or self.dragging
        color=QColor(t['accent'] if active else t['subtle'])
        if not active: color.setAlpha(110)
        painter.setPen(Qt.NoPen); painter.setBrush(color)
        w,h=self.width(), self.height(); length=max(40.,h*.32); radius=4. if active else 3.
        painter.drawRoundedRect(QRectF(w/2-radius,h/2-length/2,radius*2,length),radius,radius)
        if active:
            for y in (h/2-length/2-10,h/2+length/2+10): painter.drawEllipse(QPointF(w/2,y),2.2,2.2)

class DividerSplitter(QSplitter):
    def __init__(self, orientation, parent=None):
        super().__init__(orientation,parent); self.setHandleWidth(22); self.setChildrenCollapsible(False)
    def createHandle(self): return DividerHandle(self.orientation(),self)

class StyledMessageBox:
    Yes=NativeMessageBox.Yes; No=NativeMessageBox.No; Ok=NativeMessageBox.Ok
    @staticmethod
    def _show(parent,title,text,question=False):
        dialog=ThemedDialog(parent,title,icon_name='warning' if question else 'help',width=450)
        label=QLabel(str(text)); label.setWordWrap(True); label.setTextFormat(Qt.PlainText); label.setTextInteractionFlags(Qt.TextSelectableByMouse); dialog.body_layout.addWidget(label)
        if question:
            cancel=dialog.add_button('Отмена','secondary',dialog.reject)
            dialog.add_button('Да','danger',dialog.accept)
            cancel.setFocus()
            return StyledMessageBox.Yes if dialog.exec()==QDialog.Accepted else StyledMessageBox.No
        dialog.add_button('OK','primary',dialog.accept,default=True)
        dialog.exec(); return StyledMessageBox.Ok
    @staticmethod
    def warning(parent,title,text,*args,**kwargs): return StyledMessageBox._show(parent,title,text)
    @staticmethod
    def information(parent,title,text,*args,**kwargs): return StyledMessageBox._show(parent,title,text)
    @staticmethod
    def question(parent,title,text,*args,**kwargs): return StyledMessageBox._show(parent,title,text,True)

class StyledInputDialog:
    @staticmethod
    def getText(parent,title,label, *args, text='', **kwargs):
        dialog=ThemedDialog(parent,title,width=450)
        caption=QLabel(label); caption.setWordWrap(True); dialog.body_layout.addWidget(caption)
        edit=QLineEdit(text); dialog.body_layout.addWidget(edit)
        dialog.add_button('Отмена','secondary',dialog.reject)
        dialog.add_button('OK','primary',dialog.accept,default=True)
        edit.selectAll(); edit.setFocus()
        accepted=dialog.exec()==QDialog.Accepted
        return edit.text(), accepted

class StyledFileDialog:
    @staticmethod
    def getOpenFileName(parent,caption='',directory='',filter=''):
        dialog=ThemedDialog(parent,caption,width=760,height=540)
        file=QFileDialog(dialog,caption,directory,filter)
        file.setOption(QFileDialog.DontUseNativeDialog,True)
        file.setSizeGripEnabled(False)
        file.setFileMode(QFileDialog.ExistingFile)
        file.setWindowFlags(Qt.Widget)
        file.accepted.connect(dialog.accept); file.rejected.connect(dialog.reject)
        dialog.body_layout.addWidget(file)
        accepted=dialog.exec()==QDialog.Accepted
        files=file.selectedFiles()
        return (files[0] if accepted and files else '', file.selectedNameFilter())
