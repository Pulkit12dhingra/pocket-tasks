"""Kivy entry point for Pocket Tasks."""

from pathlib import Path

from kivy.app import App
from kivy.lang import Builder
from kivy.properties import ListProperty, StringProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.screenmanager import Screen, ScreenManager

from app.services.task_service import DuplicateTaskError, InvalidTaskError, TaskService
from app.storage.json_repository import JsonTaskRepository, StorageError


KV = Path(__file__).with_name("ui.kv").read_text(encoding="utf-8")


class TaskRow(BoxLayout):
    """A single task row rendered by the KV layout."""

    task_id = StringProperty("")
    task_text = StringProperty("")


class TasksScreen(Screen):
    """Task list screen and UI adapter for TaskService."""

    tasks = ListProperty([])
    status_message = StringProperty("Your tasks stay on this device.")

    def on_pre_enter(self, *args):
        self.refresh_tasks()

    def refresh_tasks(self):
        app = App.get_running_app()
        task_list = self.ids.task_list
        task_list.clear_widgets()
        if app.task_service is None:
            self.tasks = []
            self.status_message = app.storage_error or "Task storage is unavailable."
            return

        current_tasks = app.task_service.tasks
        self.tasks = [{"id": task.id, "text": task.text} for task in current_tasks]
        for task in current_tasks:
            task_list.add_widget(TaskRow(task_id=task.id, task_text=task.text))

    def add_task(self):
        app = App.get_running_app()
        if app.task_service is None:
            self.status_message = app.storage_error or "Task storage is unavailable."
            return
        try:
            task = app.task_service.add(self.ids.task_input.text)
        except InvalidTaskError as exc:
            self.status_message = str(exc)
            return
        except DuplicateTaskError as exc:
            self.status_message = str(exc)
            return
        except StorageError as exc:
            self.status_message = str(exc)
            return

        self.ids.task_input.text = ""
        self.refresh_tasks()
        self.status_message = f'Added "{task.text}".'

    def delete_task(self, task_id: str):
        app = App.get_running_app()
        if app.task_service is None:
            self.status_message = app.storage_error or "Task storage is unavailable."
            return
        try:
            removed = app.task_service.remove(task_id)
        except StorageError as exc:
            self.status_message = str(exc)
            return
        if removed:
            self.refresh_tasks()
            self.status_message = "Task removed."


class AboutScreen(Screen):
    """Project information screen."""


class Root(ScreenManager):
    """Root screen manager."""


class PocketTasks(App):
    """Pocket Tasks application."""

    def build(self):
        self.title = "Pocket Tasks"
        self.storage_error = None
        try:
            data_path = Path(self.user_data_dir) / "tasks.json"
            self.task_service = TaskService(JsonTaskRepository(data_path))
        except StorageError as exc:
            # Do not replace or overwrite a damaged data file automatically.
            self.task_service = None
            self.storage_error = str(exc)
        return Builder.load_string(KV)


if __name__ == "__main__":
    PocketTasks().run()
