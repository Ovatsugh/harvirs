from prompt_toolkit.application import Application
from prompt_toolkit.buffer import Buffer
from prompt_toolkit.filters import Condition, has_completions
from prompt_toolkit.key_binding import KeyBindings, merge_key_bindings
from prompt_toolkit.key_binding.defaults import load_key_bindings
from prompt_toolkit.layout import ConditionalContainer, HSplit, Layout, VSplit, Window
from prompt_toolkit.layout.controls import BufferControl, FormattedTextControl
from prompt_toolkit.layout.menus import CompletionsMenu
from prompt_toolkit.layout.processors import BeforeInput, Processor, Transformation
from prompt_toolkit.styles import Style

STYLE = Style.from_dict({
    "frame": "#3f3f46",
    "prompt-char": "bold #00aaff",
    "placeholder": "italic #5f5f5f",
    "toolbar": "#6b6b6b",
    "completion-menu": "bg:default",
    "completion-menu.completion": "bg:default #b8b8b8",
    "completion-menu.completion.current": "bg:#2f3b52 #ffffff",
    "completion-menu.meta.completion": "bg:default #5f5f5f",
    "completion-menu.meta.completion.current": "bg:#2f3b52 #9fb0d0",
})


class _Placeholder(Processor):
    def __init__(self, text):
        self.text = text

    def apply_transformation(self, ti):
        if ti.lineno == 0 and ti.document.text == "":
            return Transformation([("class:placeholder", self.text)])
        return Transformation(ti.fragments)


def _frame(char, width=None, height=None):
    return Window(width=width, height=height, char=char, style="class:frame")


class InputBox:
    """Caixa de input com bordas vivas e menu de comandos abaixo do box."""

    def __init__(self, history=None, completer=None, placeholder="",
                 toolbar=None, on_text_changed=None):
        self.buffer = Buffer(
            history=history,
            completer=completer,
            complete_while_typing=True,
            multiline=False,
        )
        if on_text_changed:
            self.buffer.on_text_changed += on_text_changed

        control = BufferControl(
            buffer=self.buffer,
            input_processors=[
                _Placeholder(placeholder),
                BeforeInput([("class:prompt-char", "❯ ")]),
            ],
        )
        self.input_window = Window(control, wrap_lines=True, dont_extend_height=True)

        box = HSplit([
            VSplit([_frame("╭", 1, 1), _frame("─", None, 1), _frame("╮", 1, 1)]),
            VSplit([
                _frame("│", 1),
                Window(width=1, char=" "),
                self.input_window,
                Window(width=1, char=" "),
                _frame("│", 1),
            ]),
            VSplit([_frame("╰", 1, 1), _frame("─", None, 1), _frame("╯", 1, 1)]),
        ])

        menu = ConditionalContainer(
            VSplit([
                Window(width=2, char=" "),
                CompletionsMenu(max_height=10, scroll_offset=1),
            ]),
            filter=has_completions,
        )

        toolbar_win = Window(
            FormattedTextControl(
                lambda: [("class:toolbar", f" {toolbar()}" if toolbar else "")]
            ),
            height=1,
        )

        kb = KeyBindings()

        @kb.add("enter")
        def _accept(event):
            buf = event.current_buffer
            state = buf.complete_state
            if state and state.completions:
                completion = state.current_completion or state.completions[0]
                buf.apply_completion(completion)
                if buf.text.endswith(" "):
                    return
            text = buf.text
            buf.append_to_history()
            event.app.exit(result=text)

        @kb.add("tab")
        def _tab(event):
            buf = event.current_buffer
            if buf.complete_state:
                buf.complete_next()
            else:
                buf.start_completion()

        @kb.add("s-tab")
        def _tab_prev(event):
            if event.current_buffer.complete_state:
                event.current_buffer.complete_previous()

        @kb.add("escape", eager=True, filter=has_completions)
        def _dismiss(event):
            event.current_buffer.cancel_completion()

        @kb.add("c-c")
        def _interrupt(event):
            event.app.exit(exception=KeyboardInterrupt())

        @kb.add("c-d", filter=Condition(lambda: self.buffer.text == ""))
        def _eof(event):
            event.app.exit(exception=EOFError())

        self.app = Application(
            layout=Layout(HSplit([box, menu, toolbar_win]), focused_element=self.input_window),
            key_bindings=merge_key_bindings([load_key_bindings(), kb]),
            style=STYLE,
        )

    def prompt(self):
        self.buffer.reset()
        return self.app.run()
