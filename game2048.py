from tkinter import *
import random
from math import log2  # логарифм по основанию 2
from colorsys import hsv_to_rgb

N, S = 4, 110  # в поле 4 клетки в высоту и ширину по 110 пикселей
CYAN = "#32ffc1"
PINK = "#ff4d6d"
DARK = "#0f1020"
EMPTY = "#1b1d3a"  # цвет пустой клетки
NEW = [2] * 9 + [4]  # выпадение новой плитки (4 выпадает в одном случае из 10)
DIRS = {"Left": 0, "Down": 1, "Right": 2, "Up": 3}  # название стрелки: число

board = [[0] * N for _ in range(N)]  # для поля
score = 0
alive = True


root = Tk()
root.title("2048")
c = Canvas(root, width=N * S + 20, height=N * S + 100, bg=DARK)
c.pack()


def label(x, y, t, size, col):  # пишет текст на холсте
    c.create_text(x, y, text=t, fill=col, font=("arial", size, "bold"))


def color(v):  # делает цвет плитки
    h = (.55 + log2(v) * .07) % 1  # оттенок зависит от логарифма числа
    r, g, b = hsv_to_rgb(h, .7, 255)
    return "#%02x%02x%02x" % (int(r), int(g), int(b))


def tile(x, y, v):  # рисует одну плитку
    x0, y0 = x * S + 14, y * S + 94  # координаты левого верхнего угла
    e = S - 8  # размер квадрата внутри плитки, чтобы были красивые зазоры
    c.create_rectangle(x0, y0, x0 + e, y0 + e,
                       fill=color(v) if v else EMPTY, outline="")

    if v:  # если есть число, то пишем его в центре
        size = 28 if v < 1000 else 22  # для больших чисел размер шрифта меньше
        h = e // 2
        # если есть число, то пишем его в центре
        label(x0 + h, y0 + h, v, size, DARK)


def add():  # добавляет новую плитку
    free = [(x, y) for y in range(N)  # если свободно добавляется новая клетка
            for x in range(N)
            if board[y][x] == 0]
    x, y = random.choice(free)
    board[y][x] = random.choice(NEW)


def turn(b):  # сдвигает поле на 90 градусов
    b = b[::-1]  # переворачиваем строки сверху вниз
    return [list(r) for r in zip(*b)]


def slide(row):
    r = [v for v in row if v]
    gain = 0  # очки за ход

    for i in range(len(r) - 1):  # проход по плиткам
        if r[i] == r[i + 1]:  # если две соседние одинаковые
            r[i] *= 2  # удваиваем первую
            gain += r[i]  # добавляем к очкам
            r[i + 1] = 0  # другую плитку обнуляем

    r = [v for v in r if v]
    return r + [0] * (N - len(r)), gain


def move(k):
    b, gain = board, 0
    for _ in range(k):
        b = turn(b)
    out = []

    for r in b:
        r, g = slide(r)  # двигаем каждую строку через слайд
        out.append(r)
        gain += g  # копим очки

    for _ in range(4 - k):
        out = turn(out)

    return out, gain  # возвращаем новое поле и очки


def draw():  # каждый раз перезапускается
    c.delete("all")
    label(120, 45, "Счёт:", 20, "white")
    label(260, 45, score, 28, CYAN)

    for y in range(N):  # проходим по всем клеткам
        for x in range(N):
            tile(x, y, board[y][x])  # рисуем плитки

    if not alive:
        t = "Game Over"
        label(230, 320, t, 50, "red")


def key(e):
    global board, score, alive
    k = DIRS.get(e.keysym)  # берем номер направления

    if k is None or not alive:
        return
    new, gain = move(k)  # считаем ход

    if new != board:
        board = new
        score += gain
        add()  # запоминаем новое поле
        # живы, проверяем все 4 направления
        alive = any(move(i)[0] != board for i in range(4))
    draw()  # перерисовываем


root.bind("<KeyPress>", key)
add()
add()
draw()
root.mainloop()
