"""Crisp vector icons rendered via QPainter — zero emoji font dependency."""
from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPainterPath, QPen, QPixmap, QPolygonF


def _pixmap(name: str, color: str, size: int) -> QPixmap:
    pm = QPixmap(size, size)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing, True)
    c = QColor(color)
    s = float(size)
    stroke = max(1.5, s * 0.1)
    pen = QPen(c, stroke, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
    p.setPen(pen)
    p.setBrush(Qt.NoBrush)

    if name == "play":
        p.setPen(Qt.NoPen)
        p.setBrush(c)
        m = s * 0.2
        poly = QPolygonF([
            QPointF(m + s * 0.06, m),
            QPointF(s - m, s * 0.5),
            QPointF(m + s * 0.06, s - m),
        ])
        p.drawPolygon(poly)
    elif name == "pause":
        p.setPen(Qt.NoPen)
        p.setBrush(c)
        w = s * 0.16
        h = s * 0.56
        y = (s - h) / 2.0
        p.drawRoundedRect(QRectF(s * 0.27, y, w, h), 2.0, 2.0)
        p.drawRoundedRect(QRectF(s * 0.57, y, w, h), 2.0, 2.0)
    elif name == "step":
        # Play triangle + vertical bar
        p.setPen(Qt.NoPen)
        p.setBrush(c)
        poly = QPolygonF([
            QPointF(s * 0.18, s * 0.22),
            QPointF(s * 0.64, s * 0.5),
            QPointF(s * 0.18, s * 0.78),
        ])
        p.drawPolygon(poly)
        p.drawRoundedRect(QRectF(s * 0.70, s * 0.22, s * 0.13, s * 0.56), 1.5, 1.5)
    elif name == "reset":
        rect = QRectF(s * 0.2, s * 0.2, s * 0.6, s * 0.6)
        p.drawArc(rect, 35 * 16, 295 * 16)
        # Arrowhead at top-right
        p.drawLine(QPointF(s * 0.76, s * 0.22), QPointF(s * 0.76, s * 0.40))
        p.drawLine(QPointF(s * 0.76, s * 0.40), QPointF(s * 0.58, s * 0.40))
    elif name == "fast_loop":
        # Circular loop arrow with play dot inside
        rect = QRectF(s * 0.16, s * 0.16, s * 0.68, s * 0.68)
        p.drawArc(rect, 40 * 16, 285 * 16)
        poly = QPolygonF([
            QPointF(s * 0.78, s * 0.26),
            QPointF(s * 0.88, s * 0.46),
            QPointF(s * 0.64, s * 0.42),
        ])
        p.setPen(Qt.NoPen)
        p.setBrush(c)
        p.drawPolygon(poly)
    elif name == "fast_all":
        # Double triangle + end bar
        p.setPen(Qt.NoPen)
        p.setBrush(c)
        p.drawPolygon(QPolygonF([
            QPointF(s * 0.14, s * 0.24),
            QPointF(s * 0.46, s * 0.50),
            QPointF(s * 0.14, s * 0.76),
        ]))
        p.drawPolygon(QPolygonF([
            QPointF(s * 0.44, s * 0.24),
            QPointF(s * 0.76, s * 0.50),
            QPointF(s * 0.44, s * 0.76),
        ]))
        p.drawRoundedRect(QRectF(s * 0.78, s * 0.24, s * 0.11, s * 0.52), 1.2, 1.2)
    elif name == "panel":
        p.drawRoundedRect(QRectF(s * 0.16, s * 0.2, s * 0.68, s * 0.6), s * 0.1, s * 0.1)
        p.drawLine(QPointF(s * 0.16, s * 0.58), QPointF(s * 0.84, s * 0.58))
    elif name == "settings":
        p.drawEllipse(QPointF(s * 0.5, s * 0.5), s * 0.14, s * 0.14)
        p.drawEllipse(QPointF(s * 0.5, s * 0.5), s * 0.28, s * 0.28)
        for dx, dy in ((0, -0.35), (0, 0.35), (-0.35, 0), (0.35, 0),
                       (-0.25, -0.25), (0.25, -0.25), (-0.25, 0.25), (0.25, 0.25)):
            p.drawLine(QPointF(s * (0.5 + dx * 0.75), s * (0.5 + dy * 0.75)),
                       QPointF(s * (0.5 + dx * 1.05), s * (0.5 + dy * 1.05)))
    elif name == "help":
        p.drawEllipse(QRectF(s * 0.15, s * 0.15, s * 0.7, s * 0.7))
        path = QPainterPath()
        path.moveTo(s * 0.38, s * 0.39)
        path.quadTo(s * 0.38, s * 0.28, s * 0.50, s * 0.28)
        path.quadTo(s * 0.62, s * 0.28, s * 0.62, s * 0.40)
        path.quadTo(s * 0.62, s * 0.48, s * 0.50, s * 0.52)
        path.lineTo(s * 0.50, s * 0.58)
        p.drawPath(path)
        p.setPen(Qt.NoPen)
        p.setBrush(c)
        p.drawEllipse(QPointF(s * 0.50, s * 0.69), s * 0.055, s * 0.055)
    elif name == "book":
        p.drawRoundedRect(QRectF(s * 0.18, s * 0.16, s * 0.64, s * 0.68), s * 0.08, s * 0.08)
        p.drawLine(QPointF(s * 0.34, s * 0.34), QPointF(s * 0.68, s * 0.34))
        p.drawLine(QPointF(s * 0.34, s * 0.50), QPointF(s * 0.68, s * 0.50))
        p.drawLine(QPointF(s * 0.34, s * 0.66), QPointF(s * 0.56, s * 0.66))
    elif name == "code":
        p.drawLine(QPointF(s * 0.35, s * 0.28), QPointF(s * 0.16, s * 0.50))
        p.drawLine(QPointF(s * 0.16, s * 0.50), QPointF(s * 0.35, s * 0.72))
        p.drawLine(QPointF(s * 0.65, s * 0.28), QPointF(s * 0.84, s * 0.50))
        p.drawLine(QPointF(s * 0.84, s * 0.50), QPointF(s * 0.65, s * 0.72))
        p.drawLine(QPointF(s * 0.56, s * 0.24), QPointF(s * 0.44, s * 0.76))
    elif name == "flowchart":
        p.drawRoundedRect(QRectF(s * 0.32, s * 0.14, s * 0.36, s * 0.18), 3, 3)
        p.drawRoundedRect(QRectF(s * 0.22, s * 0.43, s * 0.56, s * 0.18), 3, 3)
        p.drawRoundedRect(QRectF(s * 0.32, s * 0.72, s * 0.36, s * 0.16), 3, 3)
        p.drawLine(QPointF(s * 0.50, s * 0.32), QPointF(s * 0.50, s * 0.43))
        p.drawLine(QPointF(s * 0.50, s * 0.61), QPointF(s * 0.50, s * 0.72))
    elif name == "assignments":
        p.drawRoundedRect(QRectF(s * 0.20, s * 0.15, s * 0.60, s * 0.70), s * 0.1, s * 0.1)
        p.drawLine(QPointF(s * 0.32, s * 0.40), QPointF(s * 0.38, s * 0.46))
        p.drawLine(QPointF(s * 0.38, s * 0.46), QPointF(s * 0.48, s * 0.34))
        p.drawLine(QPointF(s * 0.54, s * 0.41), QPointF(s * 0.68, s * 0.41))
        p.drawLine(QPointF(s * 0.32, s * 0.64), QPointF(s * 0.68, s * 0.64))
    elif name == "convert":
        p.drawLine(QPointF(s * 0.18, s * 0.36), QPointF(s * 0.80, s * 0.36))
        p.drawLine(QPointF(s * 0.68, s * 0.24), QPointF(s * 0.80, s * 0.36))
        p.drawLine(QPointF(s * 0.68, s * 0.48), QPointF(s * 0.80, s * 0.36))
        p.drawLine(QPointF(s * 0.82, s * 0.66), QPointF(s * 0.20, s * 0.66))
        p.drawLine(QPointF(s * 0.32, s * 0.54), QPointF(s * 0.20, s * 0.66))
        p.drawLine(QPointF(s * 0.32, s * 0.78), QPointF(s * 0.20, s * 0.66))
    elif name == "export":
        p.drawLine(QPointF(s * 0.50, s * 0.18), QPointF(s * 0.50, s * 0.66))
        p.drawLine(QPointF(s * 0.34, s * 0.34), QPointF(s * 0.50, s * 0.18))
        p.drawLine(QPointF(s * 0.66, s * 0.34), QPointF(s * 0.50, s * 0.18))
        path = QPainterPath()
        path.moveTo(s * 0.20, s * 0.60)
        path.lineTo(s * 0.20, s * 0.78)
        path.lineTo(s * 0.80, s * 0.78)
        path.lineTo(s * 0.80, s * 0.60)
        p.drawPath(path)
    elif name == "lock":
        p.drawRoundedRect(QRectF(s * 0.24, s * 0.46, s * 0.52, s * 0.36), s * 0.08, s * 0.08)
        path = QPainterPath()
        path.moveTo(s * 0.34, s * 0.46)
        path.lineTo(s * 0.34, s * 0.34)
        path.quadTo(s * 0.34, s * 0.20, s * 0.50, s * 0.20)
        path.quadTo(s * 0.66, s * 0.20, s * 0.66, s * 0.34)
        path.lineTo(s * 0.66, s * 0.46)
        p.drawPath(path)
    elif name == "trophy":
        path = QPainterPath()
        path.moveTo(s * 0.28, s * 0.20)
        path.lineTo(s * 0.72, s * 0.20)
        path.lineTo(s * 0.68, s * 0.50)
        path.quadTo(s * 0.50, s * 0.64, s * 0.32, s * 0.50)
        path.closeSubpath()
        p.drawPath(path)
        p.drawLine(QPointF(s * 0.50, s * 0.58), QPointF(s * 0.50, s * 0.76))
        p.drawLine(QPointF(s * 0.34, s * 0.78), QPointF(s * 0.66, s * 0.78))
    elif name == "warning":
        p.drawLine(QPointF(s * 0.50, s * 0.18), QPointF(s * 0.82, s * 0.78))
        p.drawLine(QPointF(s * 0.82, s * 0.78), QPointF(s * 0.18, s * 0.78))
        p.drawLine(QPointF(s * 0.18, s * 0.78), QPointF(s * 0.50, s * 0.18))
        p.drawLine(QPointF(s * 0.50, s * 0.38), QPointF(s * 0.50, s * 0.56))
        p.setPen(Qt.NoPen)
        p.setBrush(c)
        p.drawEllipse(QPointF(s * 0.50, s * 0.67), s * 0.05, s * 0.05)
    elif name == "check":
        p.drawLine(QPointF(s * 0.20, s * 0.52), QPointF(s * 0.42, s * 0.74))
        p.drawLine(QPointF(s * 0.42, s * 0.74), QPointF(s * 0.80, s * 0.28))
    elif name == "plus":
        p.drawLine(QPointF(s * 0.50, s * 0.20), QPointF(s * 0.50, s * 0.80))
        p.drawLine(QPointF(s * 0.20, s * 0.50), QPointF(s * 0.80, s * 0.50))
    elif name == "close":
        p.drawLine(QPointF(s * 0.28, s * 0.28), QPointF(s * 0.72, s * 0.72))
        p.drawLine(QPointF(s * 0.72, s * 0.28), QPointF(s * 0.28, s * 0.72))
    elif name == "back":
        p.drawLine(QPointF(s * 0.72, s * 0.50), QPointF(s * 0.26, s * 0.50))
        p.drawLine(QPointF(s * 0.44, s * 0.30), QPointF(s * 0.26, s * 0.50))
        p.drawLine(QPointF(s * 0.44, s * 0.70), QPointF(s * 0.26, s * 0.50))
    elif name == "chevron_left":
        p.drawLine(QPointF(s * 0.62, s * 0.24), QPointF(s * 0.36, s * 0.50))
        p.drawLine(QPointF(s * 0.36, s * 0.50), QPointF(s * 0.62, s * 0.76))
    elif name == "chevron_right":
        p.drawLine(QPointF(s * 0.38, s * 0.24), QPointF(s * 0.64, s * 0.50))
        p.drawLine(QPointF(s * 0.64, s * 0.50), QPointF(s * 0.38, s * 0.76))
    elif name == "chevron_down":
        p.drawLine(QPointF(s * 0.24, s * 0.38), QPointF(s * 0.50, s * 0.64))
        p.drawLine(QPointF(s * 0.64, s * 0.38), QPointF(s * 0.50, s * 0.64))
    elif name == "undo":
        p.drawLine(QPointF(s * 0.26, s * 0.38), QPointF(s * 0.62, s * 0.38))
        p.drawLine(QPointF(s * 0.40, s * 0.22), QPointF(s * 0.24, s * 0.38))
        p.drawLine(QPointF(s * 0.40, s * 0.54), QPointF(s * 0.24, s * 0.38))
        path = QPainterPath()
        path.moveTo(s * 0.58, s * 0.38)
        path.quadTo(s * 0.78, s * 0.38, s * 0.78, s * 0.58)
        path.quadTo(s * 0.78, s * 0.76, s * 0.56, s * 0.76)
        path.lineTo(s * 0.40, s * 0.76)
        p.drawPath(path)
    elif name == "user":
        p.drawEllipse(QPointF(s * 0.50, s * 0.34), s * 0.16, s * 0.16)
        path = QPainterPath()
        path.moveTo(s * 0.22, s * 0.78)
        path.quadTo(s * 0.28, s * 0.58, s * 0.50, s * 0.58)
        path.quadTo(s * 0.72, s * 0.58, s * 0.78, s * 0.78)
        p.drawPath(path)
    else:
        p.drawEllipse(QRectF(s * 0.22, s * 0.22, s * 0.56, s * 0.56))

    p.end()
    return pm


_INDICATOR_FILES: dict[tuple, str] = {}


def indicator_image(kind: str, color: str, size: int = 14) -> str:
    """A check mark or a radio dot in the given colour, saved once for use inside a stylesheet.

    Qt stylesheets take indicators from image files only, so checkboxes and radio buttons can
    follow the theme colour (orange in Sunset, cyan in Cyberpunk) instead of the system grey.
    """
    import os
    import tempfile
    from pathlib import Path

    key = (kind, str(color), int(size))
    cached = _INDICATOR_FILES.get(key)
    if cached and os.path.isfile(cached):
        return cached
    folder = Path(tempfile.gettempdir()) / "flowchart_builder_indicators"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{kind}_{str(color).lstrip('#')}_{int(size)}.png"
    pm = QPixmap(size, size)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing, True)
    if kind == "dot":
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(color))
        p.drawEllipse(QPointF(size / 2, size / 2), size * 0.22, size * 0.22)
    else:
        pen = QPen(QColor(color), max(1.6, size * 0.16))
        pen.setCapStyle(Qt.RoundCap)
        pen.setJoinStyle(Qt.RoundJoin)
        p.setPen(pen)
        p.drawPolyline(QPolygonF([QPointF(size * 0.24, size * 0.53), QPointF(size * 0.43, size * 0.72),
                                  QPointF(size * 0.78, size * 0.31)]))
    p.end()
    pm.save(str(path), "PNG")
    _INDICATOR_FILES[key] = path.as_posix()
    return path.as_posix()


def icon(name: str, color: str, size: int = 18) -> QIcon:
    return QIcon(_pixmap(name, color, size))


def pixmap(name: str, color: str, size: int = 18) -> QPixmap:
    return _pixmap(name, color, size)
