import os
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.filechooser import FileChooserIconView
from kivy.uix.popup import Popup
from kivy.graphics.texture import Texture
from PIL import Image as PILImage
from services.auto_label import AutoLabeler
from services.logo_overlay import LogoOverlay
from kivy.uix.textinput import TextInput

class RootLayout(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation='vertical', spacing=6, padding=6, **kwargs)
        self.labeler = AutoLabeler()
        self.logo_overlay = LogoOverlay()
        self.image_widget = Image(size_hint=(1, 0.8), allow_stretch=True, keep_ratio=True)
        self.add_widget(self.image_widget)
        btn_bar = BoxLayout(size_hint=(1, 0.2))
        load_btn = Button(text='Load Image')
        load_logo_btn = Button(text='Load Logo')
        label_btn = Button(text='Add Text Label')
        logo_btn = Button(text='Apply Logo')
        save_btn = Button(text='Save')
        load_btn.bind(on_release=self.open_file_chooser)
        load_logo_btn.bind(on_release=self.open_logo_chooser)
        label_btn.bind(on_release=self.add_label)
        logo_btn.bind(on_release=self.add_logo)
        save_btn.bind(on_release=self.save_output)
        for b in (load_btn, load_logo_btn, label_btn, logo_btn, save_btn):
            btn_bar.add_widget(b)
        self.add_widget(btn_bar)
        self.current_image_path = None
        self.current_pil = None
        self.logo_pil = None
        self.text_input = TextInput(text='Sample Label', size_hint=(1, None), height=40, multiline=False)
        self.add_widget(self.text_input)

    def open_file_chooser(self, *_):
        chooser = FileChooserIconView(filters=['*.png', '*.jpg', '*.jpeg'])
        popup = Popup(title='Select Image', content=chooser, size_hint=(0.9,0.9))
        def select(instance, selection):
            if selection:
                self.load_image(selection[0])
                popup.dismiss()
        chooser.bind(on_submit=select)
        popup.open()

    def load_image(self, path):
        self.current_image_path = path
        self.current_pil = PILImage.open(path).convert('RGBA')
        self._display_pil(self.current_pil)

    def _display_pil(self, pil_img):
        pil_img = pil_img.copy()
        w, h = pil_img.size
        data = pil_img.tobytes()
        texture = Texture.create(size=(w, h))
        texture.blit_buffer(data, colorfmt='rgba', bufferfmt='ubyte')
        texture.flip_vertical()
        self.image_widget.texture = texture

    def add_label(self, *_):
        if not self.current_pil:
            self._toast('Load an image first')
            return
        text = self.text_input.text.strip() or 'Label'
        out = self.labeler.add_label(self.current_pil, text)
        self.current_pil = out
        self._display_pil(self.current_pil)

    def open_logo_chooser(self, *_):
        chooser = FileChooserIconView(filters=['*.png', '*.jpg', '*.jpeg'])
        popup = Popup(title='Select Logo', content=chooser, size_hint=(0.9,0.9))
        def select(instance, selection):
            if selection:
                self.logo_pil = PILImage.open(selection[0]).convert('RGBA')
                self._toast('Logo loaded')
                popup.dismiss()
        chooser.bind(on_submit=select)
        popup.open()

    def add_logo(self, *_):
        if not self.current_pil:
            self._toast('Load background first')
            return
        if not self.logo_pil:
            self._toast('Load a logo first')
            return
        out = self.logo_overlay.overlay_logo(self.current_pil, self.logo_pil)
        self.current_pil = out
        self._display_pil(self.current_pil)

    def save_output(self, *_):
        if not self.current_pil:
            self._toast('Nothing to save')
            return
        base, ext = os.path.splitext(self.current_image_path or 'output.png')
        out_path = base + '_labeled' + ext
        self.current_pil.save(out_path)
        self._toast(f'Saved to {out_path}')

    def _toast(self, msg):
        popup = Popup(title='Info', content=Label(text=msg), size_hint=(0.5,0.3))
        popup.open()

class AddLabelApp(App):
    def build(self):
        return RootLayout()

if __name__ == '__main__':
    AddLabelApp().run()
