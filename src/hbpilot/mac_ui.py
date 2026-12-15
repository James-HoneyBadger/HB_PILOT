"""Mac menu commands and persistent editor preferences."""
import toga

THEMES = {
    "HB Standard": ("#FFFFFF", "#E7F4EF", "#124E46"),
    "Contemporary Classic": ("#F6F5EF", "#E2EAF3", "#223C56"),
    "Green Screen": ("#F1FAEF", "#092417", "#99FFAD"),
    "Amber": ("#FFF6DF", "#261A0A", "#FFD077"),
    "Sinclair": ("#F4F5FF", "#101045", "#65F9FF"),
}

class MacStudio:
    def install_menus(self):
        self.prefs = self.paths.config / "appearance.txt"
        try:
            name, size = self.prefs.read_text().splitlines()
            self.font_size = max(12, min(32, int(size)))
        except (ValueError, OSError):
            name, self.font_size = "HB Standard", 16
        self.theme_picker = toga.Selection(items=list(THEMES), width=200)
        self.theme_picker.value = name if name in THEMES else "HB Standard"
        self.theme_picker.on_change = self.apply_theme
        group = toga.Group
        program = group("Program", order=31)
        themes = group("Themes", order=32)
        self.actions = {}
        def add(menu, title, fn, key=None, section=0):
            cmd = toga.Command(fn, title, group=menu, section=section,
                               order=len(self.actions),
                               shortcut=toga.Key.MOD_1 + key if key else None)
            self.actions[title] = cmd
            self.commands.add(cmd)

        add(group.FILE, "New Program", self.new_program, "n")
        add(group.FILE, "Open Selected Program", self.from_studio(self.open_program), "o")
        add(group.FILE, "Save Program…", self.from_studio(self.save_program), "s")
        add(group.FILE, "Choose Example…", self.browse_examples)
        add(group.VIEW, "Return to Studio", self.open_studio, "1")
        add(group.VIEW, "Larger Text", lambda c: self.resize_text(2), "=")
        add(group.VIEW, "Smaller Text", lambda c: self.resize_text(-2), "-")
        add(group.VIEW, "Actual Size", lambda c: self.resize_text(16-self.font_size), "0")
        add(program, "Run", self.from_studio(self.run_program), "r")
        add(program, "Stop", self.stop, ".")
        add(program, "Debug / Step", self.from_studio(self.debug_program), "d", 1)
        add(program, "Continue", self.continue_program, "k", 1)
        add(program, "1981 Editor", self.from_studio(self.run_editor), section=2)
        for name in THEMES:
            add(themes, name, self.choose_theme(name))
        add(group.HELP, "Language Reference", self.show_reference)
        add(group.HELP, "1981 Archive", self.open_archive)
        self.sync_commands()

    def sync_commands(self):
        if not hasattr(self, "actions"):
            return
        for name, command in self.actions.items():
            if name in ("Stop", "Continue", "Debug / Step", "1981 Editor"):
                command.enabled = {"Stop": self.stop_button, "Continue": self.resume,
                    "Debug / Step": self.debug_button, "1981 Editor": self.editor_button}[name].enabled
            elif name in ("New Program", "Open Selected Program", "Save Program…",
                          "Choose Example…", "Language Reference", "1981 Archive", "Run"):
                command.enabled = not self.session

    def from_studio(self, action):
        async def invoke(command):
            self.open_studio(command)
            await action(command)
        return invoke

    async def new_program(self, command):
        if not self.session and await self.replace_ok():
            self.open_studio(command)
            self.source.value = self.clean = ""
            self.filename.value = self.output.value = self.watch.value = ""
            self.saved.value = "My Programs"
            self.examples.text = "Choose an example…"
            self.status.text = "Ready"
            self.source.focus()

    def choose_theme(self, name):
        def select(command):
            self.theme_picker.value = name
            self.apply_theme(command)
        return select

    def resize_text(self, delta):
        self.font_size = min(32, max(12, self.font_size + delta))
        self.apply_theme(True)

    def apply_theme(self, sender, **kwargs):
        name = self.theme_picker.value
        paper, screen, ink = THEMES[name]
        dark = name in ("Green Screen", "Amber", "Sinclair")
        self.studio.style.background_color = screen if dark else paper
        def tint(box):
            for child in box.children:
                if isinstance(child, toga.Label):
                    child.style.color = ink
                elif isinstance(child, toga.Box):
                    tint(child)
        tint(self.studio)
        self.source.style.background_color = paper
        for widget in (self.output, self.watch, self.answer):
            widget.style.background_color = screen
            widget.style.color = ink
        for widget in (self.source, self.output, self.answer):
            widget.style.font_size = self.font_size
        self.watch.style.font_size = self.font_size - 2
        if sender is not None:
            try:
                self.prefs.parent.mkdir(parents=True, exist_ok=True)
                self.prefs.write_text(f"{name}\n{self.font_size}\n")
            except OSError:
                self.status.text = "Could not save appearance"
