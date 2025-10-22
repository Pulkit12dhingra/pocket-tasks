from kivy.app import App
from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.properties import ListProperty, StringProperty
from kivy.clock import Clock
from pathlib import Path

KV = Path(__file__).with_name("ui.kv").read_text(encoding="utf-8")


class TasksModel:
    def __init__(self):
        self.items = []

    def add(self, text: str):
        text = text.strip()
        if text and text not in self.items:
            self.items.append(text)

    def remove(self, text: str):
        if text in self.items:
            self.items.remove(text)


class TasksScreen(Screen):
    tasks = ListProperty([])
    new_task = StringProperty("")

    def on_pre_enter(self, *args):
        # sync Kivy prop list with model on every entry
        app = App.get_running_app()
        self.tasks[:] = app.app_model.items

    def add_task(self):
        app = App.get_running_app()
        app.app_model.add(self.new_task)
        self.new_task = ""
        self.tasks[:] = app.app_model.items

    def delete_task(self, text):
        app = App.get_running_app()
        app.app_model.remove(text)
        self.tasks[:] = app.app_model.items


class AboutScreen(Screen):
    pass


class Root(ScreenManager):
    pass


class PocketTasks(App):
    def build(self):
        self.title = "Pocket Tasks"
        self.app_model = TasksModel()
        return Builder.load_string(KV)

    # Nice: start with a sample task on first frame so UI is ready
    def on_start(self):
        Clock.schedule_once(lambda *_: self.app_model.add("Try adding a task"))


if __name__ == "__main__":
    PocketTasks().run()
