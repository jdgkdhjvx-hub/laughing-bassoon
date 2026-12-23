import random
from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle, Ellipse, Line
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.widget import Widget

THEMES = [
    ("NEON", (0,0,0,1), (0,.96,.83,1), (1,.16,.48,1), (1,1,1,1), (1,.16,.48,1)),
    ("MINT", (0,.96,.83,1), (0,0,0,1), (0,0,0,1), (1,1,1,1), (0,0,0,1)),
    ("YELLOW", (1,.9,0,1), (0,0,0,1), (0,0,0,1), (1,.16,.48,1), (0,0,0,1)),
    ("GREEN", (0,1,.4,1), (0,0,0,1), (0,0,0,1), (1,1,1,1), (0,0,0,1)),
    ("RED", (1,.16,.48,1), (0,0,0,1), (0,0,0,1), (1,1,1,1), (0,0,0,1)),
]
FPS_M, DIFF_M = [("MAX", 1/120), ("90", 1/90), ("60", 1/60), ("30", 1/30)], [("ИЗИ", 0.45), ("НОРМ", 0.72), ("ХАРД", 1.05)]

class PongCanvas(Widget):
    def __init__(self, app, **kw):
        super().__init__(**kw)
        self.app = app
        with self.canvas:
            self.c_bg = Color(0,0,0,1); self.r_bg = Rectangle()
            self.c_ln = Color(1,.16,.48,1); self.l_brd = Line(width=1.5); self.l_mid = Line(width=1.2)
            self.c_p2 = Color(1,.16,.48,1); self.r_p2 = Rectangle()
            self.c_p1 = Color(0,.96,.83,1); self.r_p1 = Rectangle()
            self.c_bl = Color(1,1,1,1); self.e_bl = Ellipse(size=(28,28))
        self.bind(pos=self.sync, size=self.sync)

    def sync(self, *a):
        w, h, x0, y0, st = max(1, self.width), max(1, self.height), self.x, self.y, self.app.st
        self.r_bg.pos, self.r_bg.size = (x0, y0), (w, h)
        self.l_brd.rectangle = (x0, y0, w, h)
        self.l_mid.points = [x0, y0 + h*0.5, x0 + w, y0 + h*0.5]
        pw, ph = w * 0.24, h * 0.025
        self.r_p2.pos, self.r_p2.size = (x0 + st["bx"]*w - pw*0.5, y0 + h*0.925), (pw, ph)
        self.r_p1.pos, self.r_p1.size = (x0 + st["px"]*w - pw*0.5, y0 + h*0.05), (pw, ph)
        self.e_bl.pos = (x0 + st["x"]*w - 14, y0 + (1 - st["y"])*h - 14)

    def on_touch_down(self, t):
        if self.app.st["over"]: self.app.restart(); return True
        return self.on_touch_move(t)

    def on_touch_move(self, t):
        st = self.app.st
        if not st["pause"] and st["mode"] == "touch" and self.collide_point(*t.pos):
            st["tx"] = max(0.12, min(0.88, (t.x - self.x) / max(1, self.width)))
            return True
        return super().on_touch_move(t)

class MikuPongApp(App):
    def build(self):
        self.st = {"th":0,"mode":"buttons","fps":2,"diff":0,"bs":0,"ps":0,"px":0.5,"tx":0.5,"bx":0.5,"x":0.5,"y":0.5,"dx":0.32,"dy":0.42,"spd":1.0,"dir":0,"over":False,"pause":False}
        self.root_box = FloatLayout()
        main = BoxLayout(orientation="vertical", padding=14, spacing=8)
        top = BoxLayout(size_hint_y=None, height=36)
        self.lbl_t = Label(text="MIKU PONG // 01", bold=True); self.lbl_s = Label(text="BOT 0 : 0 YOU", bold=True)
        top.add_widget(self.lbl_t); top.add_widget(self.lbl_s); main.add_widget(top)

        self.field = PongCanvas(self); main.add_widget(self.field)
        self.msg = Label(text="", font_size="22sp", bold=True, halign="center", pos_hint={"center_x":.5, "center_y":.55})
        self.root_box.add_widget(main); self.root_box.add_widget(self.msg)

        self.ctrl = BoxLayout(size_hint_y=None, height=64, spacing=8)
        self.btn_l = Button(text="<", font_size="24sp", bold=True)
        self.btn_p = Button(text="ПАУЗА", font_size="16sp", bold=True)
        self.btn_r = Button(text=">", font_size="24sp", bold=True)
        self.btn_l.bind(on_press=lambda *a: self.st.update(dir=-1), on_release=lambda *a: self.st.update(dir=0))
        self.btn_r.bind(on_press=lambda *a: self.st.update(dir=1), on_release=lambda *a: self.st.update(dir=0))
        self.btn_p.bind(on_press=lambda *a: self.toggle_pause())
        main.add_widget(self.ctrl)

        self.ov = BoxLayout(orientation="vertical", padding=14, spacing=6, size_hint=(.88, .72), pos_hint={"center_x":.5, "center_y":.5})
        with self.ov.canvas.before:
            self.ov_bg = Color(0,0,0,.95); self.ov_rect = Rectangle()
        self.ov.bind(pos=lambda *a: setattr(self.ov_rect, "pos", self.ov.pos), size=lambda *a: setattr(self.ov_rect, "size", self.ov.size))

        self.btns = {"th":[], "df":[], "md":{}, "fp":[]}
        self.ov.add_widget(Label(text="НАСТРОЙКИ", bold=True, font_size="18sp", size_hint_y=None, height=30))
        self.mk_sec("ТЕМА", THEMES, 3, self.apply_theme, self.btns["th"])
        self.mk_sec("СЛОЖНОСТЬ", DIFF_M, 3, lambda i: (self.st.update(diff=i), self.apply_theme()), self.btns["df"])
        self.mk_sec("УПРАВЛЕНИЕ", [("buttons","КНОПКИ"),("touch","СЕНСОР"),("auto","АВТО")], 3, self.set_mode, self.btns["md"], True)
        self.mk_sec("FPS", FPS_M, 4, self.set_fps, self.btns["fp"])

        act = BoxLayout(spacing=8, size_hint_y=None, height=44)
        act.add_widget(Button(text="ИГРАТЬ", bold=True, on_press=lambda *a: self.toggle_pause()))
        act.add_widget(Button(text="ЗАНОВО", bold=True, on_press=lambda *a: self.restart()))
        self.ov.add_widget(act)

        self.layout_ctrl(); self.apply_theme(0)
        self.ev = Clock.schedule_interval(self.loop, FPS_M[2][1])
        return self.root_box

    def mk_sec(self, title, items, cols, cb, store, km=False):
        self.ov.add_widget(Label(text=title, font_size="12sp", bold=True, size_hint_y=None, height=20))
        g = GridLayout(cols=cols, spacing=4, size_hint_y=None, height=64 if len(items)>4 else 36)
        for i, it in enumerate(items):
            k, txt = (it[0], it[1]) if km else (i, it[0])
            b = Button(text=txt, font_size="12sp", bold=True, on_press=lambda *a, x=k: cb(x))
            g.add_widget(b)
            if km: store[k] = b
            else: store.append(b)
        self.ov.add_widget(g)

    def layout_ctrl(self):
        self.ctrl.clear_widgets()
        for b in ((self.btn_l, self.btn_p, self.btn_r) if self.st["mode"] == "buttons" else (self.btn_p,)): self.ctrl.add_widget(b)

    def set_mode(self, m):
        self.st.update(mode=m, dir=0, tx=self.st["px"]); self.layout_ctrl(); self.apply_theme()

    def set_fps(self, idx):
        self.st["fps"] = idx; self.ev.cancel(); self.ev = Clock.schedule_interval(self.loop, FPS_M[idx][1]); self.apply_theme()

    def apply_theme(self, idx=None):
        if idx is not None: self.st["th"] = idx
        _, bg, p1, p2, bl, ln = THEMES[self.st["th"]]
        Window.clearcolor = bg; self.ov_bg.rgba = bg
        self.field.c_bg.rgba = bg; self.field.c_ln.rgba = ln; self.field.c_p1.rgba = p1; self.field.c_p2.rgba = p2; self.field.c_bl.rgba = bl
        self.lbl_t.color = ln; self.lbl_s.color = p1; self.msg.color = p1
        for b in (self.btn_l, self.btn_r, self.btn_p): b.background_color = p1
        for k, cur in (("th",self.st["th"]),("df",self.st["diff"]),("fp",self.st["fps"])):
            for i, b in enumerate(self.btns[k]): b.background_color = p1 if i==cur else (.3,.3,.3,1)
        for m, b in self.btns["md"].items(): b.background_color = p1 if self.st["mode"]==m else (.3,.3,.3,1)

    def toggle_pause(self):
        if self.st["over"]: return
        self.st["pause"] = not self.st["pause"]
        if self.st["pause"]:
            if not self.ov.parent: self.root_box.add_widget(self.ov)
            self.btn_p.text = "ИГРАТЬ"
        else:
            if self.ov.parent: self.root_box.remove_widget(self.ov)
            self.btn_p.text = "ПАУЗА"

    def reset_ball(self, tp=True):
        self.st.update(x=0.5, y=0.5, spd=1.0, dx=random.choice((-0.34,-0.26,0.26,0.34)), dy=0.42 if tp else -0.42)

    def restart(self):
        self.st.update(bs=0, ps=0, over=False, pause=False)
        if self.ov.parent: self.root_box.remove_widget(self.ov)
        self.btn_p.text = "ПАУЗА"; self.lbl_s.text = "BOT 0 : 0 YOU"; self.msg.text = ""; self.reset_ball(True)

    def loop(self, dt):
        st = self.st
        if st["over"] or st["pause"]: return
        dt = min(0.05, dt)
        px, bx, x, y, dx, dy, spd = st["px"], st["bx"], st["x"], st["y"], st["dx"], st["dy"], st["spd"]
        if st["mode"] == "buttons": px = max(0.12, min(0.88, px + st["dir"]*1.15*dt))
        elif st["mode"] == "touch": px += (st["tx"] - px) * min(1.0, 22.0*dt)
        else:
            aim = x + (0.04 if bx < 0.5 else -0.04) if dy > 0 else 0.5
            px = max(0.12, min(0.88, px + (aim - px) * min(1.0, 18.0*dt)))
        df = st["diff"]; bspd = DIFF_M[df][1]
        diff = (x if (dy < 0 or df > 0) else 0.5) - bx
        if abs(diff) > 0.015: bx = max(0.12, min(0.88, bx + (bspd if diff > 0 else -bspd)*dt))
        x += dx * spd * dt; y += dy * spd * dt
        if x <= 0.03: x, dx = 0.03, abs(dx)
        elif x >= 0.97: x, dx = 0.97, -abs(dx)
        h_pl = dy > 0 and 0.90 <= y <= 0.95 and abs(x - px) <= 0.16
        h_bt = dy < 0 and 0.05 <= y <= 0.10 and abs(x - bx) <= 0.16
        if h_pl or h_bt:
            spd = min(2.6, spd + 0.10); dy = -0.42 if h_pl else 0.42
            ndx = max(-0.45, min(0.45, dx + (x - (px if h_pl else bx))*1.4))
            dx = ndx if abs(ndx) > 0.12 else (0.15 if ndx >= 0 else -0.15)
        st.update(px=px, bx=bx, x=x, y=y, dx=dx, dy=dy, spd=spd)
        if y > 1.02 or y < -0.02:
            st["bs" if y > 1.02 else "ps"] += 1; self.lbl_s.text = f"BOT {st['bs']} : {st['ps']} YOU"
            if st["bs"] >= 5 or st["ps"] >= 5:
                st["over"] = True; self.msg.text = "ПОБЕДА!\nНажми для рестарта" if st["ps"] >= 5 else "БОТ ПОБЕДИЛ\nНажми для рестарта"
            else: self.reset_ball(y > 1.02)
        self.field.sync()

if __name__ == "__main__": MikuPongApp().run()
