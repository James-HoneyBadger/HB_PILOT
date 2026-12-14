import toga
from toga.style import Pack
from toga.style.pack import COLUMN, ROW
from .archive import pages, photo, transcription, ATTRIBUTION

class ArchiveView:
    def __init__(self, back):
        self.index = 0
        self.entries = pages()
        self.root = toga.Box(style=Pack(direction=COLUMN, padding=12, gap=8))
        self.title = toga.Label("The 1981 Archive", style=Pack(font_size=22, font_weight="bold"))
        self.root.add(self.title)
        self.select = toga.Selection(items=[t for _,t in self.entries], style=Pack(flex=1), on_change=self.changed)
        self.prev = toga.Button("Previous", on_press=self.previous)
        self.next = toga.Button("Next", on_press=self.following)
        self.root.add(toga.Box(children=[toga.Button("Studio", on_press=back), self.prev, self.next], style=Pack(direction=ROW, gap=6)))
        self.root.add(self.select)
        self.image = toga.ImageView(style=Pack(width=800, height=600))
        self.scroll = toga.ScrollContainer(content=self.image, style=Pack(flex=3))
        self.root.add(self.scroll)
        self.root.add(toga.Box(children=[toga.Label("Zoom"), toga.Slider(min=400,max=2400,value=800,on_change=self.zoom,style=Pack(flex=1))],style=Pack(direction=ROW,gap=8)))
        self.root.add(toga.Label("Original hexadecimal transcription (unamended)"))
        self.text = toga.MultilineTextInput(readonly=True, style=Pack(flex=1))
        self.root.add(self.text)
        self.root.add(toga.Label("James (Freddie) Temple • CC BY 4.0 • Resized photographs",style=Pack(font_size=11)))
        self.root.add(toga.Button("Attribution and preservation notes",on_press=self.credits))
        self.show()

    def credits(self, widget):
        self.text.value = ATTRIBUTION + "\n\nThe original transcription contains gaps and ambiguities. Repairs are maintained separately. The earlier editions and flowcharts have not been located."

    def changed(self, widget):
        if hasattr(self,"image"):
            self.index = [t for _,t in self.entries].index(self.select.value)
            self.show()

    def previous(self, widget):
        self.select.value = self.entries[max(0,self.index-1)][1]

    def following(self, widget):
        self.select.value = self.entries[min(len(self.entries)-1,self.index+1)][1]

    def zoom(self, widget):
        width=int(widget.value)
        self.image.style.width=width
        image=self.image.image
        self.image.style.height=int(width*image.height/image.width) if image and image.width else width

    def show(self):
        n,_=self.entries[self.index]
        self.image.image=toga.Image(photo(n))
        width=self.image.style.width
        self.image.style.height=int(width*self.image.image.height/self.image.image.width)
        self.text.value=transcription(n)
        self.prev.enabled=self.index>0
        self.next.enabled=self.index<len(self.entries)-1
