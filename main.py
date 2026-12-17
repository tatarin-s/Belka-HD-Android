from kivy.app import App
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.togglebutton import ToggleButton
from kivy.uix.scrollview import ScrollView

from belka_core import HelperState, SUITS, RANKS_32, suggest_move, format_played_table

BG = (0.055, 0.075, 0.09, 1)
PANEL = (0.10, 0.13, 0.15, 1)
ACCENT = (0.12, 0.55, 0.40, 1)
TEXT = (0.92, 0.95, 0.94, 1)
MUTED = (0.68, 0.75, 0.74, 1)


def make_label(text, height=None, color=TEXT, font_size="14sp"):
    return Label(text=text, color=color, font_size=font_size,
                 size_hint_y=None if height else 1, height=dp(height) if height else None,
                 halign="left", valign="middle")


class BelkaHelperPanel(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", padding=dp(10), spacing=dp(8), **kwargs)
        self.state = HelperState()
        self.minimized = False
        Window.clearcolor = BG

        header = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(6))
        header.add_widget(make_label("♠  BELKA HD HELPER", color=TEXT, font_size="18sp"))
        self.min_btn = self.button("Свернуть", self.toggle_minimize, width=dp(105))
        header.add_widget(self.min_btn)
        self.add_widget(header)

        self.content = BoxLayout(orientation="vertical", spacing=dp(8))
        self.add_widget(self.content)

        rules = GridLayout(cols=2, size_hint_y=None, height=dp(92), spacing=dp(5))
        self.tb_eggs = self.toggle("Яйца 60 (+4)")
        self.tb_eyes = self.toggle("Глаза (12)")
        self.tb_ace = self.toggle("Слив туза")
        self.tb_hidden = self.toggle("Скрытый счёт")
        for item in (self.tb_eggs, self.tb_eyes, self.tb_ace, self.tb_hidden):
            rules.add_widget(item)
            item.bind(on_release=lambda *_: self.refresh_ui())
        self.content.add_widget(rules)

        score = GridLayout(cols=4, size_hint_y=None, height=dp(44), spacing=dp(5))
        score.add_widget(make_label("Наши", color=MUTED))
        self.my_eyes = self.field("0", numeric=True)
        score.add_widget(self.my_eyes)
        score.add_widget(make_label("Соперник", color=MUTED))
        self.opp_eyes = self.field("0", numeric=True)
        score.add_widget(self.opp_eyes)
        self.content.add_widget(score)

        cards = GridLayout(cols=2, size_hint_y=None, height=dp(150), spacing=dp(5))
        cards.add_widget(make_label("Козырь (S/H/D/C)", color=MUTED))
        self.trump = self.field("C")
        cards.add_widget(self.trump)
        cards.add_widget(make_label("Карты на столе", color=MUTED))
        self.trick = self.field("", hint="Например: D9, D7, DQ")
        cards.add_widget(self.trick)
        cards.add_widget(make_label("Ваша рука", color=MUTED))
        self.hand = self.field("", hint="Например: DA, HQ, CK")
        cards.add_widget(self.hand)
        self.content.add_widget(cards)

        actions = GridLayout(cols=2, size_hint_y=None, height=dp(46), spacing=dp(6))
        actions.add_widget(self.button("Рассчитать ход", self.on_apply))
        actions.add_widget(self.button("Сканировать", self.on_scan))
        self.content.add_widget(actions)

        row = GridLayout(cols=2, size_hint_y=None, height=dp(44), spacing=dp(6))
        row.add_widget(self.button("Взятка сыграна", self.on_commit))
        row.add_widget(self.button("Новая раздача", self.on_new_round))
        self.content.add_widget(row)

        scroll = ScrollView()
        self.played_label = Label(text="", color=MUTED, size_hint_y=None,
                                  halign="left", valign="top", font_size="12sp")
        self.played_label.bind(texture_size=lambda w, s: setattr(w, "height", s[1] + dp(12)))
        self.played_label.bind(width=lambda w, v: setattr(w, "text_size", (v, None)))
        scroll.add_widget(self.played_label)
        self.content.add_widget(scroll)

        self.hint = make_label("Введите карты и нажмите «Рассчитать ход».", height=dp(72))
        self.hint.color = (0.55, 0.90, 0.72, 1)
        self.add_widget(self.hint)

        for widget in (self.my_eyes, self.opp_eyes):
            widget.bind(text=lambda *_: self.refresh_ui())
        self.refresh_ui()

    def button(self, text, callback, width=None):
        b = Button(text=text, size_hint_x=None if width else 1,
                   width=width or 0, background_normal="", background_color=ACCENT,
                   color=TEXT)
        b.bind(on_release=callback)
        return b

    def toggle(self, text):
        return ToggleButton(text=text, state="down", background_normal="",
                            background_color=PANEL, color=TEXT)

    def field(self, value="", hint="", numeric=False):
        return TextInput(text=value, hint_text=hint, multiline=False,
                         input_filter="int" if numeric else None,
                         background_color=PANEL, foreground_color=TEXT,
                         hint_text_color=MUTED, cursor_color=TEXT)

    def parse_cards(self, raw):
        cards = []
        for part in raw.replace(";", ",").split(","):
            card = part.strip().upper()
            if card and len(card) >= 2 and card[0] in SUITS and card[1:] in RANKS_32:
                cards.append(card)
        return cards

    def apply_inputs(self):
        trump = self.trump.text.strip().upper()
        self.state.trump_suit = trump if trump in SUITS else None
        self.state.trick_cards = self.parse_cards(self.trick.text)
        self.state.my_hand = self.parse_cards(self.hand.text)
        self.state.my_eyes = int(self.my_eyes.text or "0")
        self.state.opp_eyes = int(self.opp_eyes.text or "0")
        self.state.rules.eggs_enabled = self.tb_eggs.state == "down"
        self.state.rules.eyes_enabled = self.tb_eyes.state == "down"
        self.state.rules.dump_ace_enabled = self.tb_ace.state == "down"
        self.state.rules.hidden_score_or_tricks = self.tb_hidden.state == "down"

    def on_apply(self, *_):
        try:
            self.apply_inputs()
            self.refresh_ui()
        except ValueError:
            self.hint.text = "Проверьте значения очков."

    def on_commit(self, *_):
        self.on_apply()
        self.state.commit_trick_to_played()
        self.trick.text = ""
        self.refresh_ui()

    def on_new_round(self, *_):
        self.state.new_round()
        self.trick.text = ""
        self.hand.text = ""
        self.my_eyes.text = "0"
        self.opp_eyes.text = "0"
        self.refresh_ui()

    def on_scan(self, *_):
        self.hint.text = ("Распознавание подготовлено отдельным модулем, но захват экрана "
                          "Android ещё не подключён. Пока введите карты вручную.")

    def toggle_minimize(self, *_):
        self.minimized = not self.minimized
        self.content.height = 0 if self.minimized else self.content.minimum_height
        self.content.size_hint_y = None if self.minimized else 1
        self.content.opacity = 0 if self.minimized else 1
        self.content.disabled = self.minimized
        self.min_btn.text = "Развернуть" if self.minimized else "Свернуть"

    def refresh_ui(self):
        if not hasattr(self, "played_label"):
            return
        self.played_label.text = format_played_table(self.state)
        self.hint.text = suggest_move(self.state)


class BelkaHelperApp(App):
    def build(self):
        self.title = "Belka HD Helper"
        return BelkaHelperPanel()


if __name__ == "__main__":
    BelkaHelperApp().run()
